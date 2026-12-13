"""Building parts shared by several Woikos models.

Atlas region names are a convention across models (docs/ART.md): `thatch`,
`ridge`, `butts`, `underside` (roof), `daub`, `planks`, `post`, `hide`,
`dark`. A part uses the regions it needs and fails loudly (KeyError) when a
model's atlas lacks one.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .geometry import MeshBuilder, smooth_noise
from .texture import Atlas


@dataclass(frozen=True)
class GabledRoof:
    """A thatched gabled roof: two slopes meeting in a ridge along Y.

    All lengths in metres. `half_length` is the roof's own half-length along Y
    (it overhangs the walls, which end at `wall_half_length`); `eave_x` the
    lateral reach of the slopes; `wall_x` where the outer wall faces stand,
    under the roof.
    """

    ridge_z: float
    eave_x: float
    half_length: float
    wall_half_length: float
    wall_x: float
    pitch_deg: float = 45.0
    thickness: float = 0.55  # vertical thickness of the thatch
    cells_y: int = 28  # grid cells along the ridge: a multiple of `tiles`
    cells_x: int = 7  # grid cells from ridge to eaves
    tiles: int = 4  # the thatch texture repeats this many times along the ridge
    ridge_width: float = 0.85  # half-width of the ridge capping
    seed: int = 3

    @property
    def slope(self) -> float:
        return math.tan(math.radians(self.pitch_deg))

    def under_z(self, x: float) -> float:
        """Height of the underside of the thatch at lateral position x."""
        return self.ridge_z - self.thickness - abs(x) * self.slope

    def surface(self, side: int, y: float, t: float) -> tuple[float, float, float]:
        """Point of the slope on `side` (±1); t = 0 at the ridge, 1 at the eaves.

        A plane with a gentle convex bulge, unevenness and drooping, ragged
        eaves, so that it does not look like a sheet of plywood."""
        x = t * self.eave_x
        z = self.ridge_z - x * self.slope
        z += 0.10 * math.sin(math.pi * t) * self.eave_x / 4.35
        z += 0.08 * smooth_noise(y * 0.7, x * 0.9, seed=self.seed)[()] * (0.3 + t)
        z -= 0.10 * t**3 * (0.5 + 0.5 * smooth_noise(y, 0.0, seed=self.seed + 1)[()])
        return side * x, y, z


def gabled_roof(b: MeshBuilder, atlas: Atlas, roof: GabledRoof) -> None:
    """Slopes, eave edges, undersides, gable overhangs and the ridge capping."""
    cells_per_tile = roof.cells_y // roof.tiles
    half = roof.half_length

    def along(s: float) -> float:
        return -half + s * 2 * half

    def tile_u(i: int) -> tuple[float, float]:
        return (i % cells_per_tile) / cells_per_tile, (i % cells_per_tile + 1) / cells_per_tile

    for side in (-1, 1):
        flip = side > 0

        def slope_uv(i: int, j: int) -> tuple[float, float, float, float]:
            u0, u1 = tile_u(i)
            return atlas.uv("thatch", u0, 1 - j / roof.cells_x, u1, 1 - (j + 1) / roof.cells_x)

        b.grid(
            lambda s, t, side=side: roof.surface(side, along(s), t),
            roof.cells_y,
            roof.cells_x,
            slope_uv,
            flip=flip,
            smooth=("roof", side),
        )

        # Eaves: the cut ends of the thatch bundles.
        def eave(s: float, t: float, side=side) -> tuple[float, float, float]:
            x, y, z = roof.surface(side, along(s), 1.0)
            return x, y, z - t * roof.thickness

        def eave_uv(i: int, _j: int) -> tuple[float, float, float, float]:
            u0, u1 = tile_u(i)
            return atlas.uv("butts", u0, 1, u1, 0)

        b.grid(eave, roof.cells_y, 1, eave_uv, flip=flip)

        # Underside of the overhang along the wall, in smoke-darkened straw.
        def underside(s: float, t: float, side=side) -> tuple[float, float, float]:
            x = side * (roof.eave_x - t * (roof.eave_x - roof.wall_x))
            return x, along(s), roof.under_z(x)

        b.grid(underside, roof.cells_y, 1, lambda _i, _j: atlas.uv("underside", 0, 0, 1, 1), flip=flip)

    # Gable overhangs: the thatch edge facing outwards, and the underside.
    for end in (-1, 1):
        y_end = end * half
        for side in (-1, 1):

            def edge(s: float, t: float, side=side, y_end=y_end) -> tuple[float, float, float]:
                x, y, z = roof.surface(side, y_end, s)
                return x, y, z - t * roof.thickness

            # s runs from the ridge to the eaves along ±x, t downwards: the winding depends on the signs.
            b.grid(edge, roof.cells_x, 1, lambda _i, _j: atlas.uv("butts", 0, 1, 1, 0), flip=(end * side) > 0)
            wall_y = end * roof.wall_half_length
            under = [
                (0.0, wall_y, roof.under_z(0)),
                (side * roof.eave_x, wall_y, roof.under_z(roof.eave_x)),
                (side * roof.eave_x, y_end, roof.under_z(roof.eave_x)),
                (0.0, y_end, roof.under_z(0)),
            ]
            b.quad(*under, uv=atlas.uv("underside", 0, 0, 1, 1), outward_from=(side * 2.0, wall_y, roof.ridge_z + 3.0))

    # Ridge capping: a thick arched roll of straw bound with cords.
    arc_cells = 8
    w = roof.ridge_width

    def ridge(s: float, t: float) -> tuple[float, float, float]:
        y = -half - 0.12 + s * (2 * half + 0.24)
        theta = math.pi * t
        sag = 0.05 * smooth_noise(y * 0.5, 0.0, seed=roof.seed + 2)[()]
        # The arch springs from the slopes' surface at x = ±w and rises 1.1 w above it.
        return -w * math.cos(theta), y, roof.ridge_z - w * roof.slope - 0.1 + 1.3 * w * math.sin(theta) + sag

    ridge_tiles = max(1, roof.cells_y // 7)
    b.grid(
        ridge,
        roof.cells_y,
        arc_cells,
        lambda i, j: atlas.uv(
            "ridge",
            (i % (roof.cells_y // ridge_tiles)) / (roof.cells_y // ridge_tiles),
            1 - j / arc_cells,
            (i % (roof.cells_y // ridge_tiles) + 1) / (roof.cells_y // ridge_tiles),
            1 - (j + 1) / arc_cells,
        ),
        flip=True,
        smooth="ridge",
    )
    for end in (-1, 1):
        y = end * (half + 0.12)
        pts = [ridge(0.5, k / arc_cells) for k in range(arc_cells + 1)]
        u0, v0, u1, v1 = atlas.uv("butts", 0, 0, 1, 1)
        b.polygon(
            [(x, y, z) for x, _, z in pts],
            [(u0 + (u1 - u0) * k / arc_cells, (v0 + v1) / 2) for k in range(arc_cells + 1)],
            outward_from=(0, -end * 3.0, roof.ridge_z - 1.0),
        )


def crossed_ridge_poles(b: MeshBuilder, atlas: Atlas, roof: GabledRoof) -> None:
    """The ridge poles crossing above each gable, a common reconstruction detail."""
    uv = atlas.uv("post", 0, 0, 1, 1)
    cap = atlas.uv("dark", 0.2, 0.2, 0.8, 0.8)
    for end in (-1, 1):
        y = end * (roof.half_length + 0.1)
        base = roof.ridge_z - roof.ridge_width * roof.slope - 0.3
        for sx in (-1, 1):
            b.beam(
                (sx * roof.ridge_width * 0.9, y, base),
                (-sx * roof.ridge_width * 0.5, y + end * 0.15, base + 1.9),
                0.07,
                6,
                uv,
                cap=cap,
            )


def daub_wall(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y_lo: float,
    y_hi: float,
    z_lo: float,
    z_hi: float,
    outward: int,
    tile_length: float,
    seed: int = 6,
    cells_per_tile: int = 4,
    cells_z: int = 4,
) -> None:
    """A wattle-and-daub wall face at lateral position `x`, facing `outward` (±1 along X).

    The daub texture repeats every `tile_length` metres along Y; the surface
    bulges a little between posts and flares at the foot."""
    length = y_hi - y_lo
    tiles = max(1, round(length / tile_length))
    cells_y = tiles * cells_per_tile
    height = z_hi - z_lo

    def wall(s: float, t: float) -> tuple[float, float, float]:
        y = y_lo + s * length
        z = z_lo + t * height
        bulge = 0.05 * smooth_noise(y * 0.9, z * 0.9, seed=seed + outward)[()] + 0.04 * (1 - t)
        return x + outward * (bulge - 0.02), y, z

    def uv(i: int, j: int) -> tuple[float, float, float, float]:
        u0, u1 = (i % cells_per_tile) / cells_per_tile, (i % cells_per_tile + 1) / cells_per_tile
        return atlas.uv("daub", u0 * 0.99, j / cells_z, u1 * 0.99, (j + 1) / cells_z)

    b.grid(wall, cells_y, cells_z, uv, flip=(outward < 0), smooth=("wall", x, outward))


def posts_along(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y_lo: float,
    y_hi: float,
    count: int,
    height: float,
    radius: float,
    seed: int = 0,
    top_scale: float = 0.88,
) -> None:
    """A row of `count` posts along Y at lateral position x, evenly spaced from y_lo to y_hi."""
    uv = atlas.uv("post", 0, 0, 1, 1)
    cap = atlas.uv("dark", 0.2, 0.2, 0.8, 0.8)
    for k in range(count):
        y = y_lo + (y_hi - y_lo) * k / max(count - 1, 1)
        b.post((x, y, 0.0), height, radius, 8, uv, top_radius=radius * top_scale, cap=cap, wobble=0.12, seed=seed + k)


def gable_end(
    b: MeshBuilder,
    atlas: Atlas,
    roof: GabledRoof,
    y_in: float,
    y_out: float,
    z_floor: float,
    wall_top: float,
    half_width: float,
    region: str = "daub",
    door: tuple[float, float] | None = None,
) -> None:
    """A solid gable wall between y_in and y_out, from z_floor up to the thatch underside.

    `door` = (half width, height above z_floor) cuts a doorway through it (the
    caller adds the frame and whatever hangs in it). The lower part uses the
    region's full height; the triangle above it a calm band of the same region
    (`daub`'s painted frieze would not fit there)."""
    uv_low = atlas.uv(region, 0.0, 0.0, 0.88, 1.0)
    uv_up = atlas.uv(region, 0.0, 0.2, 0.9, 0.62)
    edge = atlas.uv("dark", 0.1, 0.1, 0.9, 0.9)
    hw = half_width

    def rect(x_lo: float, x_hi: float, z_lo: float, z_hi: float) -> None:
        b.prism_xz([(x_lo, z_lo), (x_hi, z_lo), (x_hi, z_hi), (x_lo, z_hi)], y_in, y_out, uv_low, edge)

    if door:
        dw, dh = door
        rect(-hw, -dw, z_floor, wall_top)
        rect(dw, hw, z_floor, wall_top)
        rect(-dw, dw, z_floor + dh, wall_top)
    else:
        rect(-hw, hw, z_floor, wall_top)
    outline = [
        (-hw, wall_top),
        (hw, wall_top),
        (hw, roof.under_z(hw)),
        (0.0, roof.under_z(0.0)),
        (-hw, roof.under_z(hw)),
    ]
    b.prism_xz(outline, y_in, y_out, uv_up, edge)


def plank_gable_end(
    b: MeshBuilder,
    atlas: Atlas,
    roof: GabledRoof,
    y0: float,
    y1: float,
    z_floor: float,
    half_width: float,
    boards: int,
    seed: int = 77,
) -> None:
    """A thick wall of vertical split-oak planks filling a gable, each plank set a little
    out of line. `boards` must match the painter of the `planks` region."""
    width = 2 * half_width / boards
    for k in range(boards):
        x_lo, x_hi = -half_width + k * width + 0.012, -half_width + (k + 1) * width - 0.012
        top = lambda x: roof.under_z(x) - 0.01  # noqa: E731
        outline = [(x_lo, z_floor), (x_hi, z_floor), (x_hi, top(x_hi))]
        if x_lo < 0 < x_hi:
            outline.append((0.0, top(0.0)))
        outline.append((x_lo, top(x_lo)))
        shift = 0.05 * smooth_noise(float(k), 0.0, seed=seed)[()]
        b.prism_xz(
            outline,
            y0 + shift,
            y1 + shift,
            atlas.uv("planks", k / boards, 0.02, (k + 1) / boards, 0.98),
            atlas.uv("planks", 0.0, 0.3, 0.05, 0.9),
        )
