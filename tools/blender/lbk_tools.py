"""Hand-held tools and weapons of the Linear Pottery (LBK) farmers and the hunter-gatherers.

    blender -b --factory-startup --python tools/blender/lbk_tools.py -- --out mod/art

One atlas (`textures/skins/props/woikos/lbk_tools.png`), seven static meshes
(`meshes/props/woikos/*.dae`) wired to the vanilla skeleton's prop points by
the actors in `art/actors/props/units/woikos/`:

| mesh        | what                                                          | attach point  |
|-------------|---------------------------------------------------------------|---------------|
| adze        | shoe-last adze (Schuhleistenkeil): polished blade on a knee   | weapon_R      |
| hoe         | the same adze on a long haft, for tilling                     | weapon_R      |
| axe         | polished stone axe in a wooden head                           | weapon_L/R    |
| knife       | flint blade, bone/wood grip, lashing                          | weapon_R      |
| pick        | red-deer antler pick                                          | weapon_R      |
| bow         | Holmegaard-type elm self-bow, 1.4 m, string on the +Y side    | weapon_bow    |
| quiver_back | bark/leather quiver with fletched arrows                      | back          |

Sources for the shapes: docs/research (RESEARCH.md section 11): the adze is a
long narrow polished blade hafted crosswise like an adze on a knee of wood;
the self-bow is an elm stave with a flat belly (Holmegaard); no metal.

The *prop frame* is the one of the vanilla props (art/meshes/props/tool_axe.dae):
the engine reads the Blender model's Z axis as the prop's long axis (the
handle runs up it, grip at the origin), X is where the blade points, and Y is
the thickness (the bow's string side is +Y). Models are written in metres and
scaled by `UNITS_PER_METRE` to the skeleton's scale (a 1.72 m person is 3.85
mesh units tall).
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from woikos_art import materials
from woikos_art.geometry import MeshBuilder
from woikos_art.model import PropSet, main
from woikos_art.texture import Atlas


UNITS_PER_METRE = 3.85 / 1.72

REGIONS = {
    "wood": (8, 8, 150, 150),
    "elm": (176, 8, 150, 150),
    "stone": (344, 8, 150, 150),
    "flint": (8, 176, 150, 150),
    "cord": (176, 176, 150, 150),
    "leather": (344, 176, 150, 150),
    "antler": (8, 344, 150, 150),
    "feather": (176, 344, 150, 150),
}


def paint(atlas: Atlas) -> None:
    for name, painted in [
        ("wood", materials.grain_wood(*atlas.size_of("wood"), seed=121)),
        ("elm", materials.grain_wood(*atlas.size_of("elm"), seed=122, light="#A9703F", dark="#5E3A20")),
        ("stone", materials.polished_stone(*atlas.size_of("stone"))),
        ("flint", materials.flint(*atlas.size_of("flint"))),
        ("cord", materials.cord(*atlas.size_of("cord"))),
        ("leather", materials.leather(*atlas.size_of("leather"))),
        ("antler", materials.antler(*atlas.size_of("antler"))),
        ("feather", materials.feather(*atlas.size_of("feather"))),
    ]:
        atlas.paint(name, painted, wrap_x=True, wrap_y=True)


def lashing(
    b: MeshBuilder, atlas: Atlas, centre, axis: str, radius: float, turns: int, spacing: float, thickness: float = 0.006
) -> None:
    """Rings of cord around a part: `axis` is the direction the part runs in ('x' or 'z')."""
    cord = atlas.uv("cord")
    cx, cy, cz = centre
    for k in range(turns):
        off = (k - (turns - 1) / 2) * spacing
        ring = []
        for i in range(10):
            a = 2 * math.pi * i / 10
            if axis == "x":
                ring.append((cx + off, cy + radius * math.cos(a), cz + radius * math.sin(a)))
            else:
                ring.append((cx + radius * math.cos(a), cy + radius * math.sin(a), cz + off))
        b.tube(ring, [thickness] * 10, 5, cord, closed=True, seed=k)


def haft(b: MeshBuilder, atlas: Atlas, path, radii, seed: int = 1, region: str = "wood") -> None:
    b.tube(
        path, radii, 8, atlas.uv(region), up=(0, 1, 0), cap=atlas.uv(region, 0.2, 0.2, 0.8, 0.8), wobble=0.06, seed=seed
    )


def adze(atlas: Atlas, length: float = 0.62, thick: float = 0.016) -> MeshBuilder:
    """Shoe-last adze: a bent haft (the grip vertical, the knee turning forward to +X) with the
    narrow, high-backed polished blade lashed on top of the knee; its cutting end overhangs the knee,
    the edge a line along Y."""
    b = MeshBuilder()
    knee_z = length
    path = [
        (0, 0, -0.04),
        (0, 0, 0.12),
        (0.004, 0, 0.30),
        (0.012, 0, length - 0.16),
        (0.03, 0, length - 0.07),
        (0.07, 0, knee_z - 0.015),
        (0.15, 0, knee_z),
    ]
    radii = [thick * 0.9, thick, thick * 1.0, thick * 1.05, thick * 1.25, thick * 1.3, thick * 1.1]
    haft(b, atlas, path, radii, seed=3)
    # The blade: 22 cm long, 4.4 cm wide, an arched back and a flat sole; the edge end tapers.
    z0 = knee_z + thick * 1.1
    blade = [
        (0.02, 0, z0 + 0.004),
        (0.08, 0, z0 + 0.01),
        (0.15, 0, z0 + 0.014),
        (0.22, 0, z0 + 0.008),
        (0.265, 0, z0 - 0.004),
    ]
    b.tube(
        blade,
        [(0.018, 0.012), (0.021, 0.015), (0.022, 0.016), (0.02, 0.012), (0.016, 0.003)],
        8,
        atlas.uv("stone"),
        up=(0, 0, 1),
        cap=atlas.uv("stone", 0.2, 0.2, 0.8, 0.8),
    )
    lashing(b, atlas, (0.07, 0, z0 - 0.004), "x", 0.036, 3, 0.022)
    return b


def hoe(atlas: Atlas) -> MeshBuilder:
    return adze(atlas, length=0.95, thick=0.017)


def axe(atlas: Atlas) -> MeshBuilder:
    """Stone axe: straight haft, a knob of wood at its head, the polished celt through it, edge to +X."""
    b = MeshBuilder()
    top = 0.64
    haft(
        b,
        atlas,
        [(0, 0, -0.04), (0, 0, 0.2), (0.004, 0, 0.45), (0, 0, top - 0.08)],
        [0.017, 0.017, 0.018, 0.022],
        seed=4,
    )
    # Head: a thick knob of wood the celt is set in (a socket in the real thing).
    b.tube(
        [(0, 0, top - 0.12), (0, 0, top - 0.04), (0, 0, top + 0.02)],
        [0.03, 0.036, 0.026],
        8,
        atlas.uv("wood", 0, 0, 1, 0.6),
        up=(0, 1, 0),
        cap=atlas.uv("wood", 0.2, 0.2, 0.8, 0.8),
        wobble=0.05,
        seed=5,
    )
    zc = top - 0.045
    celt = [(-0.01, 0, zc), (0.06, 0, zc), (0.14, 0, zc), (0.19, 0, zc)]
    b.tube(
        celt,
        [(0.024, 0.016), (0.027, 0.017), (0.034, 0.013), (0.042, 0.002)],
        8,
        atlas.uv("stone"),
        up=(0, 1, 0),
        cap=atlas.uv("stone", 0.2, 0.2, 0.8, 0.8),
    )
    lashing(b, atlas, (0, 0, top - 0.07), "z", 0.036, 2, 0.026)
    return b


def knife(atlas: Atlas) -> MeshBuilder:
    """Flint knife: a leaf-shaped blade flake set in a short wooden grip, bound with cord."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.06), (0, 0, 0.0), (0, 0, 0.06)], [0.011, 0.012, 0.013], seed=6)
    blade = [(0, 0, 0.05), (0, 0, 0.10), (0, 0, 0.16), (0, 0, 0.21), (0, 0, 0.24)]
    b.tube(
        blade,
        [(0.009, 0.003), (0.015, 0.004), (0.017, 0.0045), (0.012, 0.003), (0.002, 0.001)],
        6,
        atlas.uv("flint"),
        up=(0, 1, 0),
        cap=atlas.uv("flint", 0.2, 0.2, 0.8, 0.8),
    )
    lashing(b, atlas, (0, 0, 0.055), "z", 0.016, 2, 0.012, thickness=0.004)
    return b


