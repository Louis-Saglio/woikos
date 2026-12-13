"""The founders' camp for Woikos: what a group of settlers puts up on arrival, before the first longhouse.

    blender -b --factory-startup --python tools/blender/founders_camp.py -- --out mod/art

Archaeology: the first LBK settlers arrived with their cattle, seed corn and pots, and lived in light
shelters (lean-tos, tents of hide and bark, or simply under the wagons' lee, if they had wagons: they had
none) until the first houses stood. A central fire under a tripod, jars of Linear Pottery ware, bundles
of grain sacks and hides, bundles of poles: nothing here is attested as such, everything is plausible.

Footprint about 10 x 10 m around the origin (obstruction 9 x 9). Two lean-tos open on the fire (one with
the owner's colour on its hide), a tripod over the hearth with a hanging jar, bundles of goods, jars, a
rack of hides and a stack of poles. Layout as longhouse.py.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


from woikos_art.camps import (
    REGIONS,
    Place,
    bundle,
    drying_rack,
    hearth,
    lean_to,
    paint,
    paint_camp_ground,
    pot,
    woodpile,
)
from woikos_art.geometry import MeshBuilder
from woikos_art.model import Decal, Model, main
from woikos_art.texture import Atlas


DECAL_SIZE = 14.0


def paint_ground(h: int, w: int):
    return paint_camp_ground(h, w, DECAL_SIZE, [(0.0, 0.0, 0.7)], seed=321)


def facing_fire(x: float, y: float) -> Place:
    return Place(x, y, math.atan2(-y, -x))


def tripod(b: MeshBuilder, atlas: Atlas, height: float = 1.7) -> None:
    """Three poles leaning together over the fire, a cord and a jar hanging from the crossing."""
    post_uv, caps = atlas.uv("post"), atlas.uv("log_ends")
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        b.beam(
            (1.0 * math.cos(a), 1.0 * math.sin(a), 0.0),
            (0.05 * math.cos(a), 0.05 * math.sin(a), height + 0.15),
            0.04,
            6,
            post_uv,
            end_radius=0.03,
            cap=caps,
            seed=k,
        )
    b.beam((0.0, 0.0, height - 0.02), (0.0, 0.0, 1.0), 0.008, 4, atlas.uv("sack", 0.7, 0.0, 1.0, 0.3))
    pot(b, atlas, 0.0, 0.0, radius=0.22, height=0.32, seed=9)
    # Lift the hanging jar: pot() stands on the ground, so rebuilding it higher is done by the caller's frame;
    # here the jar simply hangs just above the logs (the fire is under it).


def build(atlas: Atlas) -> MeshBuilder:
    b = MeshBuilder()
    hearth(b, atlas, 0.0, 0.0, radius=0.7, seed=3, logs=True)
    tripod(b, atlas)
    # Two lean-tos open on the fire.
    lean_to(
        b,
        atlas,
        facing_fire(-3.0, 2.6),
        width=3.0,
        depth=2.2,
        front_height=1.9,
        back_height=0.9,
        cover="hide_player",
        seed=1,
    )
    lean_to(
        b, atlas, facing_fire(3.2, -2.2), width=3.4, depth=2.2, front_height=1.8, back_height=0.85, cover="hide", seed=2
    )
    # Goods: sacks of seed corn and bundles of hides near the lean-tos, jars round the fire.
    bundle(b, atlas, Place(-1.3, 0.9, math.radians(20)), length=0.9, radius=0.24, seed=1)
    bundle(b, atlas, Place(-1.9, 0.2, math.radians(-10)), length=0.8, radius=0.22, seed=2)
    bundle(b, atlas, Place(1.7, -0.9, math.radians(60)), length=1.0, radius=0.24, seed=3, region="hide")
    bundle(b, atlas, Place(1.1, -1.6, math.radians(10)), length=0.7, radius=0.2, seed=4)
    bundle(
        b, atlas, Place(-3.9, -0.6, math.radians(80)), length=1.3, radius=0.17, seed=5, region="post"
    )  # bundle of poles
    for k, (px, py, r, hgt) in enumerate(
        [(1.3, 0.8, 0.2, 0.38), (1.7, 1.2, 0.15, 0.3), (0.8, 1.5, 0.18, 0.33), (-0.9, -1.1, 0.19, 0.36)]
    ):
        pot(b, atlas, px, py, radius=r, height=hgt, seed=k)
    drying_rack(b, atlas, Place(1.0, 3.9, math.radians(5)), width=1.8, height=1.5, seed=4)
    woodpile(b, atlas, Place(-3.0, -3.2, math.radians(40)), length=1.1, rows=3, seed=8)
    return b


MODEL = Model(
    name="founders_camp",
    atlas_size=512,
    regions=REGIONS,
    paint=paint,
    build=build,
    normal_strength=1.6,
    texture="camps",
    decals=(Decal("founders_camp_ground", (512, 512), paint_ground, normal_strength=2.0),),
)

if __name__ == "__main__":
    main(MODEL)
