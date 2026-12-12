"""Linear Pottery (LBK, c. 5300 BC) longhouse for Woikos.

    blender -b --factory-startup --python tools/blender/longhouse.py -- --out mod/art

Archaeology (broad strokes, see docs/ART.md): a rectangular post-built house,
15-40 m long and 5.5-7 m wide, with five rows of posts (two wall rows, three
inner rows carrying the roof), walls of wattle and daub, a steep gabled thatch
roof. One end often had a thicker plank wall. Clay for the daub was dug from
long pits beside the walls (see `longhouse_ground.py`).

Layout (Blender axes; the game's Z axis is Blender's Y, see geometry.py):

- the long axis runs along Y, centred on the origin, ground at z = 0;
- **the front (door) is the +Y end**, the plank wall the -Y end;
- 26 m between the end walls, 7 m between the outer faces of the long walls,
  walls 2.1 m high under a 45° roof whose ridge stands 6.4 m high; the
  thatch overhangs walls and gables.

The texture atlas is described by REGIONS below; the roof, walls and ridge
repeat their tile along the building (UV tiling by segments).
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402

from woikos_art import materials  # noqa: E402
from woikos_art.geometry import MeshBuilder, smooth_noise  # noqa: E402
from woikos_art.model import Model, main  # noqa: E402
from woikos_art.texture import Atlas  # noqa: E402

# ------------------------------------------------------------------ dimensions (metres)
HALF_LENGTH = 13.0  # end walls' outer faces at y = ±13
WALL_X = 3.5  # outer face of the long walls
WALL_THICKNESS = 0.32
WALL_HEIGHT = 2.12  # top of the daub; the wall plate sits above
PLATE_TOP = 2.34
RIDGE_Z = 6.4
EAVE_X = 4.35  # the roof surface reaches the eaves at |x| = 4.35, z = 2.05 (45°)
THATCH = 0.55  # vertical thickness of the thatch
ROOF_HALF_LENGTH = 13.9  # the gables overhang by 0.9 m
DOOR_HALF_WIDTH = 0.65
DOOR_HEIGHT = 2.0

ROOF_CELLS_Y, ROOF_CELLS_X = 28, 7  # 4 tiles of 7 cells along the ridge
WALL_CELLS_Y, WALL_CELLS_Z = 32, 4  # 8 tiles of 4 cells
PLANKS = 15

REGIONS = {
    "thatch": (8, 8, 500, 440),
    "daub": (528, 8, 488, 360),
    "ridge": (528, 388, 330, 190),
    "planks": (8, 468, 360, 320),
    "post": (388, 468, 128, 256),
    "hide": (528, 598, 200, 240),
    "dark": (748, 598, 100, 100),
    "butts": (8, 808, 500, 64),
    "underside": (8, 892, 500, 110),
}


def under_z(x: float) -> float:
    """Height of the underside of the thatch at lateral position x (45° pitch)."""
    return RIDGE_Z - THATCH - abs(x)


def paint(atlas: Atlas) -> None:
    for name, painter, wrap_x, wrap_y in [
        ("thatch", materials.thatch, True, False),
        ("daub", materials.daub, True, False),
        ("ridge", materials.thatch_ridge, True, False),
        ("planks", lambda h, w: materials.planks(h, w, boards=PLANKS), False, False),
        ("post", materials.bark_post, True, False),
        ("hide", materials.hide, False, False),
        ("dark", materials.dark, False, False),
        ("butts", materials.reed_butts, True, False),
        ("underside", materials.thatch_underside, True, False),
    ]:
        atlas.paint(name, painter(*atlas.size_of(name)), wrap_x=wrap_x, wrap_y=wrap_y)


# ------------------------------------------------------------------ geometry


def roof_point(side: int, y: float, t: float) -> tuple[float, float, float]:
    """Point of the thatched slope on `side` (±1): t = 0 at the ridge, 1 at the eaves.

    The surface is a plane at 45° with a gentle convex bulge and hand-made
    unevenness, so that it does not look like a sheet of plywood."""
    x = t * EAVE_X
    z = RIDGE_Z - x
    z += 0.10 * math.sin(math.pi * t)  # thatch bulges between ridge and eaves
    z += 0.08 * smooth_noise(y * 0.7, x * 0.9, seed=3)[()] * (0.3 + t)
    z -= 0.10 * t**3 * (0.5 + 0.5 * smooth_noise(y, 0.0, seed=4)[()])  # ragged, drooping eaves
    return side * x, y, z


def build_roof(b: MeshBuilder, atlas: Atlas) -> None:
    ys = lambda s: -ROOF_HALF_LENGTH + s * 2 * ROOF_HALF_LENGTH  # noqa: E731
    cells_per_tile = ROOF_CELLS_Y // 4

    for side in (-1, 1):
        flip = side > 0

        def roof_uv(i: int, j: int) -> tuple[float, float, float, float]:
            u0, u1 = (i % cells_per_tile) / cells_per_tile, (i % cells_per_tile + 1) / cells_per_tile
            return atlas.uv("thatch", u0, 1 - j / ROOF_CELLS_X, u1, 1 - (j + 1) / ROOF_CELLS_X)

        b.grid(lambda s, t: roof_point(side, ys(s), t), ROOF_CELLS_Y, ROOF_CELLS_X, roof_uv, flip=flip, smooth=("roof", side))

        # Eaves: the cut ends of the thatch bundles.
        def eave(s: float, t: float) -> tuple[float, float, float]:
            x, y, z = roof_point(side, ys(s), 1.0)
            return x, y, z - t * THATCH

        def eave_uv(i: int, j: int) -> tuple[float, float, float, float]:
            u0, u1 = (i % cells_per_tile) / cells_per_tile, (i % cells_per_tile + 1) / cells_per_tile
            return atlas.uv("butts", u0, 1, u1, 0)

        b.grid(eave, ROOF_CELLS_Y, 1, eave_uv, flip=flip)

        # Underside of the overhang along the wall, in smoke-darkened straw.
        def underside(s: float, t: float) -> tuple[float, float, float]:
            x = side * (EAVE_X - t * (EAVE_X - WALL_X))
            return x, ys(s), under_z(x) + 0.0

        b.grid(underside, ROOF_CELLS_Y, 1, lambda i, j: atlas.uv("underside", 0, 0, 1, 1), flip=flip)

    # Gable overhangs: the thatch edge facing outwards, and the underside.
    for end in (-1, 1):
        y_end = end * ROOF_HALF_LENGTH
        for side in (-1, 1):

            def edge(s: float, t: float, side=side, y_end=y_end) -> tuple[float, float, float]:
                x, y, z = roof_point(side, y_end, s)
                return x, y, z - t * THATCH

            # s runs from the ridge to the eaves along ±x, t downwards: the winding depends on the sign.
            flip = (end * side) > 0
            b.grid(edge, ROOF_CELLS_X, 1, lambda i, j: atlas.uv("butts", 0, 1, 1, 0), flip=flip)
            under = [
                (0.0, end * HALF_LENGTH, under_z(0)),
                (side * EAVE_X, end * HALF_LENGTH, under_z(EAVE_X)),
                (side * EAVE_X, y_end, under_z(EAVE_X)),
                (0.0, y_end, under_z(0)),
            ]
            b.quad(*under, uv=atlas.uv("underside", 0, 0, 1, 1), outward_from=(side * 2.0, end * HALF_LENGTH, 9.0))

    # Ridge capping: a thick arched roll of straw bound with cords.
    n_arc = 8

    def ridge(s: float, t: float) -> tuple[float, float, float]:
        y = -ROOF_HALF_LENGTH - 0.12 + s * (2 * ROOF_HALF_LENGTH + 0.24)
        theta = math.pi * t
        sag = 0.05 * smooth_noise(y * 0.5, 0.0, seed=5)[()]
        return -0.85 * math.cos(theta), y, 5.5 + 1.1 * math.sin(theta) + sag

    b.grid(
        ridge,
        28,
        n_arc,
        lambda i, j: atlas.uv("ridge", (i % 4) / 4, 1 - j / n_arc, (i % 4 + 1) / 4, 1 - (j + 1) / n_arc),
        flip=True,
        smooth="ridge",
    )
    for end in (-1, 1):
        y = end * (ROOF_HALF_LENGTH + 0.12)
        arc = [ridge(0.5, k / n_arc) for k in range(n_arc + 1)]
        pts = [(x, y, z) for x, _, z in arc]
        u0, v0, u1, v1 = atlas.uv("butts", 0, 0, 1, 1)
        b.polygon(pts, [(u0 + (u1 - u0) * k / n_arc, v0 + (v1 - v0) * 0.5) for k in range(n_arc + 1)], outward_from=(0, -end * 3.0, 5.0))


def build_walls(b: MeshBuilder, atlas: Atlas) -> None:
    cells_per_tile = WALL_CELLS_Y // 8
    for side in (-1, 1):
        # Daub outer face, bulging and sagging a little between the posts.
        def wall(s: float, t: float, side=side) -> tuple[float, float, float]:
            y = -HALF_LENGTH + s * 2 * HALF_LENGTH
            z = t * WALL_HEIGHT
            bulge = 0.05 * smooth_noise(y * 0.9, z * 0.9, seed=6 + side)[()] + 0.04 * (1 - t)  # flares at the foot
            return side * (WALL_X + bulge - 0.02), y, z

        def wall_uv(i: int, j: int) -> tuple[float, float, float, float]:
            u0, u1 = (i % cells_per_tile) / cells_per_tile, (i % cells_per_tile + 1) / cells_per_tile
            return atlas.uv("daub", u0 * 0.99, j / WALL_CELLS_Z, u1 * 0.99, (j + 1) / WALL_CELLS_Z)

        b.grid(wall, WALL_CELLS_Y, WALL_CELLS_Z, wall_uv, flip=(side < 0), smooth=("wall", side))

        # Wall plate: the horizontal timber the roof rests on.
        x_lo, x_hi = (WALL_X - 0.28, WALL_X + 0.22) if side > 0 else (-WALL_X - 0.22, -WALL_X + 0.28)
        post_uv = atlas.uv("post", 0, 0, 1, 1)
        b.box((x_lo, -HALF_LENGTH - 0.1, WALL_HEIGHT - 0.02), (x_hi, HALF_LENGTH + 0.1, PLATE_TOP), post_uv)

        # Wall posts every two metres, standing proud of the daub, plus corner posts.
        ys = [-HALF_LENGTH + 0.2 + k * (2 * HALF_LENGTH - 0.4) / 13 for k in range(14)]
        for k, y in enumerate(ys):
            b.post(
                (side * (WALL_X - 0.02), y, 0.0), PLATE_TOP - 0.02, 0.17, 8, post_uv, top_radius=0.15,
                cap=atlas.uv("dark", 0.2, 0.2, 0.8, 0.8), wobble=0.12, seed=100 * (side + 2) + k,
            )


def build_ends(b: MeshBuilder, atlas: Atlas) -> None:
    half = WALL_X
    y_in, y_out = HALF_LENGTH - WALL_THICKNESS, HALF_LENGTH

    def gable_outline(x_lo: float, x_hi: float, z_lo: float) -> list[tuple[float, float]]:
        """Polygon between x_lo and x_hi, from z_lo up to the thatch underside."""
        pts = [(x_lo, z_lo), (x_hi, z_lo), (x_hi, under_z(x_hi))]
        if x_lo < 0 < x_hi:
            pts.append((0.0, under_z(0.0)))
        pts.append((x_lo, under_z(x_lo)))
        return pts

    # ---- front (+Y): wattle and daub with a doorway
    daub_low = atlas.uv("daub", 0.0, 0.0, 0.88, 1.0)
    daub_up = atlas.uv("daub", 0.0, 0.2, 0.9, 0.62)  # the part of the tile without the painted band
    edge_uv = atlas.uv("dark", 0.1, 0.1, 0.9, 0.9)
    d = DOOR_HALF_WIDTH
    # Lower parts either side of the door, up to the wall height.
    for x_lo, x_hi in ((-half, -d), (d, half)):
        b.prism_xz([(x_lo, 0.0), (x_hi, 0.0), (x_hi, WALL_HEIGHT), (x_lo, WALL_HEIGHT)], y_in, y_out, daub_low, edge_uv)
    # Above the door and the whole gable above the wall height.
    b.prism_xz([(-d, DOOR_HEIGHT), (d, DOOR_HEIGHT), (d, WALL_HEIGHT), (-d, WALL_HEIGHT)], y_in, y_out, daub_low, edge_uv)
    b.prism_xz(gable_outline(-half, half, WALL_HEIGHT), y_in, y_out, daub_up, edge_uv)
    # Door: dark recess, jambs, frame posts, lintel and a hide curtain.
    dark = atlas.uv("dark", 0.1, 0.1, 0.9, 0.9)
    b.quad((-d, y_in, 0), (d, y_in, 0), (d, y_in, DOOR_HEIGHT), (-d, y_in, DOOR_HEIGHT), uv=dark)
    post_uv = atlas.uv("post", 0, 0, 1, 1)
    for sx in (-1, 1):
        b.post((sx * (d + 0.14), y_out + 0.06, 0.0), 2.28, 0.15, 8, post_uv, top_radius=0.13, cap=atlas.uv("dark", 0.2, 0.2, 0.8, 0.8), wobble=0.1, seed=900 + sx)
    b.box((-d - 0.32, y_in - 0.06, DOOR_HEIGHT), (d + 0.32, y_out + 0.14, DOOR_HEIGHT + 0.3), post_uv)

    def curtain(s: float, t: float) -> tuple[float, float, float]:
        # A hide hanging inside the doorway, bunched up at one side and ragged at the foot.
        x = -d + 0.04 + s * (2 * d - 0.08)
        z = DOOR_HEIGHT - 0.03 - t * (DOOR_HEIGHT - 0.12 + 0.12 * math.sin(s * 9))
        y = y_out - 0.12 + 0.06 * math.sin(s * math.pi * 3) * (0.3 + t) + 0.12 * s * (1 - t) * 0
        return x, y, z

    b.grid(curtain, 6, 6, atlas.uv("hide", 0.03, 0.97, 0.97, 0.03), flip=True)
    b.grid(curtain, 6, 6, atlas.uv("hide", 0.03, 0.97, 0.97, 0.03))

    # ---- back (-Y): thick wall of vertical split-oak planks
    plank_y0, plank_y1 = -HALF_LENGTH, -HALF_LENGTH + 0.5
    width = 2 * half / PLANKS
    for k in range(PLANKS):
        x_lo, x_hi = -half + k * width, -half + (k + 1) * width
        gap = 0.012
        x_lo, x_hi = x_lo + gap, x_hi - gap
        outline = [(x_lo, 0.0), (x_hi, 0.0), (x_hi, under_z(x_hi) - 0.01)]
        if x_lo < 0 < x_hi:
            outline.append((0.0, under_z(0.0) - 0.01))
        outline.append((x_lo, under_z(x_lo) - 0.01))
        shift = 0.05 * smooth_noise(np.array(float(k)), np.array(0.0), seed=77)[()]
        b.prism_xz(
            outline, plank_y0 + shift, plank_y1 + shift,
            atlas.uv("planks", k / PLANKS, 0.02, (k + 1) / PLANKS, 0.98), atlas.uv("planks", 0.0, 0.3, 0.05, 0.9),
        )


def build_mesh(atlas: Atlas) -> MeshBuilder:
    b = MeshBuilder()
    build_roof(b, atlas)
    build_walls(b, atlas)
    build_ends(b, atlas)
    return b


MODEL = Model(name="longhouse", atlas_size=1024, regions=REGIONS, paint=paint, build=build_mesh, normal_strength=1.6)

if __name__ == "__main__":
    main(MODEL)
