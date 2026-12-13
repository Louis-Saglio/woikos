"""Wattle-fenced livestock pen for Woikos.

    blender -b --factory-startup --python tools/blender/pen.py -- --out mod/art

Archaeology: Neolithic farmers kept cattle, sheep and goats in fenced yards and
byres; woven hazel or willow fences (wattle) on upright stakes are well
attested in waterlogged sites. The model is a round yard, 10 m across, with a
gap for a gate at the front (+Y) flanked by two taller gateposts, a hurdle
standing open beside it, a feeding trough and a heap of hay inside. The pen
is a ring, so its footprint is a circle of radius 5 m around the origin.

Layout (conventions of longhouse.py): ground at z = 0, front (gate) at +Y.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from woikos_art import materials
from woikos_art.geometry import MeshBuilder, smooth_noise
from woikos_art.model import Decal, Model, main
from woikos_art.texture import Atlas, Painted, fbm, hex_rgb, mix, smoothstep


RADIUS = 5.0
GAP = 2.2  # width of the gate gap, metres
FENCE_HEIGHT = 1.3
FENCE_THICKNESS = 0.14
STAKE_HEIGHT = 1.55
CELLS_PER_TILE, TILES = 4, 9  # 36 cells of 0.8 m around the ring
CELLS = CELLS_PER_TILE * TILES

DECAL_SIZE = 14.0  # metres, square
DECAL_PIXELS = (512, 512)

REGIONS = {
    "wattle": (8, 8, 256, 128),
    "post": (280, 8, 64, 128),
    "planks": (360, 8, 128, 128),
    "thatch": (8, 150, 200, 200),
    "dark": (230, 150, 64, 64),
}


def paint(atlas: Atlas) -> None:
    atlas.paint("wattle", materials.wattle(*atlas.size_of("wattle"), stakes=CELLS_PER_TILE), wrap_x=True)
    atlas.paint("post", materials.bark_post(*atlas.size_of("post")), wrap_x=True)
    atlas.paint("planks", materials.planks(*atlas.size_of("planks"), boards=4, seed=121), wrap_x=False)
    atlas.paint("thatch", materials.thatch(*atlas.size_of("thatch"), seed=131, bundle_rows=4), wrap_x=True)
    atlas.paint("dark", materials.dark(*atlas.size_of("dark")), wrap_x=False)


def paint_ground(h: int, w: int) -> tuple[Painted, np.ndarray]:
    """Churned mud and dung inside the ring, fading out into the grass; trodden bare near the gate."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    x = (xx / w - 0.5) * DECAL_SIZE
    y = (0.5 - yy / h) * DECAL_SIZE  # +Y (the gate) is up in the image
    r = np.sqrt(x**2 + y**2)
    ragged = fbm((h, w), beta=3.0, seed=301)
    edge = smoothstep(6.4, 5.2, r + (ragged - 0.5) * 1.6)
    earth = materials.packed_earth(h, w, seed=302)
    mud = mix(hex_rgb("#4C3B28"), hex_rgb("#6E5A3E"), fbm((h, w), beta=2.5, seed=303))
    dung = smoothstep(0.62, 0.7, fbm((h, w), beta=1.8, seed=304))
    rgb = mix(earth.rgb * 0.75, mud, smoothstep(5.5, 3.0, r)[..., None] * 0.9)
    rgb = mix(rgb, hex_rgb("#33291B"), dung * 0.6)
    straw = smoothstep(0.84, 0.9, fbm((h, w), beta=0.6, seed=305))
    rgb = mix(rgb, hex_rgb("#C7AE6C"), straw * 0.7)
    return Painted(np.clip(rgb, 0, 1), earth.height * 0.6 + dung * 2.0 - straw * 1.0), edge


def ring_point(radius: float, phi: float, z: float) -> tuple[float, float, float]:
    return radius * math.cos(phi), radius * math.sin(phi), z


