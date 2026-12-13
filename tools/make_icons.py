#!/usr/bin/env python3
"""Make Woikos's icons: resources (clay, timber), combat roles, minimap frame.

0 A.D. ships its icons only as cached DDS in public.zip. This script reads the
stone and wood icons from there, recolours them (clay: terracotta stone;
timber: dark, reddish wood) and writes PNGs into the mod, plus the GUI icon
definitions. The combat-role icons are drawn from scratch. The output is committed; rerun only to change the icons.

    tools/make_icons.py [--zip /usr/share/0ad/data/mods/public/public.zip]
"""

import argparse
import io
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance


REPO = Path(__file__).resolve().parent.parent
ICONS_IN_ZIP = "art/textures/ui/session/icons/resources/{}.png.cached.dds"
ICONS_OUT = REPO / "mod/art/textures/ui/session/icons/resources"
GUI_OUT = REPO / "mod/gui/common/resources"

# (new icon, source icon, RGB tint, brightness)
RECIPES = [
    ("clay", "stone", (196, 104, 58), 1.05),
    ("timber", "wood", (120, 70, 40), 0.85),
]

ROLE_ICONS_OUT = REPO / "mod/art/textures/ui/session/icons/woikos"
MINIMAP_BACKGROUND_IN_ZIP = "art/textures/ui/session/icons/bkg/background_circle_germ.png.cached.dds"
MINIMAP_BACKGROUND_OUT = REPO / "mod/art/textures/ui/session/icons/bkg/background_circle_lbk.png"

# Colours of the drawn role icons.
WOOD = (150, 100, 55, 255)
FLINT = (205, 205, 195, 255)
SINEW = (230, 215, 170, 255)
SKIN = (215, 170, 130, 255)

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


def draw_role_icons():
    """Simple drawn icons for the combat-role buttons (64 x 64, transparent)."""
    ROLE_ICONS_OUT.mkdir(parents=True, exist_ok=True)
    scale = 4  # draw large, downsample for smooth edges

    def canvas():
        image = Image.new("RGBA", (64 * scale, 64 * scale), (0, 0, 0, 0))
        return image, ImageDraw.Draw(image)

    def save(image, name):
        image.resize((64, 64), Image.LANCZOS).save(ROLE_ICONS_OUT / f"role_{name}.png")

    def s(*points):
        return [v * scale for v in points]

    image, draw = canvas()  # bow: a curved stave and its string, an arrow
    draw.arc(s(8, 6, 44, 58), start=270, end=90, fill=WOOD, width=5 * scale)
    draw.line(s(26, 7, 26, 57), fill=SINEW, width=1 * scale)
    draw.line(s(14, 32, 58, 32), fill=WOOD, width=2 * scale)
    draw.polygon(s(58, 32, 50, 28, 50, 36), fill=FLINT)
    save(image, "bow")

    image, draw = canvas()  # axe: haft and a polished stone blade
    draw.line(s(18, 58, 44, 8), fill=WOOD, width=5 * scale)
    draw.polygon(s(34, 14, 54, 8, 58, 26, 40, 26), fill=FLINT)
    save(image, "axe")

    image, draw = canvas()  # adze: haft and a blade set across it
    draw.line(s(20, 58, 38, 10), fill=WOOD, width=5 * scale)
    draw.polygon(s(30, 12, 58, 16, 58, 24, 32, 22), fill=FLINT)
    save(image, "adze")

    image, draw = canvas()  # unarmed: an open hand
    draw.rounded_rectangle(s(18, 28, 46, 58), radius=6 * scale, fill=SKIN)
    for x in (18, 25, 32, 39):
        draw.rounded_rectangle(s(x, 10, x + 6, 32), radius=3 * scale, fill=SKIN)
    draw.rounded_rectangle(s(42, 30, 56, 38), radius=3 * scale, fill=SKIN)
    save(image, "unarmed")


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
        # The minimap frame is chosen by civ code: the Germans' plain one, for now.
        MINIMAP_BACKGROUND_OUT.parent.mkdir(parents=True, exist_ok=True)
        Image.open(io.BytesIO(archive.read(MINIMAP_BACKGROUND_IN_ZIP))).save(MINIMAP_BACKGROUND_OUT)
    draw_role_icons()
    print(f"icons written to {ICONS_OUT}, {ROLE_ICONS_OUT} and {GUI_OUT}")


if __name__ == "__main__":
    main()
