"""Raised granary for Woikos.

    blender -b --factory-startup --python tools/blender/granary.py -- --out mod/art

Archaeology: the Linear Pottery culture certainly stored grain in pits and
pots. A small hut raised on posts (a "Speicher") is a common reading of the
square post settings found beside LBK houses, and the model follows that
hypothesis: a daub-walled, thatched hut on six posts, 1.3 m above the ground
(against rodents and damp), with a door at the front, reached by a ladder.
A wooden disc on each post stops the rats.

Layout (see longhouse.py for the conventions): long axis along Y, front (door
and ladder) at +Y, ground at z = 0. Footprint about 4.5 m × 4.5 m with the
roof, platform 3.4 × 4.3 m, ridge at 4.6 m.
"""

import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from woikos_art import materials
from woikos_art.geometry import MeshBuilder
from woikos_art.model import Model, main
from woikos_art.parts import GabledRoof, crossed_ridge_poles, daub_wall, gable_end, gabled_roof, plank_gable_end
from woikos_art.texture import Atlas


WALL_X = 1.5  # outer faces of the long walls
WALL_HALF_LENGTH = 1.75  # outer faces of the gable walls
FLOOR_Z = 1.3  # top of the platform's beams
DECK_TOP = 1.42  # top of the floor boards
WALL_TOP = 2.75
POST_X, POST_YS = 1.35, (-1.5, 0.0, 1.5)
DOOR_HALF_WIDTH, DOOR_HEIGHT = 0.4, 1.25
PLANKS = 8

ROOF = GabledRoof(
    ridge_z=4.6,
    eave_x=2.3,
    half_length=2.45,
    wall_half_length=WALL_HALF_LENGTH,
    wall_x=WALL_X,
    pitch_deg=42.0,
    thickness=0.42,
    cells_y=12,
    cells_x=5,
    tiles=2,
    ridge_width=0.5,
    seed=13,
)

REGIONS = {
    "thatch": (8, 8, 240, 216),
    "daub": (264, 8, 240, 180),
    "ridge": (264, 208, 240, 90),
    "planks": (8, 244, 240, 200),
    "post": (264, 314, 64, 128),
    "dark": (344, 314, 64, 64),
    "butts": (8, 460, 240, 32),
    "underside": (264, 460, 240, 44),
}


def paint(atlas: Atlas) -> None:
    for name, painter, wrap_x in [
        ("thatch", lambda h, w: materials.thatch(h, w, seed=5, bundle_rows=4), True),
        ("daub", materials.daub, True),
        ("ridge", materials.thatch_ridge, True),
        ("planks", lambda h, w: materials.planks(h, w, boards=PLANKS, seed=57), False),
        ("post", materials.bark_post, True),
        ("dark", materials.dark, False),
        ("butts", materials.reed_butts, True),
        ("underside", materials.thatch_underside, True),
    ]:
        atlas.paint(name, painter(*atlas.size_of(name)), wrap_x=wrap_x)


def build(atlas: Atlas) -> MeshBuilder:
    b = MeshBuilder()
    post_uv = atlas.uv("post", 0, 0, 1, 1)
    plank_uv = atlas.uv("planks", 0, 0.05, 1, 0.5)
    cap = atlas.uv("dark", 0.2, 0.2, 0.8, 0.8)

    # Six posts, each with a rat guard: a wooden disc.
    for sx in (-1, 1):
        for k, y in enumerate(POST_YS):
            b.post(
                (sx * POST_X, y, 0.0),
                FLOOR_Z,
                0.16,
                8,
                post_uv,
                top_radius=0.14,
                cap=cap,
                wobble=0.1,
                seed=50 + k + 5 * sx,
            )
            b.post(
                (sx * POST_X, y, 0.78),
                0.07,
                0.4,
                10,
                post_uv,
                cap=atlas.uv("post", 0, 0.2, 0.5, 0.6),
                wobble=0.05,
                seed=60 + k,
            )

    # Platform: two sills across the posts' heads, floor boards on top.
    for y in POST_YS:
        b.box((-1.7, y - 0.1, FLOOR_Z - 0.14), (1.7, y + 0.1, FLOOR_Z), post_uv)
    b.box(
        (-1.7, -1.95, FLOOR_Z),
        (1.7, 2.45, DECK_TOP),
        {"z+": plank_uv, "x+": plank_uv, "x-": plank_uv, "y+": plank_uv, "y-": plank_uv},
    )

    # Walls: daub on the long sides; planks at the back, daub and a door at the front.
    for side in (-1, 1):
        daub_wall(
            b,
            atlas,
            side * WALL_X,
            -WALL_HALF_LENGTH,
            WALL_HALF_LENGTH,
            DECK_TOP,
            WALL_TOP,
            outward=side,
            tile_length=3.5,
            seed=21,
        )
        b.box(
            (side * WALL_X - 0.15, -WALL_HALF_LENGTH - 0.05, WALL_TOP - 0.02),
            (side * WALL_X + 0.15, WALL_HALF_LENGTH + 0.05, WALL_TOP + 0.12),
            post_uv,
        )
    plank_gable_end(b, atlas, ROOF, -WALL_HALF_LENGTH, -WALL_HALF_LENGTH + 0.3, DECK_TOP, WALL_X, PLANKS, seed=79)
    y_in, y_out = WALL_HALF_LENGTH - 0.25, WALL_HALF_LENGTH
    gable_end(
        b, atlas, ROOF, y_in, y_out, DECK_TOP, WALL_TOP, WALL_X, region="planks", door=(DOOR_HALF_WIDTH, DOOR_HEIGHT)
    )
    dark = atlas.uv("dark", 0.1, 0.1, 0.9, 0.9)
    d = DOOR_HALF_WIDTH
    b.quad(
        (-d, y_in, DECK_TOP),
        (d, y_in, DECK_TOP),
        (d, y_in, DECK_TOP + DOOR_HEIGHT),
        (-d, y_in, DECK_TOP + DOOR_HEIGHT),
        uv=dark,
    )
    b.box((-d - 0.12, y_out - 0.05, DECK_TOP), (-d, y_out + 0.08, DECK_TOP + DOOR_HEIGHT + 0.1), post_uv)
    b.box((d, y_out - 0.05, DECK_TOP), (d + 0.12, y_out + 0.08, DECK_TOP + DOOR_HEIGHT + 0.1), post_uv)
    b.box(
        (-d - 0.12, y_out - 0.05, DECK_TOP + DOOR_HEIGHT),
        (d + 0.12, y_out + 0.08, DECK_TOP + DOOR_HEIGHT + 0.12),
        post_uv,
    )

    gabled_roof(b, atlas, ROOF)
    crossed_ridge_poles(b, atlas, ROOF)

    # Ladder: two rails and rungs, leaning against the porch.
    top, foot_y = (DECK_TOP + 0.1, 2.45), 3.25
    for sx in (-1, 1):
        b.beam((sx * 0.3, foot_y, 0.0), (sx * 0.3, top[1], top[0]), 0.06, 6, post_uv, cap=cap)
    for k in range(1, 6):
        t = k / 6
        y, z = foot_y + (top[1] - foot_y) * t, top[0] * t
        b.beam((-0.3, y, z), (0.3, y, z), 0.045, 5, post_uv)
    return b


MODEL = Model(name="granary", atlas_size=512, regions=REGIONS, paint=paint, build=build, normal_strength=1.6)

if __name__ == "__main__":
    main(MODEL)