def build(atlas: Atlas) -> MeshBuilder:
    b = MeshBuilder()
    post_uv = atlas.uv("post", 0, 0, 1, 1)
    dark = atlas.uv("dark", 0.1, 0.1, 0.9, 0.9)
    cap = atlas.uv("dark", 0.2, 0.2, 0.8, 0.8)

    half_gap = GAP / 2 / RADIUS
    phi0 = math.pi / 2 + half_gap  # the wattle starts beside the gap...
    span = 2 * math.pi - 2 * half_gap  # ...and runs round to the other side

    def phi_of(s: float) -> float:
        return phi0 + s * span

    def top(s: float) -> float:
        """Height of the fence's ragged top edge."""
        return FENCE_HEIGHT + 0.07 * smooth_noise(s * 12, 0.0, seed=31)[()]

    def wall(radius: float):
        def surface(s: float, t: float) -> tuple[float, float, float]:
            bulge = 0.02 * smooth_noise(s * 30, t * 3, seed=32)[()]
            return ring_point(radius + bulge, phi_of(s), t * top(s))

        return surface

    def wattle_uv(i: int, j: int) -> tuple[float, float, float, float]:
        u0, u1 = (i % CELLS_PER_TILE) / CELLS_PER_TILE, (i % CELLS_PER_TILE + 1) / CELLS_PER_TILE
        return atlas.uv("wattle", u0, j / 3, u1, (j + 1) / 3)

    outer, inner = RADIUS + FENCE_THICKNESS / 2, RADIUS - FENCE_THICKNESS / 2
    b.grid(wall(outer), CELLS, 3, wattle_uv, smooth="outer")
    b.grid(wall(inner), CELLS, 3, wattle_uv, flip=True, smooth="inner")
    b.grid(lambda s, t: ring_point(inner + t * (outer - inner), phi_of(s), top(s)), CELLS, 1, dark, flip=True)
    for s, inside in ((0.0, 0.3), (1.0, -0.3)):  # the fence's two ends at the gate
        p = phi_of(s)
        b.quad(
            ring_point(inner, p, 0),
            ring_point(outer, p, 0),
            ring_point(outer, p, top(s)),
            ring_point(inner, p, top(s)),
            uv=dark,
            outward_from=ring_point(RADIUS, p + inside, 0.5),
        )

    # Upright stakes at every cell boundary, alternating inside and outside the weave.
    for i in range(CELLS + 1):
        s = i / CELLS
        radius = RADIUS + (FENCE_THICKNESS / 2) * (1 if i % 2 else -1)
        height = STAKE_HEIGHT + 0.12 * smooth_noise(i * 1.7, 0.0, seed=33)[()]
        x, y, _ = ring_point(radius, phi_of(s), 0)
        b.post((x, y, 0.0), height, 0.065, 6, post_uv, top_radius=0.03, cap=cap, wobble=0.15, seed=i)

    # Gateposts: taller and stouter, set at both ends of the gap.
    for s in (0.0, 1.0):
        x, y, _ = ring_point(RADIUS, phi_of(s), 0)
        b.post((x, y, 0.0), 2.15, 0.12, 8, post_uv, top_radius=0.1, cap=cap, wobble=0.08, seed=200 + int(s))

    # The hurdle (gate leaf), a wattle panel swung open outside, hinged on the first gatepost.
    hx, hy, _ = ring_point(RADIUS, phi_of(0.0), 0)
    radial = np.array([math.cos(phi0), math.sin(phi0)])
    toward_gap = np.array([math.sin(phi0), -math.cos(phi0)])
    direction = radial * 0.75 + toward_gap * 0.45
    direction /= np.linalg.norm(direction)
    leaf_len, leaf_h = 1.7, 1.2

    def leaf(s: float, t: float) -> tuple[float, float, float]:
        return hx + direction[0] * s * leaf_len, hy + direction[1] * s * leaf_len, 0.1 + t * leaf_h

    leaf_uv = atlas.uv("wattle", 0, 0.1, 0.5, 0.95)
    b.grid(leaf, 4, 2, leaf_uv)
    b.grid(leaf, 4, 2, leaf_uv, flip=True)
    for z in (0.1, 0.1 + leaf_h):
        b.beam((hx, hy, z), (hx + direction[0] * leaf_len, hy + direction[1] * leaf_len, z), 0.04, 5, post_uv)

    # Feeding trough along the inside of the far side, and a heap of hay beside it.
    plank_uv = atlas.uv("planks", 0, 0, 1, 1)
    b.box(
        (-1.1, -3.55, 0.0),
        (1.1, -3.05, 0.42),
        {"x+": plank_uv, "x-": plank_uv, "y+": plank_uv, "y-": plank_uv, "z-": plank_uv, "z+": dark},
    )
    b.box((-0.95, -3.45, 0.32), (0.95, -3.15, 0.43), {"z+": atlas.uv("thatch", 0.2, 0.2, 0.6, 0.5)})
    cx, cy, rr = 2.2, -2.2, 0.85

    def hay(s: float, t: float) -> tuple[float, float, float]:
        theta, elev = 2 * math.pi * s, 0.5 * math.pi * t
        bump = 1 + 0.12 * smooth_noise(theta * 2, t * 3, seed=34)[()]
        return (
            cx + rr * bump * math.cos(theta) * math.cos(elev),
            cy + rr * bump * math.sin(theta) * math.cos(elev),
            0.7 * rr * math.sin(elev),
        )

    b.grid(hay, 10, 4, atlas.uv("thatch", 0, 0.2, 1, 1), smooth="hay")
    return b


MODEL = Model(
    name="pen",
    atlas_size=512,
    regions=REGIONS,
    paint=paint,
    build=build,
    normal_strength=1.6,
    decals=(Decal("pen_ground", DECAL_PIXELS, paint_ground, normal_strength=2.0),),
)

if __name__ == "__main__":
    main(MODEL)
