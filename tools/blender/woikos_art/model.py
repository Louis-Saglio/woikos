"""Shared entry point of the model scripts.

A model script (tools/blender/<name>.py) declares a `Model` and calls `main`:

    blender -b --factory-startup --python tools/blender/longhouse.py -- --out mod/art

`main` empties the scene, paints the atlas, builds the mesh in Blender, then
writes the COLLADA mesh and the textures into the mod's `art/` tree, where the
actor XML expects them (docs/ART.md).
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np

from .collada import write_dae
from .geometry import MeshBuilder
from .texture import Atlas, Painted, save_decal

MESH_DIR = "meshes/structural/woikos"
TEXTURE_DIR = "textures/skins/structural/woikos"


@dataclass
class Model:
    """One exported model: a mesh plus the single atlas it is textured with."""

    name: str  # file stem of the .dae and of the textures
    atlas_size: int
    regions: dict[str, tuple[int, int, int, int]]
    paint: Callable[[Atlas], None]  # fills the atlas regions
    build: Callable[[Atlas], MeshBuilder]  # returns the geometry; uses atlas.uv(...)
    normal_strength: float = 2.0
    decals: tuple["Decal", ...] = ()


@dataclass
class Decal:
    """A ground decal (a texture draped over the terrain, see `<decal>` in actors).

    `paint(height_px, width_px)` returns `(Painted, alpha)`; the decal is
    `width` metres across (model X) and `depth` metres long (model Z), which the
    actor XML must repeat."""

    name: str
    pixels: tuple[int, int]  # (width, height) in pixels
    paint: Callable[[int, int], tuple[Painted, np.ndarray]]
    normal_strength: float = 2.0


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build a Woikos model into a mod's art/ tree.")
    parser.add_argument("--out", type=Path, required=True, help="the mod's art/ directory (e.g. mod/art)")
    parser.add_argument("--blend", type=Path, help="also save the Blender scene here (for inspection, not committed)")
    parser.add_argument("--no-textures", action="store_true", help="skip painting the atlas (geometry only)")
    return parser.parse_args(argv)


def main(model: Model) -> None:
    import bpy

    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)

    atlas = Atlas(model.atlas_size, model.regions)
    if not args.no_textures:
        model.paint(atlas)
        written = atlas.save(args.out / TEXTURE_DIR, model.name, model.normal_strength)
        print(f"[woikos] textures: {', '.join(str(p) for p in written)}")

    builder = model.build(atlas)
    # Authoring convention: the front of a model is at +Y. The engine turns every
    # model by half a turn (CCmpPosition::GetInterpolatedTransform adds pi to the
    # entity's rotation), so the front must end up at the game's -Z for the
    # building to face the heading it was given (the default placement angle
    # then shows the front to the south-east).
    builder.rotate_z(math.pi)
    obj = builder.to_blender(model.name)
    stats = write_dae(obj, args.out / MESH_DIR / f"{model.name}.dae")
    print(f"[woikos] {model.name}: {stats['vertices']} vertices, {stats['triangles']} triangles")
    if not args.no_textures:
        for decal in model.decals:
            painted, alpha = decal.paint(decal.pixels[1], decal.pixels[0])
            save_decal(args.out / TEXTURE_DIR, decal.name, painted, alpha, decal.normal_strength)
            print(f"[woikos] decal: {decal.name}")
    if args.blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend))
