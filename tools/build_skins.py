#!/usr/bin/env python3
"""Repaint 0 A.D.'s skeletal clothing textures as Linear Pottery / forager clothes.

    tools/build_skins.py            # writes mod/art/textures/skins/skeletal/woikos/*.png

The citizens' bodies are vanilla skeletal meshes (the animations only fit those),
so a person's clothing is nothing but a 256x256 texture laid out on the vanilla
UV map. Each skin here is *derived* from a vanilla texture of the same mesh:
the layout is kept, the cloth is recoloured, plaid and dyes are removed.

Sources are read from the installed game (public.zip, where the engine's cache
holds them as DXT5 `.dds`); nothing from 0 A.D. is committed unchanged. 0 A.D.'s
art is CC-BY-SA 3.0 (the derivatives are too, see docs/ART.md).

Texture conventions (shaders/glsl/model_common.fs): alpha 0 = tinted with the
owner's colour. Vanilla paints a whole tunic that way. Here the clothes are
undyed linen and tanned hide, and only a woven hem band is player-coloured.

Skins, by vanilla source (mesh in brackets):

    lbk_tunic_NN    germ/tunic_legwraps_01_0N  [m_tunic_short]   linen tunic, hide straps and belt, leg wraps
    lbk_dress_NN    germ/dress_female_01_01   [f_dress]         linen dress, hide belt and pouch
    forager_m_NN    germ/furs_01_0N            [m_tunic_short]   fur tunic and breechcloth, bare chest
    forager_f_NN    hele/tunic_fur_01_0N       [f_naked]         fur wrap, bare midriff
"""

import io
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image


REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "mod/art/textures/skins/skeletal/woikos"
GAME_ZIP = Path("/usr/share/0ad/data/mods/public/public.zip")
SKIN_DIR = "art/textures/skins/skeletal/"

# Where the player-coloured hem bands go, found from the vanilla meshes' UV maps (the V axis runs
# up the image's rows): the short tunic's skirt ends at row 224 of the body block; the dress's lower
# skirt lives in the top-left block (rows 0-63, left half), where vanilla itself paints a trim.
TUNIC_HEM = (slice(210, 224), slice(0, 256))
DRESS_HEM = (slice(36, 50), slice(0, 124))


def load_vanilla(name: str) -> np.ndarray:
    """A vanilla skeletal texture (e.g. 'germ/furs_01_01') as float RGBA in [0, 1], from the game's cache."""
    with zipfile.ZipFile(GAME_ZIP) as z:
        data = z.read(f"{SKIN_DIR}{name}.png.cached.dds")
    return np.asarray(Image.open(io.BytesIO(data)).convert("RGBA"), dtype=np.float64) / 255.0


