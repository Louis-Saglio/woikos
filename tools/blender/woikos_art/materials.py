"""Painters for the materials of Neolithic buildings.

Every painter takes the pixel size of a region `(h, w)` and a `seed`, and
returns a `texture.Painted` (colour, relief, optional player-colour mask).
Regions that a model repeats along a surface (roof, walls) are painted
tileable horizontally by construction (see `texture.fbm`).

The look aims at 0 A.D.'s painterly buildings: strong colour variation, soft
hand-painted shapes, darkened crevices and baked ambient occlusion rather than
photographic detail. Palettes are tuned to read well under the game's sun and
at the default camera height.
"""

from __future__ import annotations

import math

import numpy as np

from .texture import Painted, fbm, hex_rgb, mix, smoothstep


# Palette (sampled by eye from LBK reconstructions and 0 A.D.'s thatch).
STRAW_LIGHT = hex_rgb("#D7BE7A")
STRAW_MID = hex_rgb("#B39657")
STRAW_DARK = hex_rgb("#7A6234")
STRAW_GREY = hex_rgb("#8D8662")
CLAY_LIGHT = hex_rgb("#CDAE82")
CLAY_MID = hex_rgb("#B18F63")
CLAY_DARK = hex_rgb("#8A6B48")
OAK_LIGHT = hex_rgb("#9A7B52")
OAK_MID = hex_rgb("#6F5538")
OAK_DARK = hex_rgb("#403020")
PALE_PAINT = hex_rgb("#E6D9C0")


def _vertical_gradient(h: int) -> np.ndarray:
    """(h, 1): 1 at the top row of the region, 0 at the bottom row."""
    return np.linspace(1, 0, h)[:, None]


def phase_global(h: int, w: int) -> np.ndarray:
    """(h, w) ramp: 0 at the top of the region (the ridge), 1 at its foot (the eaves)."""
    return np.repeat(np.linspace(0, 1, h)[:, None], w, axis=1)


