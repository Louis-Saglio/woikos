#!/usr/bin/env python3
"""Make Woikos's resource icons (clay, timber) from 0 A.D.'s own icons.

0 A.D. ships its icons only as cached DDS in public.zip. This script reads the
stone and wood icons from there, recolours them (clay: terracotta stone;
timber: dark, reddish wood) and writes PNGs into the mod, plus the GUI icon
definitions. The output is committed; rerun only to change the icons.

    tools/make_icons.py [--zip /usr/share/0ad/data/mods/public/public.zip]
"""

import argparse
import io
import zipfile
from pathlib import Path

from PIL import Image, ImageEnhance

REPO = Path(__file__).resolve().parent.parent
ICONS_IN_ZIP = "art/textures/ui/session/icons/resources/{}.png.cached.dds"
ICONS_OUT = REPO / "mod/art/textures/ui/session/icons/resources"
GUI_OUT = REPO / "mod/gui/common/resources"

# (new icon, source icon, RGB tint, brightness)
RECIPES = [
    ("clay", "stone", (196, 104, 58), 1.05),
    ("timber", "wood", (120, 70, 40), 0.85),
]

GUI_ICON = """<?xml version="1.0" encoding="utf-8"?>

<setup>
\t<icon name="icon_{name}"
\t\tsprite="stretched:session/icons/resources/{icon}_small.png"
\t\tsize="16 16"
\t/>
</setup>
"""


def tint(image, colour, brightness):
    """Recolour an RGBA icon: keep its luminance and alpha, apply a colour."""
    image = image.convert("RGBA")
    grey = image.convert("L")
    coloured = Image.merge("RGB", [grey.point(lambda v, c=c: v * c // 255) for c in colour])
    coloured = ImageEnhance.Brightness(coloured).enhance(brightness * 1.6)
    coloured.putalpha(image.getchannel("A"))
    return coloured


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zip", default="/usr/share/0ad/data/mods/public/public.zip", type=Path)
    args = parser.parse_args()

    ICONS_OUT.mkdir(parents=True, exist_ok=True)
    GUI_OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.zip) as archive:
        for name, source, colour, brightness in RECIPES:
            for suffix in ("", "_small"):
                data = archive.read(ICONS_IN_ZIP.format(source + suffix))
                icon = tint(Image.open(io.BytesIO(data)), colour, brightness)
                icon.save(ICONS_OUT / f"{name}{suffix}.png")
            subtype = {"clay": "pit", "timber": "tree"}[name]
            (GUI_OUT / f"{name}.xml").write_text(GUI_ICON.format(name=name, icon=name))
            (GUI_OUT / f"{name}_{subtype}.xml").write_text(GUI_ICON.format(name=f"{name}_{subtype}", icon=name))
    print(f"icons written to {ICONS_OUT} and {GUI_OUT}")


if __name__ == "__main__":
    main()