def pick(atlas: Atlas) -> MeshBuilder:
    """Red-deer antler pick: the beam is the handle, the brow tine bent forward does the digging."""
    b = MeshBuilder()
    beam = [(0, 0, -0.08), (0.004, 0, 0.1), (0.002, 0, 0.28), (0, 0, 0.4), (0.02, 0, 0.5), (0.06, 0, 0.55)]
    b.tube(
        beam,
        [0.021, 0.022, 0.02, 0.019, 0.016, 0.01],
        7,
        atlas.uv("antler"),
        up=(0, 1, 0),
        cap=atlas.uv("antler", 0.2, 0.2, 0.8, 0.8),
        wobble=0.12,
        seed=7,
    )
    tine = [(0.0, 0, 0.36), (0.06, 0, 0.4), (0.12, 0, 0.38), (0.17, 0, 0.31)]
    b.tube(
        tine,
        [0.017, 0.014, 0.01, 0.003],
        6,
        atlas.uv("antler"),
        up=(0, 1, 0),
        cap=atlas.uv("antler", 0.2, 0.2, 0.8, 0.8),
        wobble=0.1,
        seed=8,
    )
    # The crown end, cut and ground flat, is the hammer.
    lashing(b, atlas, (0, 0, 0.02), "z", 0.024, 2, 0.04, thickness=0.005)
    return b


