"""A tiny polygon-mesh kit for building Woikos models.

The kit is plain Python + numpy: a model script describes its shape with
`MeshBuilder` (quads, boxes, posts, displaced grids...) and then hands the
result to Blender with `MeshBuilder.to_blender()`. Building the shape outside
bpy keeps the code short, deterministic and testable; the Blender object is
what gets exported to COLLADA (see `collada.py`) and what an artist can open
and tweak.

Conventions (see docs/ART.md)
-----------------------------
- Blender axes: X = width, **Y = length (the game's Z axis)**, Z = up.
  The exporter maps Blender (x, y, z) to the game's (x, z, y).
- 1 Blender unit = 1 metre.
- Faces are wound counter-clockwise seen from outside.
- A texture rectangle `uv` is `(u0, v0, u1, v1)` in COLLADA UV space (v = 0 at
  the bottom of the image); see `texture.Atlas.uv`.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Hashable, Iterable, Sequence
from dataclasses import dataclass, field
from functools import cache

import numpy as np


Point = Sequence[float]
UVRect = tuple[float, float, float, float]


def vec(*p: float) -> np.ndarray:
    """A 3D point/vector as a float64 numpy array."""
    return np.array(p, dtype=np.float64)


@cache
def _noise_waves(seed: int, octaves: int, base: float) -> tuple[tuple[float, float, float, float, float], ...]:
    """(amplitude, frequency, cos(angle), sin(angle), phase) of every plane wave of a noise field."""
    rng = np.random.RandomState(seed)
    waves = []
    amplitude = 1.0
    for octave in range(octaves):
        for _ in range(3):
            angle = rng.uniform(0, 2 * math.pi)
            waves.append((amplitude, base * 2.0**octave, math.cos(angle), math.sin(angle), rng.uniform(0, 2 * math.pi)))
        amplitude *= 0.5
    return tuple(waves)


def smooth_noise(x, y, seed: int, octaves: int = 3, base: float = 1.0):
    """Deterministic smooth noise in about [-1, 1], as a sum of random plane waves.

    Cheap stand-in for Perlin noise, good enough to make walls and roofs look
    hand-made. `base` is the frequency (cycles per unit) of the first octave.
    Accepts scalars or arrays (returns a numpy scalar/array).
    """
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    waves = _noise_waves(seed, octaves, base)
    total = sum(a * np.sin(2 * math.pi * f * (x * c + y * s) + ph) for a, f, c, s, ph in waves)
    return total / sum(a for a, *_ in waves) * 1.4


@dataclass
class _Face:
    points: list[np.ndarray]
    uvs: list[tuple[float, float]]
    smooth: Hashable | None  # faces sharing a smoothing key share vertex normals
    normal: np.ndarray = field(default_factory=lambda: np.zeros(3))
    area: float = 0.0


class MeshBuilder:
    """Accumulates polygons, then bakes them into a Blender mesh object."""

    def __init__(self) -> None:
        self._faces: list[_Face] = []

    # ------------------------------------------------------------------ core

    def polygon(
        self,
        points: Iterable[Point],
        uvs: Sequence[tuple[float, float]],
        smooth: Hashable | None = None,
        outward_from: Point | None = None,
    ) -> None:
        """Add one convex polygon.

        If `outward_from` is given the winding is flipped when needed so that
        the face normal points away from that point (convenient for closed
        convex solids). `smooth` is a key: faces sharing it get averaged normals.
        """
        pts = [np.asarray(p, dtype=np.float64) for p in points]
        uv = list(uvs)
        # Collapsed edges (the pole of a dome, say) would give Blender polygons that
        # repeat a vertex: drop repeated corners.
        keep = [k for k in range(len(pts)) if np.linalg.norm(pts[k] - pts[k - 1]) > 1e-7]
        pts, uv = [pts[k] for k in keep], [uv[k] for k in keep]
        if len(pts) < 3:
            return
        normal = np.zeros(3)
        for i, a in enumerate(pts):  # Newell's method
            b = pts[(i + 1) % len(pts)]
            normal += np.array(
                [(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])]
            )
        area = float(np.linalg.norm(normal)) / 2
        if area < 1e-9:
            return  # degenerate
        normal /= np.linalg.norm(normal)
        if outward_from is not None and np.dot(normal, np.mean(pts, axis=0) - np.asarray(outward_from)) < 0:
            pts.reverse()
            uv.reverse()
            normal = -normal
        self._faces.append(_Face(pts, uv, smooth, normal, area))

    def quad(self, a: Point, b: Point, c: Point, d: Point, uv: UVRect, **kwargs) -> None:
        """A quad a-b-c-d (CCW from outside); the UV rect maps a→(u0,v0), b→(u1,v0), c→(u1,v1), d→(u0,v1)."""
        u0, v0, u1, v1 = uv
        self.polygon([a, b, c, d], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], **kwargs)

    # ------------------------------------------------------------ primitives

    def grid(
        self,
        surface: Callable[[float, float], Point],
        nu: int,
        nv: int,
        uv: UVRect | Callable[[int, int], UVRect],
        flip: bool = False,
        smooth: Hashable | None = None,
    ) -> None:
        """A parametric surface sampled on an nu × nv grid of quads.

        `surface(s, t)` takes s, t in [0, 1] and returns a point; s runs along
        the first texture axis (u), t along the second (v). `uv` is either one
        rect stretched over the whole grid, or a function (i, j) → rect giving
        each cell its own rect (used to repeat a tile along a long surface).
        Quads are wound so the normal is s × t unless `flip` is set.
        """
        grid_pts = [
            [np.asarray(surface(i / nu, j / nv), dtype=np.float64) for j in range(nv + 1)] for i in range(nu + 1)
        ]
        for i in range(nu):
            for j in range(nv):
                if callable(uv):
                    u0, v0, u1, v1 = uv(i, j)
                else:
                    U0, V0, U1, V1 = uv
                    u0, u1 = U0 + (U1 - U0) * i / nu, U0 + (U1 - U0) * (i + 1) / nu
                    v0, v1 = V0 + (V1 - V0) * j / nv, V0 + (V1 - V0) * (j + 1) / nv
                pts = [grid_pts[i][j], grid_pts[i + 1][j], grid_pts[i + 1][j + 1], grid_pts[i][j + 1]]
                uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                if flip:
                    pts.reverse()
                    uvs.reverse()
                self.polygon(pts, uvs, smooth=smooth)

    def box(self, lo: Point, hi: Point, uv: UVRect | dict[str, UVRect | None]) -> None:
        """An axis-aligned box. `uv` is one rect for all faces or a dict keyed
        'x+', 'x-', 'y+', 'y-', 'z+', 'z-' (missing/None faces are skipped).
        On the side faces v runs upwards; on top/bottom u runs along X."""
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        rects = {k: uv for k in ("x+", "x-", "y+", "y-", "z+", "z-")} if not isinstance(uv, dict) else uv
        faces = {
            "x+": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
            "x-": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
            "y+": [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
            "y-": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
            "z+": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
            "z-": [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
        }
        for key, pts in faces.items():
            if rects.get(key):
                self.quad(*pts, uv=rects[key])

    def prism_xz(
        self, outline: Sequence[tuple[float, float]], y0: float, y1: float, uv_side: UVRect, uv_edge: UVRect
    ) -> None:
        """A convex polygon given in the (x, z) plane, extruded along Y from y0 to y1.
        The two big faces use `uv_side` (planar projection: u along x, v along z,
        scaled to the polygon's bounding box); the rim uses `uv_edge`."""
        xs = [p[0] for p in outline]
        zs = [p[1] for p in outline]
        x_lo, x_hi, z_lo, z_hi = min(xs), max(xs), min(zs), max(zs)
        centre = vec(sum(xs) / len(xs), (y0 + y1) / 2, sum(zs) / len(zs))
        u0, v0, u1, v1 = uv_side

        def project(x: float, z: float) -> tuple[float, float]:
            return (
                u0 + (u1 - u0) * (x - x_lo) / max(x_hi - x_lo, 1e-9),
                v0 + (v1 - v0) * (z - z_lo) / max(z_hi - z_lo, 1e-9),
            )

        for y in (y0, y1):
            self.polygon([(x, y, z) for x, z in outline], [project(x, z) for x, z in outline], outward_from=centre)
        for k, (xa, za) in enumerate(outline):
            xb, zb = outline[(k + 1) % len(outline)]
            self.quad((xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za), uv=uv_edge, outward_from=centre)

    def post(
        self,
        base: Point,
        height: float,
        radius: float,
        sides: int,
        uv: UVRect,
        top_radius: float | None = None,
        cap: UVRect | None = None,
        wobble: float = 0.0,
        seed: int = 0,
    ) -> None:
        """A vertical post (tapering prism with smooth normals).

        The side texture wraps once around the post (u) and runs up it (v).
        `cap` (a small UV rect) closes the top; `wobble` jitters the radius per
        side so that posts are not perfect machine turnings.
        """
        bx, by, bz = base
        rng = np.random.RandomState(seed)
        top_radius = radius if top_radius is None else top_radius
        jitter = 1 + rng.uniform(-wobble, wobble, sides)
        u0, v0, u1, v1 = uv
        key = ("post", bx, by, bz)
        for k in range(sides):
            a0 = 2 * math.pi * k / sides
            a1 = 2 * math.pi * (k + 1) / sides
            j0, j1 = jitter[k], jitter[(k + 1) % sides]
            p0 = (bx + radius * j0 * math.cos(a0), by + radius * j0 * math.sin(a0), bz)
            p1 = (bx + radius * j1 * math.cos(a1), by + radius * j1 * math.sin(a1), bz)
            q1 = (bx + top_radius * j1 * math.cos(a1), by + top_radius * j1 * math.sin(a1), bz + height)
            q0 = (bx + top_radius * j0 * math.cos(a0), by + top_radius * j0 * math.sin(a0), bz + height)
            ua, ub = u0 + (u1 - u0) * k / sides, u0 + (u1 - u0) * (k + 1) / sides
            self.polygon([p0, p1, q1, q0], [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], smooth=key)
        if cap:
            cu0, cv0, cu1, cv1 = cap
            centre = (bx, by, bz + height)
            ring = [
                (
                    bx + top_radius * jitter[k] * math.cos(2 * math.pi * k / sides),
                    by + top_radius * jitter[k] * math.sin(2 * math.pi * k / sides),
                    bz + height,
                )
                for k in range(sides)
            ]
            for k in range(sides):
                self.polygon(
                    [centre, ring[k], ring[(k + 1) % sides]],
                    [((cu0 + cu1) / 2, (cv0 + cv1) / 2), (cu0, cv0), (cu1, cv0)],
                    outward_from=(bx, by, bz + height - 1),
                )

    def rotate_z(self, angle: float) -> None:
        """Rotate every face about the vertical axis through the origin (radians)."""
        c, s = math.cos(angle), math.sin(angle)
        rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
        for face in self._faces:
            face.points = [rot @ p for p in face.points]
            face.normal = rot @ face.normal

    def beam(
        self,
        start: Point,
        end: Point,
        radius: float,
        sides: int,
        uv: UVRect,
        end_radius: float | None = None,
        cap: UVRect | None = None,
        wobble: float = 0.0,
        seed: int = 0,
    ) -> None:
        """A round beam between two points (any direction), smooth-shaded.

        u wraps once around the beam, v runs from `start` to `end`; `cap`
        closes both ends. Used for rafters, rails, ladders and crossed ridge poles.
        """
        p0, p1 = np.asarray(start, dtype=np.float64), np.asarray(end, dtype=np.float64)
        axis = p1 - p0
        axis /= np.linalg.norm(axis)
        helper = np.array([0.0, 0.0, 1.0]) if abs(axis[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
        e1 = np.cross(axis, helper)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(axis, e1)
        rng = np.random.RandomState(seed)
        jitter = 1 + rng.uniform(-wobble, wobble, sides)
        end_radius = radius if end_radius is None else end_radius
        key = ("beam", tuple(np.round(p0, 4)), tuple(np.round(p1, 4)))

        def ring(centre: np.ndarray, r: float, k: int) -> np.ndarray:
            a = 2 * math.pi * (k % sides) / sides
            return centre + r * jitter[k % sides] * (math.cos(a) * e1 + math.sin(a) * e2)

        u0, v0, u1, v1 = uv
        for k in range(sides):
            ua, ub = u0 + (u1 - u0) * k / sides, u0 + (u1 - u0) * (k + 1) / sides
            self.polygon(
                [ring(p0, radius, k), ring(p0, radius, k + 1), ring(p1, end_radius, k + 1), ring(p1, end_radius, k)],
                [(ua, v0), (ub, v0), (ub, v1), (ua, v1)],
                smooth=key,
                outward_from=(p0 + p1) / 2,
            )
        if cap:
            cu0, cv0, cu1, cv1 = cap
            for centre, r, other in ((p0, radius, p1), (p1, end_radius, p0)):
                for k in range(sides):
                    self.polygon(
                        [centre, ring(centre, r, k), ring(centre, r, k + 1)],
                        [((cu0 + cu1) / 2, (cv0 + cv1) / 2), (cu0, cv0), (cu1, cv0)],
                        outward_from=other,
                    )

    def tube(
        self,
        path: Sequence[Point],
        radii: Sequence[float | tuple[float, float]],
        sides: int,
        uv: UVRect,
        up: Point = (0.0, 0.0, 1.0),
        closed: bool = False,
        cap: UVRect | None = None,
        wobble: float = 0.0,
        seed: int = 0,
    ) -> None:
        """A smooth-shaded tube along a polyline, with a radius per path point.

        A radius is a number (round section) or `(a, b)`: semi-axes of an
        elliptical section along `e1` (across the path, perpendicular to `up`)
        and `e2` (the rest), so that flat things (bow limbs, stone blades,
        wooden spoons) can be lofted too. `closed` joins the last point to the
        first (rings, lashings). u wraps once round the section, v runs along
        the path; `cap` closes both ends of an open tube.
        """
        pts = [np.asarray(p, dtype=np.float64) for p in path]
        n = len(pts)
        assert n >= 2 and len(radii) == n
        up_v = np.asarray(up, dtype=np.float64)
        rng = np.random.RandomState(seed)
        jitter = 1 + rng.uniform(-wobble, wobble, sides)
        rings = []
        for i, c in enumerate(pts):
            prev, nxt = (
                pts[(i - 1) % n] if closed else pts[max(i - 1, 0)],
                pts[(i + 1) % n] if closed else pts[min(i + 1, n - 1)],
            )
            t = nxt - prev
            t /= np.linalg.norm(t)
            helper = up_v if abs(np.dot(t, up_v)) < 0.95 else np.array([1.0, 0.0, 0.0])
            e1 = np.cross(t, helper)
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(t, e1)
            a, b = radii[i] if isinstance(radii[i], tuple) else (radii[i], radii[i])
            rings.append(
                [
                    c
                    + jitter[k]
                    * (a * math.cos(2 * math.pi * k / sides) * e1 + b * math.sin(2 * math.pi * k / sides) * e2)
                    for k in range(sides)
                ]
            )
        u0, v0, u1, v1 = uv
        key = ("tube", seed, tuple(np.round(pts[0], 4)), n)
        segments = n if closed else n - 1
        for i in range(segments):
            j = (i + 1) % n
            va, vb = v0 + (v1 - v0) * i / segments, v0 + (v1 - v0) * (i + 1) / segments
            for k in range(sides):
                ua, ub = u0 + (u1 - u0) * k / sides, u0 + (u1 - u0) * (k + 1) / sides
                k2 = (k + 1) % sides
                self.polygon(
                    [rings[i][k], rings[i][k2], rings[j][k2], rings[j][k]],
                    [(ua, va), (ub, va), (ub, vb), (ua, vb)],
                    smooth=key,
                    outward_from=(pts[i] + pts[j]) / 2,
                )
        if cap and not closed:
            cu0, cv0, cu1, cv1 = cap
            for end, other in ((0, 1), (n - 1, n - 2)):
                for k in range(sides):
                    self.polygon(
                        [pts[end], rings[end][k], rings[end][(k + 1) % sides]],
                        [((cu0 + cu1) / 2, (cv0 + cv1) / 2), (cu0, cv0), (cu1, cv0)],
                        outward_from=pts[other],
                    )

    def scale(self, factor: float) -> None:
        """Scale every face about the origin (props are modelled in metres, then brought to the units' scale)."""
        for face in self._faces:
            face.points = [p * factor for p in face.points]
            face.area *= factor**2

    def swap_yz(self) -> None:
        """Exchange the Y and Z axes (a mirror: faces are re-wound to keep them front-facing).

        Lets a part be described in the engine's prop frame (x, up, depth) and written in Blender's (x, depth, up)."""
        for face in self._faces:
            face.points = [p[[0, 2, 1]] for p in face.points][::-1]
            face.uvs = face.uvs[::-1]
            face.normal = face.normal[[0, 2, 1]]

    def translate(self, offset: Point) -> None:
        d = np.asarray(offset, dtype=np.float64)
        for face in self._faces:
            face.points = [p + d for p in face.points]

    # --------------------------------------------------------------- output

    def triangle_count(self) -> int:
        return sum(len(f.points) - 2 for f in self._faces)

    def to_blender(self, name: str, collection=None):
        """Bake into a Blender mesh object with UVs and custom (smooth/flat) normals."""
        import bpy

        # Smooth normals: area-weighted average over faces sharing (position, key).
        accum: dict[tuple, np.ndarray] = {}

        def pkey(p: np.ndarray) -> tuple[int, int, int]:
            return (round(p[0] * 1e4), round(p[1] * 1e4), round(p[2] * 1e4))

        for face in self._faces:
            if face.smooth is not None:
                for p in face.points:
                    key = (pkey(p), face.smooth)
                    accum[key] = accum.get(key, np.zeros(3)) + face.normal * face.area

        vert_ids: dict[tuple, int] = {}
        verts: list[tuple[float, float, float]] = []
        polys: list[list[int]] = []
        loop_uvs: list[tuple[float, float]] = []
        loop_normals: list[tuple[float, float, float]] = []
        for face in self._faces:
            ids = []
            for p, uv in zip(face.points, face.uvs, strict=True):
                k = pkey(p)
                if k not in vert_ids:
                    vert_ids[k] = len(verts)
                    verts.append(tuple(p))
                ids.append(vert_ids[k])
                if face.smooth is not None:
                    n = accum[(k, face.smooth)]
                    n = n / (np.linalg.norm(n) or 1.0)
                else:
                    n = face.normal
                loop_uvs.append(uv)
                loop_normals.append(tuple(n))
            polys.append(ids)

        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], polys)
        uv_layer = mesh.uv_layers.new(name="UVMap")
        uv_layer.data.foreach_set("uv", [c for uv in loop_uvs for c in uv])
        mesh.normals_split_custom_set(loop_normals)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        (collection or bpy.context.scene.collection).objects.link(obj)
        return obj
