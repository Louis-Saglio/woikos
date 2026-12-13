"""Procedural painting of the texture atlas of a model (numpy + PIL).

A model owns one square atlas, split into named rectangular *regions* (thatch,
daub, planks...). Each region is painted by a function returning colour and
height; heights give the normal map. The atlas is saved as

- `<name>.png`       RGBA: colour in RGB, **player-colour mask in alpha**
                     (alpha = 255: keep the colour; alpha = 0: multiplied by
                     the owner's colour in game, see shaders model_common.fs);
- `<name>_norm.png`  tangent-space normal map (OpenGL convention, +Y up).

The engine converts PNGs to DDS by itself (art/textures/textures.xml: DXT5,
mipmaps, `normal=true` for `*_norm*.png`), like it does for vanilla mods.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image


GUTTER = 6  # pixels of padding around every region, against mip-map and filter bleeding


# --------------------------------------------------------------------- noise


def fbm(
    shape: tuple[int, int], beta: float = 2.0, seed: int = 0, stretch: tuple[float, float] = (1.0, 1.0)
) -> np.ndarray:
    """Tileable fractal noise in [0, 1], shaped (h, w).

    Filters white noise in Fourier space with a 1/f^beta spectrum, which makes
    it periodic in both axes (safe to repeat). `stretch` = (sy, sx) elongates
    features: sy > 1 stretches them along y (the first axis), e.g. straw
    running down a roof.
    """
    h, w = shape
    rng = np.random.RandomState(seed)
    spectrum = np.fft.fft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None] * stretch[0]
    fx = np.fft.fftfreq(w)[None, :] * stretch[1]
    radius = np.sqrt(fx**2 + fy**2)
    radius[0, 0] = 1.0
    spectrum *= 1.0 / radius ** (beta / 2)
    spectrum[0, 0] = 0
    out = np.fft.ifft2(spectrum).real
    out -= out.min()
    return out / max(out.max(), 1e-9)


def mix(a: np.ndarray, b: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Linear blend of colours a and b (3-vectors or (h,w,3)) with mask t ((h,w) or (h,w,1))."""
    t = np.asarray(t, dtype=np.float64)
    if t.ndim == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def hex_rgb(code: str) -> np.ndarray:
    """'#B59A55' → float RGB in [0, 1]."""
    code = code.lstrip("#")
    return np.array([int(code[i : i + 2], 16) for i in (0, 2, 4)], dtype=np.float64) / 255.0