def bow(atlas: Atlas) -> MeshBuilder:
    """Holmegaard-type self-bow: a 1.4 m elm stave, flat belly, limbs broad and thin, narrowing to
    the nocks; the string runs on the +Y side, 15 cm from the grip."""
    b = MeshBuilder()
    half = 0.70
    n = 24
    zs = np.linspace(-half, half, n)
    drift = 0.16 / half**2
    path = [(0.0, drift * z * z, z) for z in zs]
    radii = []
    for z in zs:
        t = abs(z) / half
        width = (
            0.0125 + 0.0105 * (1 - t**2) ** 0.7
            if t < 0.12
            else 0.0145 * (1 - 0.65 * ((t - 0.12) / 0.88) ** 1.5) + 0.002
        )
        thick = 0.0105 * (1 - 0.55 * t**2) + 0.002
        radii.append((width, thick))
    b.tube(path, radii, 8, atlas.uv("elm"), up=(0, 1, 0), cap=atlas.uv("elm", 0.2, 0.2, 0.8, 0.8), seed=9)
    # Leather-wrapped grip.
    grip_z = np.linspace(-0.07, 0.07, 5)
    b.tube(
        [(0.0, drift * z * z, z) for z in grip_z],
        [(0.021, 0.0155)] * 5,
        8,
        atlas.uv("leather"),
        up=(0, 1, 0),
        cap=atlas.uv("leather", 0.2, 0.2, 0.8, 0.8),
    )
    # The string: tip to tip, slightly slack.
    tip_y = drift * half * half
    b.tube(
        [(0, tip_y, -half), (0, tip_y - 0.004, 0), (0, tip_y, half)],
        [0.0025] * 3,
        4,
        atlas.uv("cord"),
        cap=atlas.uv("cord", 0.2, 0.2, 0.8, 0.8),
    )
    return b


def quiver_back(atlas: Atlas) -> MeshBuilder:
    """A tube quiver of birch bark and hide on the back, tilted, with seven fletched arrows."""
    b = MeshBuilder()
    # Described in the 'back' prop point's frame (x across the back, y up it, z away from it), in metres.
    bottom, top = np.array([-0.07, -0.20, 0.07]), np.array([0.09, 0.16, 0.07])
    axis = (top - bottom) / np.linalg.norm(top - bottom)
    body = [bottom + (top - bottom) * t for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    b.tube(
        body,
        [0.032, 0.05, 0.056, 0.056, 0.058],
        10,
        atlas.uv("leather"),
        up=(0, 0, 1),
        cap=atlas.uv("leather", 0.2, 0.2, 0.8, 0.8),
        wobble=0.03,
        seed=10,
    )
    # A pale band of bark round the mouth, and a cord belt.
    b.tube(
        [bottom + (top - bottom) * 0.86, bottom + (top - bottom) * 0.97],
        [0.061, 0.061],
        10,
        atlas.uv("antler", 0, 0, 1, 0.5),
        up=(0, 0, 1),
    )
    side = np.cross(axis, [0, 0, 1])
    rng = np.random.RandomState(17)
    for k in range(7):
        a = 2 * math.pi * k / 7
        base = top + side * 0.03 * math.cos(a) + np.array([0, 0, 1]) * 0.03 * math.sin(a)
        spread = side * (0.02 * math.cos(a) + rng.uniform(-0.01, 0.01)) + np.array([0, 0, 1]) * (0.02 * math.sin(a))
        tip = base + axis * (0.16 + 0.03 * rng.uniform()) + spread
        shaft_start = base - axis * 0.06
        b.tube(
            [shaft_start, tip], [0.0045, 0.0045], 4, atlas.uv("wood"), cap=atlas.uv("wood", 0.2, 0.2, 0.8, 0.8), seed=k
        )
        # Two small feather vanes at the nock end that sticks out of the quiver, flint tip as a dark point.
        for sign in (-1, 1):
            n_dir = np.cross(axis, spread / (np.linalg.norm(spread) + 1e-9))
            a0, a1 = tip - axis * 0.065, tip - axis * 0.012
            off = n_dir * 0.015 * sign
            b.quad(a0, a1, a1 + off, a0 + off, uv=atlas.uv("feather", 0.2, 0, 0.8, 1))
            b.quad(a0, a0 + off, a1 + off, a1, uv=atlas.uv("feather", 0.2, 0, 0.8, 1))
    b.swap_yz()  # written above in the prop frame (x, up, depth)
    return b


MODEL = PropSet(
    name="lbk_tools",
    atlas_size=512,
    regions=REGIONS,
    paint=paint,
    props={"adze": adze, "hoe": hoe, "axe": axe, "knife": knife, "pick": pick, "bow": bow, "quiver_back": quiver_back},
    scale=UNITS_PER_METRE,
)

if __name__ == "__main__":
    main(MODEL)
