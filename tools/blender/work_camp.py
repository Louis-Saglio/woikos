"""Work camp for Woikos: a lean-to of wattle and bark beside a woodpile and a chopping block.

    blender -b --factory-startup --python tools/blender/work_camp.py -- --out mod/art

Archaeology: crews felling timber or digging clay far from the village need a roof for the night
and a place to keep their tools dry; a lean-to of posts and bark is the simplest. Footprint about
6 x 6 m around the origin (obstruction 5 x 5). The lean-to opens to the front (+Y); in front stand
a chopping block with an axe stuck in it and split logs, and to the side a woodpile and a bundle of
rods. Layout as longhouse.py.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from woikos_art.camps import REGIONS, Place, bundle, hearth, lean_to, paint, paint_camp_ground, pot, woodpile
from woikos_art.geometry import MeshBuilder
from woikos_art.model import Decal, Model, main
from woikos_art.texture import Atlas


DECAL_SIZE = 9.0


def paint_ground(h: int, w: int):
    return paint_camp_ground(h, w, DECAL_SIZE, [(0.5, 1.6, 0.35)], seed=331)


def build(atlas: Atlas) -> MeshBuilder:
    b = MeshBuilder()
    # The lean-to: open towards +Y (local +X turned a quarter turn), at the back of the camp.
    lean_to(
        b,
        atlas,
        Place(0.0, -1.6, math.pi / 2),
        width=3.4,
        depth=2.0,
        front_height=1.9,
        back_height=0.9,
        cover="bark",
        seed=3,
    )
    # Inside, a bed of hides and a bundle.
    bundle(b, atlas, Place(-0.8, -1.9, math.radians(8)), length=1.4, radius=0.2, seed=2, region="hide")
    # In front: chopping block with an axe-less wedge, split logs, a small fire.
    post_uv, caps = atlas.uv("post"), atlas.uv("log_ends")
    b.post((1.4, 1.2, 0.0), 0.5, 0.26, 10, post_uv, cap=caps, wobble=0.06, seed=3)
    rng = np.random.RandomState(4)
    for k in range(6):
        x, y = 0.9 + rng.uniform(-0.9, 0.9), 0.5 + rng.uniform(-0.6, 1.0)
        a = rng.uniform(0, math.pi)
        d = np.array([math.cos(a), math.sin(a)]) * 0.28
        b.tube([(x - d[0], y - d[1], 0.07), (x + d[0], y + d[1], 0.07)], [0.07, 0.07], 6, post_uv, cap=caps, seed=k)
    hearth(b, atlas, 0.5, 1.6, radius=0.35, seed=5, logs=False)
    woodpile(b, atlas, Place(-2.4, 0.6, math.radians(75)), length=1.2, rows=4, seed=7)
    bundle(
        b, atlas, Place(2.3, -0.6, math.radians(80)), length=1.5, radius=0.15, seed=6, region="post"
    )  # bundle of rods
    pot(b, atlas, 2.1, 0.9, radius=0.15, height=0.28, seed=3)
    return b


MODEL = Model(
    name="work_camp",
    atlas_size=512,
    regions=REGIONS,
    paint=paint,
    build=build,
    normal_strength=1.6,
    texture="camps",
    decals=(Decal("work_camp_ground", (512, 512), paint_ground, normal_strength=2.0),),
)

if __name__ == "__main__":
    main(MODEL)