def smoothstep(lo: float, hi: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


# --------------------------------------------------------------------- atlas


@dataclass
class Painted:
    """The result of painting one region."""

    rgb: np.ndarray  # (h, w, 3) floats in [0, 1]
    height: (
        np.ndarray
    )  # (h, w) floats, any scale (1.0 ≈ 1 % of the region width of relief... see Atlas.normal_strength)
    player: np.ndarray | None = None  # (h, w) in [0, 1]: 1 = tinted by the owner's colour


class Atlas:
    """A square texture atlas made of named pixel rectangles."""

    def __init__(self, size: int, regions: dict[str, tuple[int, int, int, int]]):
        self.size = size
        self.regions = regions  # name → (x, y, w, h), y from the top, in pixels
        self.rgb = np.full((size, size, 3), 0.05)
        self.height = np.zeros((size, size))
        self.player = np.zeros((size, size))
        self._check_overlaps()

    def _check_overlaps(self) -> None:
        items = list(self.regions.items())
        for i, (a, (ax, ay, aw, ah)) in enumerate(items):
            if ax < 0 or ay < 0 or ax + aw > self.size or ay + ah > self.size:
                raise ValueError(f"region {a} leaves the atlas")
            for b, (bx, by, bw, bh) in items[i + 1 :]:
                if (
                    ax < bx + bw + 2 * GUTTER
                    and bx < ax + aw + 2 * GUTTER
                    and ay < by + bh + 2 * GUTTER
                    and by < ay + ah + 2 * GUTTER
                ):
                    raise ValueError(f"regions {a} and {b} are closer than the {GUTTER}px gutter")

    def size_of(self, name: str) -> tuple[int, int]:
        """(height, width) of a region in pixels, the shape painters must return."""
        _, _, w, h = self.regions[name]
        return h, w

    def uv(
        self, name: str, u0: float = 0, v0: float = 0, u1: float = 1, v1: float = 1
    ) -> tuple[float, float, float, float]:
        """COLLADA UV rect of a sub-rectangle of a region, given in region-local
        coordinates (u to the right, v upwards, both in [0, 1])."""
        x, y, w, h = self.regions[name]
        s = self.size

        def gu(u: float) -> float:
            return (x + u * w) / s

        def gv(v: float) -> float:
            return 1.0 - (y + (1.0 - v) * h) / s

        return gu(u0), gv(v0), gu(u1), gv(v1)

    def paint(self, name: str, painted: Painted, wrap_x: bool = True, wrap_y: bool = False) -> None:
        """Write a painted region, plus a gutter that continues it (wrapping
        around for regions the model tiles, clamping otherwise)."""
        x, y, w, h = self.regions[name]
        g = GUTTER
        mode_y = "wrap" if wrap_y else "edge"
        mode_x = "wrap" if wrap_x else "edge"

        def pad(a: np.ndarray) -> np.ndarray:
            out = np.pad(a, [(g, g), (0, 0)] + [(0, 0)] * (a.ndim - 2), mode=mode_y)
            return np.pad(out, [(0, 0), (g, g)] + [(0, 0)] * (a.ndim - 2), mode=mode_x)

        assert painted.rgb.shape[:2] == (h, w), f"{name}: painter returned {painted.rgb.shape}, expected {(h, w)}"
        player = painted.player if painted.player is not None else np.zeros((h, w))
        sl = (slice(y - g, y + h + g), slice(x - g, x + w + g))
        self.rgb[sl] = pad(painted.rgb)
        self.height[sl] = pad(painted.height)
        self.player[sl] = pad(player)

    def normal_map(self, strength: float = 2.0) -> np.ndarray:
        """Tangent-space normals from the height field (OpenGL: +Y = up the image).
        `strength` scales the relief: height difference per pixel × strength."""
        hgt = self.height
        # Centred differences; image rows grow downwards, so v-up is -d/drow.
        dx = (np.roll(hgt, -1, axis=1) - np.roll(hgt, 1, axis=1)) * 0.5
        dy = -(np.roll(hgt, -1, axis=0) - np.roll(hgt, 1, axis=0)) * 0.5
        n = np.stack([-dx * strength, -dy * strength, np.ones_like(hgt)], axis=-1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        return n * 0.5 + 0.5

    def save(self, directory: Path, name: str, normal_strength: float = 2.0) -> list[Path]:
        """Write `<name>.png` (RGBA) and `<name>_norm.png`."""
        directory.mkdir(parents=True, exist_ok=True)
        alpha = 1.0 - np.clip(self.player, 0, 1)
        rgba = np.concatenate([np.clip(self.rgb, 0, 1), alpha[..., None]], axis=-1)
        color_path = directory / f"{name}.png"
        norm_path = directory / f"{name}_norm.png"
        Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA").save(color_path, optimize=True)
        norm = self.normal_map(normal_strength)
        Image.fromarray((norm * 255 + 0.5).astype(np.uint8), "RGB").save(norm_path, optimize=True)
        return [color_path, norm_path]


def save_decal(
    directory: Path, name: str, painted: Painted, alpha: np.ndarray, normal_strength: float = 2.0
) -> list[Path]:
    """Write a ground decal: `<name>.png` (RGBA, alpha = opacity of the decal over
    the terrain) and `<name>_norm.png`. Unlike building atlases, the alpha
    channel is a real transparency mask and there is no player colour."""
    directory.mkdir(parents=True, exist_ok=True)
    rgba = np.concatenate([np.clip(painted.rgb, 0, 1), np.clip(alpha, 0, 1)[..., None]], axis=-1)
    hgt = painted.height
    dx = (np.roll(hgt, -1, axis=1) - np.roll(hgt, 1, axis=1)) * 0.5
    dy = -(np.roll(hgt, -1, axis=0) - np.roll(hgt, 1, axis=0)) * 0.5
    n = np.stack([-dx * normal_strength, -dy * normal_strength, np.ones_like(hgt)], axis=-1)
    n = n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5
    color_path, norm_path = directory / f"{name}.png", directory / f"{name}_norm.png"
    Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA").save(color_path, optimize=True)
    Image.fromarray((n * 255 + 0.5).astype(np.uint8), "RGB").save(norm_path, optimize=True)
    return [color_path, norm_path]
