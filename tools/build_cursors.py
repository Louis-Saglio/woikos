#!/usr/bin/env python3
"""Mouse cursors for the Woikos resources that vanilla has no cursor for.

    tools/build_cursors.py          # writes mod/art/textures/cursors/*.png and .txt

The session GUI asks for `action-gather-<subtype>` whenever a selected gatherer
points at a resource. Vanilla has a cursor for `tree` and `rock`, not for
Woikos' clay `pit`: the cursor failed to load, and the engine crashed in SDL
right after logging it. Each cursor here is derived from a vanilla one read from
the installed game (nothing from 0 A.D. is committed unchanged; CC-BY-SA 3.0,
see docs/ART.md):

    action-gather-pit    action-gather-rock, the grey blocks tinted clay ochre
"""

import io
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image


REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "mod/art/textures/cursors"
GAME_ZIP = Path("/usr/share/0ad/data/mods/public/public.zip")
CURSORS = "art/textures/cursors/"

# Loess clay: yellowish brown, the colour of the pits dug beside the longhouses.
CLAY = np.array([0.72, 0.52, 0.30])


def tinted(source: bytes, colour: np.ndarray) -> Image.Image:
    """The cursor with its colours replaced by `colour` at each pixel's brightness; outline and alpha kept."""
    rgba = np.asarray(Image.open(io.BytesIO(source)).convert("RGBA"), dtype=np.float64) / 255.0
    luma = rgba[..., :3] @ np.array([0.299, 0.587, 0.114])
    # Brightness 0.5 maps to the colour itself, black stays black, white stays white.
    rgb = np.where(
        luma[..., None] < 0.5,
        colour * luma[..., None] * 2,
        colour + (1 - colour) * (luma[..., None] * 2 - 1),
    )
    out = np.concatenate([rgb, rgba[..., 3:]], axis=-1)
    return Image.fromarray(np.round(out * 255).astype(np.uint8), "RGBA")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(GAME_ZIP) as z:
        tinted(z.read(f"{CURSORS}action-gather-rock.png"), CLAY).save(OUT / "action-gather-pit.png")
        # The hotspot (the click point, in pixels from the top left).
        (OUT / "action-gather-pit.txt").write_bytes(z.read(f"{CURSORS}action-gather-rock.txt"))
    print(f"wrote {OUT / 'action-gather-pit.png'}")


if __name__ == "__main__":
    main()
