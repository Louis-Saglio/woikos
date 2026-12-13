"""Pieces shared by the three camp models: domed hide huts, lean-tos, a hearth, pots, bundles, a woodpile.

Everything is in the model frame of the other buildings (X right, Y along the front axis, Z up, ground at
z = 0, 1 unit = 1 m). Pieces that can be turned (huts, lean-tos, bundles) take a `Place`: the local frame
of the piece, whose origin sits on the ground, mapped into the model by a rotation about Z and a shift.

Archaeology (docs/ART.md): hunter-gatherer camps of the Mesolithic and the first farmers' temporary
camps are known from post-holes, hearths of fire-cracked stones and scatters of flint; the huts here are
reconstructions: bent rods or poles under hide and bark (compare the huts of Star Carr and Mount Sandel,
the lean-tos of Hohen Viecheln). Linear Pottery ware is incised with the bands that gave the culture its
name (see `materials.lbk_pot`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .geometry import MeshBuilder, smooth_noise
from .texture import Atlas, Painted, fbm, hex_rgb, mix, smoothstep


# Atlas shared by the three camps (`textures/skins/structural/woikos/camps.png`): one set of materials.
REGIONS = {
    "hide": (8, 8, 150, 150),
    "hide_player": (176, 8, 150, 150),
    "bark": (344, 8, 150, 150),
    "wattle": (8, 176, 256, 128),
    "post": (282, 176, 64, 128),
    "dark": (364, 176, 64, 64),
    "stones": (440, 176, 64, 64),
    "log_ends": (8, 322, 100, 100),
    "pot": (126, 322, 256, 128),
    "sack": (400, 322, 100, 100),
}


def paint(atlas: Atlas) -> None:
    from . import materials

    for name, painter, wrap in [
        ("hide", lambda h, w: materials.tanned_hide(h, w, seed=241), True),
        ("hide_player", lambda h, w: materials.hide(h, w, seed=251), True),
        ("bark", materials.bark_sheet, True),
        ("wattle", lambda h, w: materials.wattle(h, w, stakes=4), True),
        ("post", materials.bark_post, True),
        ("dark", materials.dark, False),
        ("stones", materials.hearth_stones, True),
        ("log_ends", materials.log_ends, False),
        ("pot", materials.lbk_pot, True),
        ("sack", materials.sack, True),
    ]:
        atlas.paint(name, painter(*atlas.size_of(name)), wrap_x=wrap)


@dataclass
class Place:
    """Local frame of a piece: rotation `angle` about Z (radians), then a shift (x, y)."""

    x: float = 0.0
    y: float = 0.0
    angle: float = 0.0

    def __call__(self, p) -> tuple[float, float, float]:
        c, s = math.cos(self.angle), math.sin(self.angle)
        return (self.x + c * p[0] - s * p[1], self.y + s * p[0] + c * p[1], p[2])


# Atlas regions the camp models share (see each model's REGIONS for the pixel rectangles).
HIDE, HIDE_PLAYER, BARK, WATTLE, POST, DARK, STONES, LOG_ENDS, POT, SACK, SOIL = (
    "hide",
    "hide_player",
    "bark",
    "wattle",
    "post",
    "dark",
    "stones",
    "log_ends",
    "pot",
    "sack",
    "soil",
)


def dome_hut(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    radius: float,
    height: float,
    door_width: float = 0.9,
    door_height: float = 1.1,
    seed: int = 0,
    tinted_bands: bool = True,
) -> None:
    """A domed hut of bent rods under hide and bark.

    The door (+X in the hut's frame) is a gap in the covering: through it one sees the dark inside. The
    covering is laid in courses, hide and bark in turn, with one course of hide tinted by the owner's
    colour; rods cross and stick out at the top where the covering stops.
    """
    cols, rows = 16, 7
    inner = 0.97
    door_half = math.asin(min(door_width / 2 / radius, 0.99))

    def dome(s: float, t: float, scale: float = 1.0):
        theta = 2 * math.pi * s
        elev = 0.5 * math.pi * min(t, 0.93)
        # Slightly lumpy: hides sag between the rods.
        lump = 1 + 0.05 * float(smooth_noise(theta * 1.7, t * 4.0, seed=seed + 5))
        r = radius * math.cos(elev) * lump * scale
        return place((r * math.cos(theta), r * math.sin(theta), height * math.sin(elev) * scale + 0.0))

    # Covering: course j alternates hide and bark; the skip of the door cells leaves the opening.
    hide_uv = [atlas.uv(HIDE, 0.0, 0.0, 1.0, 1.0), atlas.uv(HIDE_PLAYER, 0.0, 0.0, 1.0, 1.0)]
    bark_uv = atlas.uv(BARK, 0.0, 0.0, 0.5, 1.0)
    for i in range(cols):
        theta_mid = 2 * math.pi * (i + 0.5) / cols
        for j in range(rows):
            t_mid = (j + 0.5) / rows
            doorway = (
                abs(math.atan2(math.sin(theta_mid), math.cos(theta_mid))) < door_half + 0.1
                and t_mid * height * 0.97 < door_height
            )
            if doorway:
                continue
            if j % 3 == 1:
                uv = bark_uv
            elif j % 3 == 2 and tinted_bands:
                uv = hide_uv[1]
            else:
                uv = hide_uv[0]
            pts = [
                dome(i / cols, j / rows),
                dome((i + 1) / cols, j / rows),
                dome((i + 1) / cols, (j + 1) / rows),
                dome(i / cols, (j + 1) / rows),
            ]
            u0, v0, u1, v1 = uv
            b.polygon(pts, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], smooth=("dome", seed, j))
    # Inside: a dark skin of the same dome, seen through the door.
    b.grid(
        lambda s, t: dome(s, t, inner),
        cols,
        rows,
        atlas.uv(DARK, 0.1, 0.1, 0.9, 0.9),
        flip=True,
        smooth=("inner", seed),
    )
    # Door frame: two posts and a lintel.
    post_uv = atlas.uv(POST)
    for sign in (-1, 1):
        y = sign * (door_width / 2 + 0.05)
        b.post(
            place((radius * 0.93, y, 0.0)),
            door_height + 0.1,
            0.06,
            6,
            post_uv,
            cap=atlas.uv(LOG_ENDS),
            wobble=0.1,
            seed=seed + sign,
        )
    b.beam(
        place((radius * 0.93, -door_width / 2 - 0.1, door_height + 0.1)),
        place((radius * 0.93, door_width / 2 + 0.1, door_height + 0.1)),
        0.05,
        6,
        post_uv,
    )
    # Rods crossing at the top.
    for k in range(3):
        a = math.pi * k / 3 + seed
        d = np.array([math.cos(a), math.sin(a)])
        b.beam(
            place((-d[0] * 0.55, -d[1] * 0.55, height * 0.93)),
            place((d[0] * 0.55, d[1] * 0.55, height * 1.0 + 0.1)),
            0.035,
            5,
            post_uv,
            cap=atlas.uv(LOG_ENDS),
        )
    # A ring of stones weighs the hides down at the foot.
    stone_uv = atlas.uv(STONES, 0, 0, 1, 1)
    for i in range(cols):
        theta = 2 * math.pi * (i + 0.5) / cols
        if abs(math.atan2(math.sin(theta), math.cos(theta))) < door_half + 0.12:
            continue
        rr = radius + 0.08
        _blob(b, place((rr * math.cos(theta), rr * math.sin(theta), 0.0)), 0.13, 0.09, stone_uv, seed + i)


def _blob(
    b: MeshBuilder,
    centre,
    radius: float,
    height: float,
    uv,
    seed: int = 0,
    squash: float = 1.0,
    sides: int = 7,
    stacks: int = 3,
) -> None:
    """A small rounded lump (stone, bundle end, loaf of earth): a half ellipsoid on the ground."""
    cx, cy, cz = centre
    rng = np.random.RandomState(seed)
    wob = 1 + rng.uniform(-0.15, 0.15, sides + 1)

    def surf(s: float, t: float) -> tuple[float, float, float]:
        theta, elev = 2 * math.pi * s, 0.5 * math.pi * t
        r = radius * math.cos(elev) * wob[int(s * sides) % sides]
        return cx + r * math.cos(theta), cy + r * squash * math.sin(theta), cz + height * math.sin(elev)

    b.grid(surf, sides, stacks, uv, smooth=("blob", round(cx, 3), round(cy, 3), seed))


def hearth(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, radius: float = 0.55, seed: int = 0, logs: bool = True
) -> None:
    """A fire-place: a ring of cobbles round a bed of ash, with a few logs laid like the spokes of a wheel."""
    stone_uv = atlas.uv(STONES, 0, 0, 1, 1)
    n = 10
    for i in range(n):
        theta = 2 * math.pi * i / n + 0.2
        rr = radius * (1 + 0.1 * math.sin(i * 2.3))
        _blob(
            b,
            (x + rr * math.cos(theta), y + rr * math.sin(theta), 0.0),
            0.13 + 0.03 * math.sin(i * 1.7),
            0.12 + 0.04 * math.cos(i * 1.3),
            stone_uv,
            seed + i,
        )
    # Ash and embers: a flat dark disc just above the ground.
    dark = atlas.uv(DARK, 0.1, 0.1, 0.9, 0.9)
    ring = [
        (x + radius * 0.85 * math.cos(2 * math.pi * i / 12), y + radius * 0.85 * math.sin(2 * math.pi * i / 12), 0.045)
        for i in range(12)
    ]
    b.polygon(
        ring,
        [
            (
                dark[0] + (dark[2] - dark[0]) * (0.5 + 0.5 * math.cos(2 * math.pi * i / 12)),
                dark[1] + (dark[3] - dark[1]) * (0.5 + 0.5 * math.sin(2 * math.pi * i / 12)),
            )
            for i in range(12)
        ],
        outward_from=(x, y, -1),
    )
    if logs:
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.5 + seed
            d = np.array([math.cos(a), math.sin(a)])
            b.beam(
                (x + d[0] * 0.08, y + d[1] * 0.08, 0.13),
                (x + d[0] * 0.62, y + d[1] * 0.62, 0.18),
                0.045,
                6,
                atlas.uv(POST),
                end_radius=0.04,
                cap=atlas.uv(LOG_ENDS),
                seed=seed + k,
            )


def pot(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, radius: float = 0.2, height: float = 0.38, seed: int = 0
) -> None:
    """A round-bottomed jar of Linear Pottery ware with a short neck, standing on a ring of clay."""
    profile = [
        (0.0, 0.0),
        (0.5, 0.03),
        (0.85, 0.14),
        (1.0, 0.42),
        (0.9, 0.7),
        (0.62, 0.88),
        (0.6, 1.0),
        (0.7, 1.04),
    ]  # (radius factor, height factor)
    n = len(profile) - 1
    uv = atlas.uv(POT, 0, 0.05, 1, 0.95)

    def surf(s: float, t: float) -> tuple[float, float, float]:
        k = min(int(t * n), n - 1)
        f = t * n - k
        r = (profile[k][0] * (1 - f) + profile[k + 1][0] * f) * radius
        z = (profile[k][1] * (1 - f) + profile[k + 1][1] * f) * height
        theta = 2 * math.pi * s
        return x + r * math.cos(theta), y + r * math.sin(theta), z + 0.03

    b.grid(surf, 12, n * 2, uv, smooth=("pot", seed, round(x, 2), round(y, 2)))
    # The mouth: a dark disc.
    dark = atlas.uv(DARK, 0.1, 0.1, 0.9, 0.9)
    rim = [
        (
            x + 0.6 * radius * math.cos(2 * math.pi * i / 12),
            y + 0.6 * radius * math.sin(2 * math.pi * i / 12),
            height * 1.0 + 0.03,
        )
        for i in range(12)
    ]
    b.polygon(
        rim,
        [
            (
                dark[0] + (dark[2] - dark[0]) * (0.5 + 0.5 * math.cos(2 * math.pi * i / 12)),
                dark[1] + (dark[3] - dark[1]) * (0.5 + 0.5 * math.sin(2 * math.pi * i / 12)),
            )
            for i in range(12)
        ],
        outward_from=(x, y, -1),
    )


def bundle(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    length: float = 0.9,
    radius: float = 0.24,
    seed: int = 0,
    region: str = SACK,
) -> None:
    """A tied bundle of goods (grain sacks, hides, nets): a fat sausage lying on the ground, two cords round it."""
    uv = atlas.uv(region, 0, 0, 1, 1)

    def surf(s: float, t: float) -> tuple[float, float, float]:
        theta = 2 * math.pi * s
        x = (t - 0.5) * length
        end = max(0.0, 1 - (abs(2 * t - 1) ** 6))  # rounded ends
        lump = 1 + 0.08 * float(smooth_noise(theta * 2, t * 3, seed=seed))
        rr = radius * math.sqrt(end) * lump
        return place((x, rr * math.cos(theta) * 1.05, radius * 0.95 + rr * math.sin(theta) * 0.9))

    b.grid(surf, 10, 8, uv, smooth=("bundle", seed))
    cord = atlas.uv(SACK, 0.7, 0.0, 1.0, 0.3)
    for off in (-0.2, 0.2):
        ring = [
            place(
                (
                    off * length,
                    radius * 1.06 * math.cos(2 * math.pi * i / 10),
                    radius * 0.95 + radius * 0.96 * math.sin(2 * math.pi * i / 10),
                )
            )
            for i in range(10)
        ]
        b.tube(ring, [0.012] * 10, 5, cord, closed=True, seed=seed)


def woodpile(
    b: MeshBuilder, atlas: Atlas, place: Place, length: float = 1.2, rows: int = 4, radius: float = 0.075, seed: int = 0
) -> None:
    """Split logs stacked in a pyramid, ends towards +Y in the pile's frame."""
    post_uv = atlas.uv(POST)
    caps = atlas.uv(LOG_ENDS)
    rng = np.random.RandomState(seed)
    for row in range(rows):
        count = rows - row
        for k in range(count):
            x = (k - (count - 1) / 2) * radius * 2.05
            z = radius + row * radius * 1.8
            jitter = rng.uniform(-0.06, 0.06)
            ln = length * (1 + jitter)
            b.tube(
                [place((x, -ln / 2, z)), place((x, ln / 2, z))],
                [radius * (1 + rng.uniform(-0.12, 0.12))] * 2,
                7,
                post_uv,
                cap=caps,
                wobble=0.08,
                seed=seed + row * 10 + k,
            )


def drying_rack(
    b: MeshBuilder, atlas: Atlas, place: Place, width: float = 1.8, height: float = 1.5, seed: int = 0
) -> None:
    """Two forked posts and a cross-pole with a hide hung over it, and meat strips on a second pole."""
    post_uv, caps = atlas.uv(POST), atlas.uv(LOG_ENDS)
    for sign in (-1, 1):
        b.post(
            place((sign * width / 2, 0.0, 0.0)),
            height,
            0.05,
            6,
            post_uv,
            top_radius=0.04,
            cap=caps,
            wobble=0.1,
            seed=seed + sign,
        )
    b.beam(place((-width / 2 - 0.15, 0, height)), place((width / 2 + 0.15, 0, height)), 0.035, 6, post_uv, cap=caps)
    hide_uv = atlas.uv(HIDE, 0.05, 0.05, 0.95, 0.95)

    def skin(s: float, t: float) -> tuple[float, float, float]:
        sag = 0.05 * float(smooth_noise(s * 3, t * 2, seed=seed + 3))
        return place(
            (
                (s - 0.5) * width * 0.8,
                0.04 + sag + 0.06 * math.sin(math.pi * t) * (1 - t) * 0,
                height - t * 0.9 * (1 - 0.25 * abs(2 * s - 1)),
            )
        )

    b.grid(skin, 6, 3, hide_uv, smooth=("skin", seed))
    b.grid(skin, 6, 3, hide_uv, flip=True, smooth=("skin2", seed))


def lean_to(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    width: float,
    depth: float,
    front_height: float,
    back_height: float,
    cover: str = BARK,
    seed: int = 0,
    side_walls: bool = True,
) -> None:
    """A lean-to: forked posts at the front and the back, a ridge-pole across the front, rafters sloping
    down to the back and a covering (bark shingles or hide) over them, wattle at the sides.

    The open side is the local +X (the lean-to looks along +X); `width` runs along Y, `depth` along X."""
    post_uv, caps = atlas.uv(POST), atlas.uv(LOG_ENDS)
    front_x, back_x = depth / 2, -depth / 2
    ys = np.linspace(-width / 2, width / 2, 3)
    for k, y in enumerate(ys):
        b.post(
            place((front_x, y, 0.0)),
            front_height,
            0.07,
            7,
            post_uv,
            top_radius=0.06,
            cap=caps,
            wobble=0.12,
            seed=seed + k,
        )
        b.post(
            place((back_x, y, 0.0)),
            back_height,
            0.06,
            7,
            post_uv,
            top_radius=0.05,
            cap=caps,
            wobble=0.12,
            seed=seed + 10 + k,
        )
    # Ridge-pole and base-pole, rafters.
    b.beam(
        place((front_x, -width / 2 - 0.15, front_height + 0.02)),
        place((front_x, width / 2 + 0.15, front_height + 0.02)),
        0.05,
        7,
        post_uv,
        cap=caps,
    )
    b.beam(
        place((back_x, -width / 2 - 0.1, back_height + 0.02)),
        place((back_x, width / 2 + 0.1, back_height + 0.02)),
        0.045,
        7,
        post_uv,
        cap=caps,
    )
    for k in range(5):
        y = -width / 2 - 0.05 + width * 1.0 * k / 4
        b.beam(
            place((front_x + 0.12, y, front_height + 0.08)),
            place((back_x - 0.15, y, back_height - 0.03)),
            0.03,
            5,
            post_uv,
            cap=caps,
        )
    # Covering with an overhang at the front; two layers of cells for thickness.
    over = 0.35
    cover_uv = atlas.uv(cover, 0.0, 0.0, 1.0, 1.0)
    hang = 0.06

    def roof(s: float, t: float, lift: float = 0.0) -> tuple[float, float, float]:
        y = (s - 0.5) * (width + 0.5)
        x = front_x + over - t * (depth + over + 0.25)
        z = (
            front_height
            + 0.1
            + (back_height - front_height - 0.05) * t
            + lift
            + 0.04 * float(smooth_noise(s * 3, t * 3, seed=seed + 7))
        )
        return place((x, y, z))

    b.grid(lambda s, t: roof(s, t, hang), 5, 4, cover_uv, smooth=("roof", seed))
    b.grid(lambda s, t: roof(s, t, 0.0), 5, 4, atlas.uv(DARK, 0.1, 0.1, 0.9, 0.9), flip=True, smooth=("under", seed))
    if side_walls:
        wattle_uv = atlas.uv(WATTLE, 0.0, 0.1, 0.5, 0.95)
        for sign in (-1, 1):
            y = sign * (width / 2 + 0.05)

            def wall(s: float, t: float, y=y) -> tuple[float, float, float]:
                x = front_x - 0.1 - s * (depth - 0.1)
                top = front_height * (1 - s) + back_height * s
                return place((x, y, t * (top - 0.05)))

            b.grid(wall, 4, 2, wattle_uv, flip=(sign < 0))
            b.grid(wall, 4, 2, wattle_uv, flip=(sign > 0))

    # A back wall of the same wattle.
    def back(s: float, t: float) -> tuple[float, float, float]:
        return place((back_x + 0.02, (s - 0.5) * width, t * (back_height - 0.05)))

    wuv = atlas.uv(WATTLE, 0.0, 0.1, 0.5, 0.95)
    b.grid(back, 4, 2, wuv)
    b.grid(back, 4, 2, wuv, flip=True)


def paint_camp_ground(
    h: int, w: int, size: float, spots: list[tuple[float, float, float]], seed: int = 301
) -> tuple[Painted, np.ndarray]:
    """Trampled earth round the camp, with ash and charcoal beside the fire-places.

    `size` is the decal's side in metres, `spots` the (x, y, radius) of the hearths in the model frame
    (the decal's +Y is up in the image). Returns the painted decal and its opacity."""
    from . import materials

    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    x = (xx / w - 0.5) * size
    y = (0.5 - yy / h) * size
    r = np.hypot(x, y)
    ragged = fbm((h, w), beta=3.0, seed=seed)
    edge = smoothstep(size * 0.48, size * 0.36, r + (ragged - 0.5) * size * 0.1)
    earth = materials.packed_earth(h, w, seed=seed + 1)
    rgb = earth.rgb * (0.72 + 0.2 * fbm((h, w), beta=2.0, seed=seed + 2))[..., None]
    ash = np.zeros((h, w))
    for hx, hy, hr in spots:
        d = np.hypot(x - hx, y - hy) + (fbm((h, w), beta=2.0, seed=seed + 3) - 0.5) * 0.35
        ash = np.maximum(ash, smoothstep(hr * 2.6, hr * 0.6, d))
    rgb = mix(rgb, hex_rgb("#3B332B"), ash[..., None] * 0.85)
    chips = smoothstep(0.9, 0.95, fbm((h, w), beta=0.5, seed=seed + 4))  # scatter of flint chips and shells
    rgb = mix(rgb, hex_rgb("#D9D2C2"), chips[..., None] * 0.6)
    return Painted(np.clip(rgb, 0, 1), earth.height * 0.7 + chips * 1.5 - ash * 1.0), edge
