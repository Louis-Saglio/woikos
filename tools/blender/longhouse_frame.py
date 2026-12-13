"""Under-construction look of the Linear Pottery longhouse: its frame of posts.

    blender -b --factory-startup --python tools/blender/longhouse_frame.py -- --out mod/art

The five longitudinal rows of posts of the real house (two wall rows, three
inner rows carrying the roof) standing in their post holes, joined by a few
cross beams, at the footprint of `longhouse.py`. Posts of the inner rows are
taller (the ridge row tallest), so that the roof's profile can be read.
Used as the foundation actor `structures/woikos/fndn_longhouse.xml`.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from woikos_art import materials
from woikos_art.geometry import MeshBuilder
from woikos_art.model import Model, main
from woikos_art.texture import Atlas


HALF_LENGTH = 12.8  # outermost post rows of the walls end a little inside the end walls
WALL_X = 3.3
ROWS = [  # (x, height) of the five post rows
    (-WALL_X, 2.4),
    (-1.7, 4.4),
    (0.0, 5.9),
    (1.7, 4.4),
    (WALL_X, 2.4),
]
POSTS_PER_ROW = 14

REGIONS = {"post": (8, 8, 128, 256), "dark": (160, 8, 64, 64)}


def paint(atlas: Atlas) -> None:
    atlas.paint("post", materials.bark_post(*atlas.size_of("post")), wrap_x=True)
    atlas.paint("dark", materials.dark(*atlas.size_of("dark")), wrap_x=False)


def build(atlas: Atlas) -> MeshBuilder:
    b = MeshBuilder()
    post_uv = atlas.uv("post", 0, 0, 1, 1)
    cap = atlas.uv("dark", 0.2, 0.2, 0.8, 0.8)
    ys = [-HALF_LENGTH + k * 2 * HALF_LENGTH / (POSTS_PER_ROW - 1) for k in range(POSTS_PER_ROW)]
    for r, (x, height) in enumerate(ROWS):
        for k, y in enumerate(ys):
            # Posts of a row differ a little in height and lean: they were set by hand.
            h = height * (1 + 0.03 * math.sin(k * 2.3 + r))
            b.post(
                (x + 0.03 * math.sin(k * 1.7 + r), y, 0.0),
                h,
                0.17 if x else 0.2,
                8,
                post_uv,
                top_radius=0.14,
                cap=cap,
                wobble=0.1,
                seed=10 * r + k,
            )
    # Cross beams tying the rows at three stations, and a ridge purlin resting on the middle row's head.
    for y in (ys[2], ys[7], ys[11]):
        b.beam((-WALL_X, y, 2.35), (WALL_X, y, 2.35), 0.1, 6, post_uv, cap=cap)
    b.beam((0.0, -HALF_LENGTH, 5.95), (0.0, ys[6], 5.95), 0.11, 6, post_uv, cap=cap)
    return b


MODEL = Model(name="longhouse_frame", atlas_size=512, regions=REGIONS, paint=paint, build=build, normal_strength=1.6)

if __name__ == "__main__":
    main(MODEL)
