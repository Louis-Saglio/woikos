"""Palisade segment of split oak stakes for Woikos.

    blender -b --factory-startup --python tools/blender/palisade.py -- --out mod/art

Archaeology: Linear Pottery settlements were sometimes ringed by ditches and
palisades (Köln-Lindenthal, Herxheim, Darion): rows of split oak trunks set
upright in a trench, their tips sharpened.

One straight segment, 4 m long along Y and 0.7 m thick, made of two staggered
rows of stakes 0.4 m apart (so the segment's ends tile with a neighbour's at
the same spacing), pointed tips between 2.9 m and 3.5 m high, and two rails
lashed along the inner side. Segments laid end to end along the model's Z axis
make a wall.
"""

import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from woikos_art import materials
from woikos_art.geometry import MeshBuilder, smooth_noise
from woikos_art.model import Model, main
from woikos_art.texture import Atlas


SPACING = 0.4
ROW_X = 0.11  # the two rows stand at x = ±ROW_X
STAKE_RADIUS = 0.2
BASE_HEIGHT = 2.85
TIP_LENGTH = 0.5

REGIONS = {"oak": (8, 8, 64, 128), "post": (96, 8, 64, 128), "dark": (176, 8, 64, 64)}


def paint(atlas: Atlas) -> None:
    atlas.paint("oak", materials.split_oak(*atlas.size_of("oak"), stakes=1), wrap_x=True)
    atlas.paint("post", materials.bark_post(*atlas.size_of("post")), wrap_x=True)
    atlas.paint("dark", materials.dark(*atlas.size_of("dark")), wrap_x=False)


def build(atlas: Atlas) -> MeshBuilder:
    b = MeshBuilder()
    oak = atlas.uv("oak", 0, 0, 1, 1)
    tip = atlas.uv("oak", 0, 0.85, 1, 1)
    cap = atlas.uv("dark", 0.2, 0.2, 0.8, 0.8)

    rows = [(-ROW_X, [SPACING * k + SPACING / 2 for k in range(-5, 5)]), (ROW_X, [SPACING * k for k in range(-5, 5)])]
    for r, (x, ys) in enumerate(rows):
        for k, y in enumerate(ys):
            height = BASE_HEIGHT + 0.25 * (
                smooth_noise(y * 1.3, r * 5.0, seed=41)[()] + 0.3 * smooth_noise(y * 5.0, r, seed=42)[()]
            )
            x_lean = x + 0.015 * smooth_noise(y * 2.0, r, seed=43)[()]
            seed = 20 * r + k
            b.post(
                (x_lean, y, 0.0), height, STAKE_RADIUS, 7, oak, top_radius=STAKE_RADIUS * 0.97, wobble=0.1, seed=seed
            )
            b.post(
                (x_lean, y, height),
                TIP_LENGTH,
                STAKE_RADIUS * 0.97,
                7,
                tip,
                top_radius=0.03,
                cap=cap,
                wobble=0.1,
                seed=seed,
            )

    # Two rails lashed along the inner (+x) side.
    for z in (0.95, 2.0):
        b.beam(
            (ROW_X + STAKE_RADIUS + 0.05, -2.0, z),
            (ROW_X + STAKE_RADIUS + 0.05, 2.0, z),
            0.07,
            6,
            atlas.uv("post", 0, 0, 1, 1),
            cap=cap,
        )
    return b


MODEL = Model(name="palisade", atlas_size=256, regions=REGIONS, paint=paint, build=build, normal_strength=1.6)

if __name__ == "__main__":
    main(MODEL)
