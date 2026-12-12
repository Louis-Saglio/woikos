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
from woikos_art.parts import GabledRoof, crossed_ridge_poles, daub_wall, gabled_roof, posts_along  # noqa: E402
from woikos_art.model import Decal, Model, main  # noqa: E402
from woikos_art.texture import Atlas, Painted, fbm, hex_rgb, mix, smoothstep  # noqa: E402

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

ROOF_CELLS_Y, ROOF_CELLS_X = 28, 7  # roof grid: 4 tiles of 7 cells along the ridge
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


# Ground decal (actor props/structures/woikos/longhouse_ground.xml repeats these sizes):
# trampled earth around the house and the long clay pits dug beside the walls.
DECAL_WIDTH, DECAL_DEPTH = 15.5, 33.0
DECAL_PIXELS = (512, 1024)
PIT_X = 5.7  # distance of the pits' axes from the house axis
PIT_HALF_LENGTH, PIT_HALF_WIDTH = (8.8, 7.6), (1.15, 1.0)  # per side (-x, +x): pits are never alike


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


def paint_ground(h: int, w: int) -> tuple[Painted, np.ndarray]:
    """Trampled loess around the house, with two long irregular clay pits (daub clay was dug there).

    Pixel (row, col) → model-frame position: x along the columns (centred), z along
    the rows (centred); the pits lie at x = ±PIT_X."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    x = (xx / w - 0.5) * DECAL_WIDTH
    z = (yy / h - 0.5) * DECAL_DEPTH
    wobble = fbm((h, w), beta=3.0, seed=201)
    wobble2 = fbm((h, w), beta=2.2, seed=202)

    # Trampled area: a rounded rectangle slightly larger than the roof, with a ragged border.
    d = (np.abs(x) / 6.6) ** 2.4 + (np.abs(z) / 15.2) ** 2.4 + (wobble - 0.5) * 0.5
    trample = smoothstep(1.0, 0.6, d)

    earth = materials.packed_earth(h, w, seed=203)
    rgb, height = earth.rgb, earth.height * 0.4
    # Pits: chains of overlapping ellipses, so that outlines are lumpy like real digging.
    pit = np.zeros((h, w))
    for k, side in enumerate((-1, 1)):
        for centre_z, half_len, half_w, dx in [(-0.45, 0.55, 1.0, 0.0), (0.35, 0.5, 0.85, 0.35), (0.0, 1.0, 0.7, -0.15)]:
            cz = centre_z * PIT_HALF_LENGTH[k] * 0.9
            ax, az = PIT_HALF_WIDTH[k] * half_w, PIT_HALF_LENGTH[k] * half_len
            dd = ((x - side * (PIT_X + dx)) / ax) ** 2 + ((z - cz) / az) ** 2 + (wobble2 - 0.5) * 0.5
            pit = np.maximum(pit, smoothstep(1.0, 0.55, dd))
    mud = mix(hex_rgb("#4F3C28"), hex_rgb("#7A6347"), fbm((h, w), beta=2.5, seed=204))
    rim = smoothstep(0.0, 0.5, pit) * smoothstep(1.0, 0.5, pit)  # ring around each pit
    rgb = mix(rgb, mud, pit)
    rgb = rgb * (1 + 0.18 * rim)[..., None]
    height = height - pit * 9.0 + rim * 3.0
    alpha = np.maximum(trample * 0.92, pit)
    return Painted(np.clip(rgb, 0, 1), height), alpha


# ------------------------------------------------------------------ geometry


ROOF = GabledRoof(
    ridge_z=RIDGE_Z, eave_x=EAVE_X, half_length=ROOF_HALF_LENGTH, wall_half_length=HALF_LENGTH, wall_x=WALL_X,
    pitch_deg=45.0, thickness=THATCH, cells_y=ROOF_CELLS_Y, cells_x=ROOF_CELLS_X, tiles=4, ridge_width=0.85,
)


def build_walls(b: MeshBuilder, atlas: Atlas) -> None:
    post_uv = atlas.uv("post", 0, 0, 1, 1)
    for side in (-1, 1):
        daub_wall(b, atlas, side * WALL_X, -HALF_LENGTH, HALF_LENGTH, 0.0, WALL_HEIGHT, outward=side, tile_length=3.25)
        # Wall plate: the horizontal timber the roof rests on.
        x_lo, x_hi = (WALL_X - 0.28, WALL_X + 0.22) if side > 0 else (-WALL_X - 0.22, -WALL_X + 0.28)
        b.box((x_lo, -HALF_LENGTH - 0.1, WALL_HEIGHT - 0.02), (x_hi, HALF_LENGTH + 0.1, PLATE_TOP), post_uv)
        # Wall posts every two metres, standing proud of the daub, plus corner posts.
        posts_along(b, atlas, side * (WALL_X - 0.02), -HALF_LENGTH + 0.2, HALF_LENGTH - 0.2, 14, PLATE_TOP - 0.02, 0.17, seed=100 * (side + 2))


def build_ends(b: MeshBuilder, atlas: Atlas) -> None:
    half = WALL_X
    y_in, y_out = HALF_LENGTH - WALL_THICKNESS, HALF_LENGTH

    def gable_outline(x_lo: float, x_hi: float, z_lo: float) -> list[tuple[float, float]]:
        """Polygon between x_lo and x_hi, from z_lo up to the thatch underside."""
        pts = [(x_lo, z_lo), (x_hi, z_lo), (x_hi, ROOF.under_z(x_hi))]
        if x_lo < 0 < x_hi:
            pts.append((0.0, ROOF.under_z(0.0)))
        pts.append((x_lo, ROOF.under_z(x_lo)))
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
        outline = [(x_lo, 0.0), (x_hi, 0.0), (x_hi, ROOF.under_z(x_hi) - 0.01)]
        if x_lo < 0 < x_hi:
            outline.append((0.0, ROOF.under_z(0.0) - 0.01))
        outline.append((x_lo, ROOF.under_z(x_lo) - 0.01))
        shift = 0.05 * smooth_noise(np.array(float(k)), np.array(0.0), seed=77)[()]
        b.prism_xz(
            outline, plank_y0 + shift, plank_y1 + shift,
            atlas.uv("planks", k / PLANKS, 0.02, (k + 1) / PLANKS, 0.98), atlas.uv("planks", 0.0, 0.3, 0.05, 0.9),
        )


def build_mesh(atlas: Atlas) -> MeshBuilder:
    b = MeshBuilder()
    gabled_roof(b, atlas, ROOF)
    crossed_ridge_poles(b, atlas, ROOF)
    build_walls(b, atlas)
    build_ends(b, atlas)
    return b


MODEL = Model(
    name="longhouse", atlas_size=1024, regions=REGIONS, paint=paint, build=build_mesh, normal_strength=1.6,
    decals=(Decal("longhouse_ground", DECAL_PIXELS, paint_ground, normal_strength=2.5),),
)

if __name__ == "__main__":
    main(MODEL)