def hsv(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mx, mn = rgb.max(axis=-1), rgb.min(axis=-1)
    delta = mx - mn
    sat = np.where(mx > 0, delta / np.maximum(mx, 1e-9), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.zeros_like(mx)
    d = np.maximum(delta, 1e-9)
    hue = np.where(mx == r, ((g - b) / d) % 6, hue)
    hue = np.where(mx == g, (b - r) / d + 2, hue)
    hue = np.where(mx == b, (r - g) / d + 4, hue)
    return hue * 60.0, sat, mx


def luminance(rgb: np.ndarray) -> np.ndarray:
    return rgb @ np.array([0.299, 0.587, 0.114])


def tinted(rgb: np.ndarray, mask: np.ndarray, base: tuple[float, float, float], contrast: float = 1.0) -> np.ndarray:
    """Replace the colour of the masked texels by `base`, keeping their light and dark (the weave).

    The masked texels are normalised by their own median, so a region painted brighter than another
    ends up at the same average colour: call it once per region (blocks of the atlas painted at
    different brightnesses would otherwise come out too bright or too dark)."""
    lum = luminance(rgb)
    ref = np.median(lum[mask]) if mask.any() else 0.5
    shade = np.clip(1.0 + (lum / max(ref, 1e-3) - 1.0) * contrast, 0.0, 1.4)
    out = rgb.copy()
    out[mask] = np.clip(np.array(base)[None, :] * shade[mask][:, None], 0, 1)
    return out


def hem_band(rgba: np.ndarray, band: tuple[slice, slice]) -> None:
    """Make a band player-coloured (alpha 0) and pale so that the owner's colour reads."""
    rows, cols = band
    rgba[rows, cols, :3] = np.clip(luminance(rgba[rows, cols, :3])[..., None] * 0.35 + 0.65, 0, 1)
    rgba[rows, cols, 3] = 0.0


def save(rgba: np.ndarray, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(OUT / f"{name}.png", optimize=True)
    print(f"[skins] {name}")


# Undyed linen in three shades, the third a greyer, older cloth.
LINEN = [(0.86, 0.79, 0.64), (0.80, 0.73, 0.58), (0.72, 0.67, 0.56)]
# Hides: red deer, aurochs, roe.
HIDE = [(0.50, 0.37, 0.25), (0.38, 0.29, 0.21), (0.58, 0.46, 0.33)]
# Tanned leather for fringes and linings.
LEATHER = [(0.56, 0.42, 0.28), (0.46, 0.35, 0.25), (0.62, 0.50, 0.36)]


def tunic(n: int) -> None:
    """Man's tunic: the vanilla cloth is a grey, player-coloured area; it becomes linen."""
    img = load_vanilla(f"germ/tunic_legwraps_01_0{n}")
    cloth = img[..., 3] < 0.5
    body, sleeves = cloth.copy(), cloth.copy()
    body[:64] = False
    sleeves[64:] = False
    rgb = tinted(img[..., :3], body, LINEN[n - 1], contrast=0.9)
    rgb = tinted(rgb, sleeves, LINEN[n - 1], contrast=0.6)
    # The leg wraps in the top strip are pale, striped: bast-fibre bindings.
    _, sat, val = hsv(img[..., :3])
    wraps = (~cloth) & (img[..., 3] > 0.5) & (sat < 0.25) & (val > 0.55)
    rgb = tinted(rgb, wraps, tuple(np.array(LINEN[n - 1]) * 0.9), contrast=0.8)
    # Top strip (rows 0-63): trousers, leg wraps, boots. Trousers become hide leggings, boots soft hide shoes.
    strip = np.zeros(cloth.shape, dtype=bool)
    strip[:64, :40] = True
    rgb = tinted(rgb, strip, LEATHER[n - 1], contrast=0.8)
    shoes = np.zeros(cloth.shape, dtype=bool)
    shoes[:64, 82:128] = True
    rgb = tinted(rgb, shoes, tuple(np.array(LEATHER[n - 1]) * 0.7), contrast=0.9)
    rgba = np.concatenate([rgb, np.ones_like(img[..., :1])], axis=-1)
    hem_band(rgba, TUNIC_HEM)
    save(rgba, f"lbk_tunic_0{n}")


def dress(n: int) -> None:
    """Woman's dress: the vanilla dress is dyed ochre; it becomes undyed linen, the belt and pouch stay hide."""
    img = load_vanilla(
        "germ/dress_female_01_01"
    )  # the other two are mottled differently dyed; one source, three linens
    hue, sat, val = hsv(img[..., :3])
    # The belt and pouch are dark and brown, the neckline skin is pale pink.
    cloth = ((img[..., 3] > 0.5) & (sat > 0.3) & (val > 0.3) & ~((hue > 8) & (hue < 35) & (val < 0.45))) | (
        img[..., 3] < 0.5
    )
    body, strip = cloth.copy(), cloth.copy()
    body[:64] = False
    strip[64:] = False
    rgb = tinted(img[..., :3], body, LINEN[n - 1], contrast=1.0)
    rgb = tinted(rgb, strip, LINEN[n - 1], contrast=0.6)  # the top strip holds sleeves and the lower skirt
    rgba = np.concatenate([rgb, img[..., 3:]], axis=-1)
    rgba[..., 3] = 1.0
    hem_band(rgba, DRESS_HEM)
    save(rgba, f"lbk_dress_0{n}")


def fur(source: str, name: str, n: int) -> None:
    """Fur garments: the black-and-white vanilla fur becomes red-deer / aurochs / roe hide;
    leather straps and skin keep their colour."""
    img = load_vanilla(f"{source}_0{n}")
    hue, sat, val = hsv(img[..., :3])
    greyish = (sat < 0.22) | ((val < 0.2) & (sat < 0.5))
    skin = (hue > 12) & (hue < 38) & (sat > 0.2) & (sat < 0.65) & (val > 0.62)
    furry = greyish & ~skin & (img[..., 3] > 0.5)
    rgb = tinted(img[..., :3], furry, HIDE[n - 1], contrast=0.55)
    cloth = img[..., 3] < 0.5  # vanilla's player-coloured parts: the fur's pale linings and breechcloth
    rgb = tinted(rgb, cloth, LEATHER[n - 1], contrast=0.7)
    rgba = np.concatenate([rgb, np.ones_like(img[..., :1])], axis=-1)
    save(rgba, name)


def main() -> None:
    for n in (1, 2, 3):
        tunic(n)
        dress(n)
        fur("germ/furs_01", f"forager_m_0{n}", n)
        fur("hele/tunic_fur_01", f"forager_f_0{n}", n)


if __name__ == "__main__":
    main()