def thatch(h: int, w: int, seed: int = 1, bundle_rows: int = 6) -> Painted:
    """Reed/straw thatch. Straw runs down the image (v axis); horizontal bundle
    courses overlap like shingles, each darker at its lower lip."""
    strands = fbm((h, w), beta=1.6, seed=seed, stretch=(10.0, 1.0))  # long thin streaks down the slope
    fine = fbm((h, w), beta=1.4, seed=seed + 1, stretch=(4.0, 1.0))
    blotch = fbm((h, w), beta=3.0, seed=seed + 2)
    course_h = h / bundle_rows
    y = np.arange(h)[:, None]
    phase = (y % course_h) / course_h  # 0 at the top of a course, 1 at its lip
    course_id = (y // course_h).astype(int)
    # Per-course colour offset, with a ragged lip (noise shifts the course edge).
    rng = np.random.RandomState(seed + 7)
    course_shift = rng.uniform(-0.12, 0.12, bundle_rows + 1)[course_id]
    lip = smoothstep(0.84, 1.0, phase + (fine - 0.5) * 0.5)
    rgb = mix(STRAW_DARK, STRAW_LIGHT, np.clip((strands - 0.5) * 2.2 + 0.5 + course_shift + (fine - 0.5) * 0.7, 0, 1))
    rgb = mix(rgb, STRAW_GREY, smoothstep(0.5, 0.78, blotch) * 0.5)  # weathered, greyish patches
    moss = smoothstep(0.72, 0.85, fbm((h, w), beta=3.0, seed=seed + 3)) * smoothstep(0.3, 1.0, phase_global(h, w))
    rgb = mix(rgb, hex_rgb("#6F7440"), moss * 0.45)  # green moss patches, mostly low on the slope
    rgb = mix(rgb, STRAW_MID, 0.15)
    rgb *= (1.0 - 0.42 * lip)[..., None]  # shadow under each course's lip
    rgb *= (0.78 + 0.3 * phase)[..., None]  # courses lighten towards their lip
    rgb *= (0.9 + 0.2 * fine)[..., None]
    height = -lip * 5.0 + strands * 1.5 + phase * 2.0
    return Painted(np.clip(rgb, 0, 1), height)


def thatch_ridge(h: int, w: int, seed: int = 11) -> Painted:
    """Ridge capping: thicker, darker bundles bound by cords, straw running across the ridge."""
    base = thatch(h, w, seed=seed, bundle_rows=2)
    cords = smoothstep(0.9, 1.0, np.abs(np.sin(np.arange(w) / w * np.pi * 8))[None, :]) * np.ones((h, 1))
    rgb = base.rgb * (1 - 0.3 * cords[..., None]) * 0.92
    return Painted(np.clip(rgb, 0, 1), base.height - cords * 3.0)


def reed_butts(h: int, w: int, seed: int = 21) -> Painted:
    """The cut ends of the straw bundles seen from the front, at the eaves:
    a field of pale dots ringed with dark."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    cell = 9.0
    gy, gx = (yy / cell), (xx / cell)
    fy, fx = gy - np.floor(gy), gx - np.floor(gx)
    jitter = fbm((h, w), beta=0.5, seed=seed)
    d = np.sqrt((fx - 0.5) ** 2 + (fy - 0.5) ** 2)
    dot = smoothstep(0.5, 0.15, d + (jitter - 0.5) * 0.25)
    rgb = mix(STRAW_DARK * 0.55, STRAW_LIGHT, dot)
    rgb *= (0.8 + 0.35 * fbm((h, w), beta=2.5, seed=seed + 1))[..., None]
    return Painted(np.clip(rgb, 0, 1), dot * 3.0)


def thatch_underside(h: int, w: int, seed: int = 31) -> Painted:
    """Smoke-blackened straw seen from below."""
    base = thatch(h, w, seed=seed, bundle_rows=3)
    rgb = base.rgb * np.array([0.38, 0.33, 0.28])
    return Painted(rgb, base.height * 0.5)


def daub(h: int, w: int, seed: int = 41, band: bool = True) -> Painted:
    """Wattle-and-daub: clay plaster over woven rods, patchy and hand-smoothed.

    The region maps one wall panel: v = 0 at the ground, v = 1 under the eaves.
    Dirt splashes the foot of the wall, the roof shades its top, and (when
    `band` is set) a painted red-ochre zigzag runs under the eaves, tinted by
    the player's colour in game.
    """
    big = fbm((h, w), beta=3.2, seed=seed)
    mid = fbm((h, w), beta=2.0, seed=seed + 1)
    grain = fbm((h, w), beta=0.8, seed=seed + 2)
    rgb = mix(CLAY_MID, CLAY_LIGHT, smoothstep(0.35, 0.7, big))
    rgb = mix(rgb, CLAY_DARK, smoothstep(0.55, 0.8, mid) * 0.5)
    rgb *= (0.9 + 0.2 * grain)[..., None]

    # Hairline shrinkage cracks: thin dark lines where a noisy field crosses a level.
    crack_field = fbm((h, w), beta=3.6, seed=seed + 3)
    cracks = smoothstep(0.02, 0.0, np.abs(crack_field - 0.5))
    rgb *= (1 - 0.45 * cracks)[..., None]

    # Patches where the plaster has fallen and the wattle shows through.
    patch = smoothstep(0.78, 0.82, fbm((h, w), beta=2.8, seed=seed + 4)) * smoothstep(
        0.0, 0.35, np.linspace(0, 1, h)[::-1, None]
    )
    yy = np.arange(h)[:, None] * np.ones((1, w))
    rods = (np.sin(yy / 5.0 * np.pi) > 0.3).astype(float)
    wattle = mix(OAK_MID, OAK_LIGHT, 0.35 + 0.4 * rods * fbm((h, w), beta=1.0, seed=seed + 5))
    rgb = mix(rgb, wattle, patch)

    top = _vertical_gradient(h)  # 1 at the top
    rgb *= (1 - 0.40 * smoothstep(0.78, 1.0, top))[..., None]  # eaves shadow
    rgb *= (1 - 0.35 * smoothstep(0.18, 0.0, top))[..., None]  # ground occlusion
    rgb = mix(rgb, OAK_DARK + 0.05, smoothstep(0.10, 0.0, top) * smoothstep(0.55, 0.8, mid) * 0.4)  # mud splash

    player = np.zeros((h, w))
    if band:
        # Zigzag frieze, 10 % of the panel height, just under the eaves shadow.
        period = w / 4.0
        x = np.arange(w)[None, :]
        zig = np.abs((x % period) / period * 2 - 1)  # triangle wave 0..1
        yc = h * (1 - 0.17)  # row of the band's centre
        dist = np.abs(yy - (yc + (zig - 0.5) * h * 0.06))
        stroke = smoothstep(h * 0.03, h * 0.018, dist)
        player = stroke * 0.9
        rgb = mix(rgb, PALE_PAINT, stroke)  # pale base: the owner's colour multiplies it in game
    height = big * 4.0 + grain * 1.2 - cracks * 2.0 - patch * 3.0 + patch * rods * 1.5
    return Painted(np.clip(rgb, 0, 1), height, player)


def planks(h: int, w: int, seed: int = 51, boards: int = 8) -> Painted:
    """Vertical split-oak boards with dark joints, knots and grain."""
    bw = w / boards
    x = np.arange(w)[None, :] * np.ones((h, 1))
    local = (x % bw) / bw  # 0..1 across a board
    board_id = (x // bw).astype(int)
    rng = np.random.RandomState(seed)
    tone = rng.uniform(-0.15, 0.15, boards + 1)[board_id]
    grain = fbm((h, w), beta=1.4, seed=seed + 1, stretch=(14.0, 1.0))
    rings = 0.5 + 0.5 * np.sin((local * 6 + grain * 5) * np.pi)
    knots = smoothstep(0.84, 0.9, fbm((h, w), beta=3.0, seed=seed + 2, stretch=(1.0, 1.0)))
    rgb = mix(OAK_MID, OAK_LIGHT, np.clip(0.35 + tone + grain * 0.5 + rings * 0.15, 0, 1))
    rgb = mix(rgb, OAK_DARK, knots * 0.7)
    gap = smoothstep(0.06, 0.0, local) + smoothstep(0.94, 1.0, local)
    rgb *= (1 - 0.7 * np.clip(gap, 0, 1))[..., None]
    top = _vertical_gradient(h)
    rgb *= (1 - 0.35 * smoothstep(0.18, 0.0, top))[..., None]
    height = grain * 1.5 + rings * 0.6 - gap * 5.0 - knots * 1.5
    return Painted(np.clip(rgb, 0, 1), height)


def bark_post(h: int, w: int, seed: int = 61) -> Painted:
    """Rough-hewn oak posts: vertical fibres, deep grooves."""
    fibres = fbm((h, w), beta=1.4, seed=seed, stretch=(14.0, 1.0))
    grooves = smoothstep(0.35, 0.2, fbm((h, w), beta=1.6, seed=seed + 1, stretch=(10.0, 1.0)))
    rgb = mix(OAK_MID, OAK_LIGHT, np.clip(fibres * 1.1 - 0.1, 0, 1))
    rgb = mix(rgb, OAK_DARK, grooves * 0.75)
    top = _vertical_gradient(h)
    rgb *= (1 - 0.4 * smoothstep(0.2, 0.0, top))[..., None]
    return Painted(np.clip(rgb, 0, 1), fibres * 2.0 - grooves * 4.0)


def hide(h: int, w: int, seed: int = 71) -> Painted:
    """A pale hide curtain, fully tinted by the owner's colour in game."""
    fur = fbm((h, w), beta=1.4, seed=seed, stretch=(3.0, 1.0))
    patch = fbm((h, w), beta=3.0, seed=seed + 1)
    rgb = mix(hex_rgb("#BDB29A"), hex_rgb("#E7DFC9"), np.clip(fur * 0.8 + patch * 0.4, 0, 1))
    # Stitched seams and a darker edge.
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    edge = smoothstep(0.08, 0.0, np.minimum(np.minimum(xx, w - 1 - xx) / w, np.minimum(yy, h - 1 - yy) / h))
    rgb *= (1 - 0.3 * edge)[..., None]
    return Painted(np.clip(rgb, 0, 1), fur * 1.5 + edge * -2.0, player=np.full((h, w), 0.95))


def dark(h: int, w: int, seed: int = 81) -> Painted:
    """Soot-black interior, door recess and the like."""
    n = fbm((h, w), beta=2.0, seed=seed)
    return Painted(np.clip(hex_rgb("#2B2118")[None, None, :] * (0.7 + 0.6 * n[..., None]), 0, 1), n)


def packed_earth(h: int, w: int, seed: int = 91) -> Painted:
    """Trampled loess: pale brown with small pebbles."""
    big = fbm((h, w), beta=3.0, seed=seed)
    grain = fbm((h, w), beta=0.9, seed=seed + 1)
    rgb = mix(hex_rgb("#8A6E4A"), hex_rgb("#B49A70"), big)
    rgb *= (0.88 + 0.24 * grain)[..., None]
    pebbles = smoothstep(0.93, 0.97, fbm((h, w), beta=0.4, seed=seed + 2))
    rgb = mix(rgb, hex_rgb("#CFC3A8"), pebbles * 0.8)
    return Painted(np.clip(rgb, 0, 1), big * 3 + grain * 1.5 + pebbles * 2)


HAZEL_LIGHT = hex_rgb("#A98458")
HAZEL_MID = hex_rgb("#7E5F3C")
HAZEL_DARK = hex_rgb("#4A3724")


def wattle(h: int, w: int, seed: int = 101, stakes: int = 4, rods: int = 7) -> Painted:
    """Woven hazel or willow withies between upright stakes (a wattle fence panel).

    The region is one panel `stakes` stake-spacings wide, repeatable along x;
    `rods` horizontal withies are woven over and under the stakes, alternating
    row by row. v = 0 at the foot, v = 1 at the top, which is darker."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    spacing = w / stakes
    row = yy / h * rods
    row_id = np.floor(row)
    frac = row - row_id  # 0..1 across the rod
    # A rod is a rounded ridge: brightest in its middle, dark at the joint with the next rod.
    rod_profile = np.sin(np.pi * np.clip(frac, 0, 1)) ** 0.6
    grain = fbm((h, w), beta=1.4, seed=seed, stretch=(1.0, 6.0))  # fibres running along the rods
    tone = fbm((h, w), beta=2.5, seed=seed + 1)
    phase = (xx / spacing + 0.5 * (row_id % 2)) % 1.0  # position relative to the nearest stake, offset every other row
    over = smoothstep(0.35, 0.5, phase) * smoothstep(0.95, 0.8, phase)  # 1 where the rod passes over a stake (in front)
    rgb = mix(HAZEL_MID, HAZEL_LIGHT, np.clip(0.3 + 0.5 * grain + 0.25 * tone, 0, 1))
    rgb = rgb * (0.55 + 0.6 * rod_profile)[..., None] * (0.85 + 0.2 * over)[..., None]
    # The stakes: darker uprights, visible where rods pass behind them.
    stake_x = np.abs(((xx / spacing) % 1.0) - 0.0)
    stake = smoothstep(0.09, 0.05, np.minimum(stake_x, 1 - stake_x)) * (1 - over)
    rgb = mix(rgb, HAZEL_DARK * 1.2, stake * 0.8)
    top = _vertical_gradient(h)
    rgb *= (1 - 0.3 * smoothstep(0.85, 1.0, top))[..., None]
    rgb *= (1 - 0.35 * smoothstep(0.15, 0.0, top))[..., None]
    height = rod_profile * 3.0 + over * 1.0 - stake * 1.5 + grain * 0.5
    return Painted(np.clip(rgb, 0, 1), height)


def split_oak(h: int, w: int, seed: int = 111, stakes: int = 4) -> Painted:
    """Split oak stakes side by side: pale heartwood faces, dark weathered edges and deep cracks.

    One tile shows `stakes` stakes across; v = 0 at the foot (damp, dark), 1 at the tip (bleached)."""
    _, xx = np.mgrid[0:h, 0:w].astype(float)
    width = w / stakes
    local = (xx % width) / width
    sid = (xx // width).astype(int)
    rng = np.random.RandomState(seed)
    tone = rng.uniform(-0.12, 0.12, stakes + 1)[sid]
    grain = fbm((h, w), beta=1.4, seed=seed + 1, stretch=(12.0, 1.0))
    cracks = smoothstep(0.03, 0.0, np.abs(fbm((h, w), beta=2.2, seed=seed + 2, stretch=(10.0, 1.0)) - 0.5))
    top = _vertical_gradient(h)
    rgb = mix(OAK_MID, OAK_LIGHT, np.clip(0.45 + tone + grain * 0.5, 0, 1))
    rgb = mix(rgb, hex_rgb("#B49D78"), smoothstep(0.7, 1.0, top) * 0.5)  # bleached tips
    rgb *= (1 - 0.55 * np.clip(smoothstep(0.1, 0.0, local) + smoothstep(0.9, 1.0, local), 0, 1))[
        ..., None
    ]  # joints between stakes
    rgb *= (1 - 0.6 * cracks)[..., None]
    rgb *= (1 - 0.4 * smoothstep(0.2, 0.0, top))[..., None]
    return Painted(
        np.clip(rgb, 0, 1), grain * 1.5 - cracks * 3 - (smoothstep(0.1, 0.0, local) + smoothstep(0.9, 1.0, local)) * 4
    )


# ------------------------------------------------------------- tools, weapons


def grain_wood(h: int, w: int, seed: int = 121, light: str = "#B08A5B", dark: str = "#6B4A2C") -> Painted:
    """Smooth worked wood (hafts, bows): fine grain running along v, a few darker streaks."""
    grain = fbm((h, w), beta=1.2, seed=seed, stretch=(16.0, 1.0))
    streak = smoothstep(0.55, 0.8, fbm((h, w), beta=2.2, seed=seed + 1, stretch=(8.0, 1.0)))
    rgb = mix(hex_rgb(dark), hex_rgb(light), np.clip(grain * 1.2 - 0.1, 0, 1))
    rgb = mix(rgb, hex_rgb(dark) * 0.8, streak * 0.5)
    return Painted(np.clip(rgb, 0, 1), grain * 0.6)


def polished_stone(h: int, w: int, seed: int = 131) -> Painted:
    """Polished amphibolite: dark green-grey with pale mineral flecks and a faint sheen."""
    base = fbm((h, w), beta=2.6, seed=seed)
    flecks = smoothstep(0.7, 0.85, fbm((h, w), beta=0.8, seed=seed + 1))
    rgb = mix(hex_rgb("#3F4A43"), hex_rgb("#6C7A6F"), np.clip(base * 1.1, 0, 1))
    rgb = mix(rgb, hex_rgb("#A8B2A4"), flecks * 0.5)
    return Painted(np.clip(rgb, 0, 1), base * 0.3)


def flint(h: int, w: int, seed: int = 141) -> Painted:
    """Banded flint: brown-grey, glossy dark bands, a chipped lighter cortex patch."""
    bands = fbm((h, w), beta=2.4, seed=seed, stretch=(1.0, 5.0))
    chips = fbm((h, w), beta=0.9, seed=seed + 1)
    rgb = mix(hex_rgb("#4A3F36"), hex_rgb("#8E7B62"), np.clip(bands * 1.2 - 0.1, 0, 1))
    rgb = mix(rgb, hex_rgb("#C9B99A"), smoothstep(0.75, 0.9, chips) * 0.6)
    return Painted(np.clip(rgb, 0, 1), chips * 1.2)


def cord(h: int, w: int, seed: int = 151) -> Painted:
    """Twisted bast cord: diagonal strands."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    strand = 0.5 + 0.5 * np.sin((xx / w + yy / h * 4.0) * 2 * math.pi * 4)
    noise = fbm((h, w), beta=1.0, seed=seed)
    rgb = mix(hex_rgb("#8F7752"), hex_rgb("#CDB98A"), np.clip(strand * 0.7 + noise * 0.3, 0, 1))
    return Painted(np.clip(rgb, 0, 1), strand * 1.2)


def leather(h: int, w: int, seed: int = 161) -> Painted:
    """Tanned hide: warm brown, mottled."""
    mott = fbm((h, w), beta=2.2, seed=seed)
    fine = fbm((h, w), beta=0.9, seed=seed + 1)
    rgb = mix(hex_rgb("#7A5636"), hex_rgb("#B38A5C"), np.clip(mott * 1.1, 0, 1))
    rgb *= (0.9 + 0.2 * fine)[..., None]
    return Painted(np.clip(rgb, 0, 1), fine * 0.8)


def antler(h: int, w: int, seed: int = 171) -> Painted:
    """Red-deer antler: pale cream ridges (along v) over a brown, pearled base."""
    ridges = fbm((h, w), beta=1.3, seed=seed, stretch=(10.0, 1.0))
    rgb = mix(hex_rgb("#6E5A44"), hex_rgb("#D6C6A4"), np.clip(ridges * 1.3 - 0.15, 0, 1))
    return Painted(np.clip(rgb, 0, 1), ridges * 1.6)


def feather(h: int, w: int) -> Painted:
    """Grey-brown fletching with a lighter quill down the middle (u = 0.5)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    barbs = 0.5 + 0.5 * np.sin((yy / h * 18 + np.abs(xx / w - 0.5) * 6) * math.pi)
    quill = smoothstep(0.04, 0.0, np.abs(xx / w - 0.5))
    rgb = mix(hex_rgb("#5B4E40"), hex_rgb("#A89880"), barbs * 0.8)
    rgb = mix(rgb, hex_rgb("#D8CDB5"), quill)
    return Painted(np.clip(rgb, 0, 1), barbs * 0.5)


# ------------------------------------------------------------------ camps


def bark_sheet(h: int, w: int, seed: int = 191) -> Painted:
    """Overlapping sheets of oak/birch bark laid as shingles: horizontal courses, grey-brown, curled edges.
    v = 0 at the lower edge of the region."""
    yy, _ = np.mgrid[0:h, 0:w].astype(float)
    courses = 6
    row = yy / h * courses
    frac = row - np.floor(row)
    shingle = smoothstep(0.0, 0.25, frac) * smoothstep(1.0, 0.7, frac) + 0.25  # darker where the course above overlaps
    grain = fbm((h, w), beta=1.3, seed=seed, stretch=(1.0, 9.0))
    patch = fbm((h, w), beta=2.6, seed=seed + 1)
    rgb = mix(hex_rgb("#5C4A38"), hex_rgb("#9A8465"), np.clip(grain * 0.8 + patch * 0.5, 0, 1))
    rgb *= (0.55 + 0.6 * np.clip(shingle, 0, 1))[..., None]
    return Painted(np.clip(rgb, 0, 1), shingle * 2.5 + grain)


def hearth_stones(h: int, w: int, seed: int = 201) -> Painted:
    """Fire-cracked river cobbles, sooty on top: rounded pale-grey stones with dark mortar of ash."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    cells = 5
    cy, cx = np.floor(yy / h * cells), np.floor(xx / w * cells)
    rng = np.random.RandomState(seed)
    jitter = rng.uniform(0.3, 0.7, (cells + 1, cells + 1, 2))
    fy, fx = (yy / h * cells) % 1.0, (xx / w * cells) % 1.0
    dy = fy - jitter[cy.astype(int), cx.astype(int), 0]
    dx = fx - jitter[cy.astype(int), cx.astype(int), 1]
    dome = np.clip(1 - (dx**2 + dy**2) * 5.0, 0, 1)
    tone = fbm((h, w), beta=2.0, seed=seed + 1)
    rgb = mix(hex_rgb("#6D6A62"), hex_rgb("#A6A094"), np.clip(tone * 1.1, 0, 1))
    rgb = mix(hex_rgb("#2A241F"), rgb, smoothstep(0.0, 0.35, dome)[..., None])
    soot = smoothstep(0.5, 0.0, _vertical_gradient(h)) * 0.4
    rgb *= (1 - soot)[..., None]
    return Painted(np.clip(rgb, 0, 1), dome * 4.0)


def log_ends(h: int, w: int, seed: int = 211) -> Painted:
    """Cut ends of logs: pale wood with dark growth rings round a centre."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    r = np.hypot(xx - w / 2, yy - h / 2) / (min(h, w) / 2)
    rings = 0.5 + 0.5 * np.sin(r * 28 + 2 * fbm((h, w), beta=2.5, seed=seed))
    rgb = mix(hex_rgb("#B79868"), hex_rgb("#8A6A40"), rings * 0.6)
    rgb = mix(rgb, hex_rgb("#4B3622"), smoothstep(0.8, 1.0, r)[..., None])
    return Painted(np.clip(rgb, 0, 1), rings * 0.6)


def lbk_pot(h: int, w: int, seed: int = 221) -> Painted:
    """Linear Pottery ware: a fine, dark-grey to buff clay with incised *linear bands* (the culture's name):
    wavy double lines running round the belly, a row of dots between them.  u wraps round the pot."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    clay = fbm((h, w), beta=2.2, seed=seed)
    rgb = mix(hex_rgb("#6B5A49"), hex_rgb("#A58B6A"), np.clip(clay * 1.2, 0, 1))
    height = np.zeros((h, w))
    for k, y0 in enumerate((0.32, 0.4, 0.62, 0.7)):
        wave = y0 * h + np.sin(xx / w * 2 * math.pi * 6 + k) * h * 0.025
        line = smoothstep(2.4, 0.4, np.abs(yy - wave))
        rgb = mix(rgb, hex_rgb("#2B2118"), line[..., None] * 0.9)
        height -= line * 2.0
    dots = np.zeros((h, w))
    for u in np.arange(0, w, w / 24):
        dots += smoothstep(3.0, 1.0, np.hypot(xx - u, yy - 0.51 * h))
    rgb = mix(rgb, hex_rgb("#2B2118"), np.clip(dots, 0, 1)[..., None] * 0.9)
    height -= dots * 1.5
    return Painted(np.clip(rgb, 0, 1), height + clay)


def sack(h: int, w: int, seed: int = 231) -> Painted:
    """Coarse bast / nettle-fibre cloth: a visible weave in warm grey-beige."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    weave = 0.5 + 0.25 * np.sin(xx * 0.9) + 0.25 * np.sin(yy * 0.9 + 1.0)
    tone = fbm((h, w), beta=2.4, seed=seed)
    rgb = mix(hex_rgb("#8E7C5E"), hex_rgb("#C9B994"), np.clip(0.3 * weave + 0.6 * tone, 0, 1))
    return Painted(np.clip(rgb, 0, 1), weave * 1.2)


def tanned_hide(h: int, w: int, seed: int = 241) -> Painted:
    """Hide stretched and scraped, left with its hair in patches: warm brown with paler and darker blotches
    (the untinted twin of `hide`)."""
    fur = fbm((h, w), beta=1.4, seed=seed, stretch=(2.0, 1.0))
    blotch = fbm((h, w), beta=3.0, seed=seed + 1)
    rgb = mix(hex_rgb("#6A4D32"), hex_rgb("#B38E62"), np.clip(blotch * 1.2 - 0.1, 0, 1))
    rgb = mix(rgb, hex_rgb("#E3D3B1"), smoothstep(0.7, 0.85, fur) * 0.35)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    edge = smoothstep(0.1, 0.0, np.minimum(np.minimum(xx, w - 1 - xx) / w, np.minimum(yy, h - 1 - yy) / h))
    rgb *= (1 - 0.35 * edge)[..., None]
    return Painted(np.clip(rgb, 0, 1), fur * 1.2 - edge * 2.0)
