"""Hunter-gatherer camp for Woikos: three domed hide huts round a hearth.

    blender -b --factory-startup --python tools/blender/forager_camp.py -- --out mod/art

Archaeology: Mesolithic bands of central Europe lived in small seasonal camps of light huts (bent rods
under hides, bark and reed), with an open fire-place of fire-cracked stones in front, hides stretched on
frames, and bundles of meat and tools. Nothing of this is preserved above ground; the huts follow the
post-hole rings of Star Carr and the ethnographic parallels, scaled to a family each.

Footprint about 8 x 8 m around the origin (obstruction 7 x 7). Layout (as longhouse.py): ground at z = 0,
Y is the front axis (a camp has no front: the huts open on the fire in the middle).
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from woikos_art.camps import (
    REGIONS,
    Place,
    bundle,
    dome_hut,
    drying_rack,
    hearth,
    paint,
    paint_camp_ground,
    pot,
    woodpile,
)
from woikos_art.geometry import MeshBuilder
from woikos_art.model import Decal, Model, main
from woikos_art.texture import Atlas


DECAL_SIZE = 12.0
HUTS = [  # (angle round the fire in degrees, distance, radius, height)
    (70.0, 2.3, 1.7, 1.9),
    (190.0, 2.35, 1.6, 1.8),
    (310.0, 2.3, 1.65, 1.85),
]


def paint_ground(h: int, w: int):
    return paint_camp_ground(h, w, DECAL_SIZE, [(0.0, 0.0, 0.7)], seed=311)


def build(atlas: Atlas) -> MeshBuilder:
    b = MeshBuilder()
    hearth(b, atlas, 0.0, 0.0, radius=0.6, seed=3)
    for k, (deg, dist, radius, height) in enumerate(HUTS):
        a = math.radians(deg)
        hx, hy = dist * math.cos(a), dist * math.sin(a)
        dome_hut(b, atlas, Place(hx, hy, math.atan2(-hy, -hx)), radius, height, seed=k * 7 + 1, tinted_bands=(k == 0))
    # Furniture of the camp: hides on a frame, firewood, a jar beside the fire, bundles at the huts' doors.
    drying_rack(b, atlas, Place(-2.9, 2.8, math.radians(-30)), width=1.6, height=1.45, seed=5)
    woodpile(b, atlas, Place(2.9, 1.2, math.radians(80)), length=1.0, rows=3, seed=6)
    pot(b, atlas, 0.95, -0.35, radius=0.19, height=0.36, seed=1)
    pot(b, atlas, -0.85, 0.65, radius=0.15, height=0.28, seed=2)
    bundle(b, atlas, Place(-0.9, -1.4, math.radians(25)), length=0.8, radius=0.2, seed=3)
    bundle(b, atlas, Place(0.3, 1.2, math.radians(-40)), length=0.7, radius=0.18, seed=4, region="hide")
    return b


MODEL = Model(
    name="forager_camp",
    atlas_size=512,
    regions=REGIONS,
    paint=paint,
    build=build,
    normal_strength=1.6,
    texture="camps",
    decals=(Decal("forager_camp_ground", (512, 512), paint_ground, normal_strength=2.0),),
)

if __name__ == "__main__":
    main(MODEL)
