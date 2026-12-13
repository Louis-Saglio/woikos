#!/usr/bin/env python3
"""Make children: scaled copies of 0 A.D.'s citizen meshes, animations and heads.

    tools/build_child.py        # writes mod/art/meshes/skeletal/woikos, art/animation/woikos/child, meshes/props/woikos

0 A.D. has no child model and the actor format has no scale. But the engine accepts
`.pmd` (mesh) and `.psa` (animation) files directly when no `.dae` source exists, and
both are small binary formats (source/graphics/ModelDef.cpp, SkeletonAnimDef.cpp).
A child is therefore the adult skeleton *uniformly scaled*: every vertex, every bone's
bind translation and prop point of the mesh, and every translation key of each
animation, are multiplied by `BODY_SCALE`; rotations, normals, UVs, skin weights stay
the same, so all animations keep working. The heads (static props on the head bone)
are scaled by the larger `HEAD_SCALE`: a child's head is big for its body.

The sources are read from the installed game (public.zip) and only the scaled results
are written (CC-BY-SA 3.0 derivatives, see docs/ART.md).
"""

import struct
import zipfile
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
ART = REPO / "mod/art"
GAME_ZIP = Path("/usr/share/0ad/data/mods/public/public.zip")

BODY_SCALE = 0.62  # a 1.72 m adult becomes a child of about 1.07 m, five or six years old
HEAD_SCALE = 0.85

BODIES = ["m_tunic_short", "f_dress"]
HEADS = ["head_longhair", "dudette_head_a", "head_boudicca", "head_female_d"]
ANIMATIONS = {  # source under art/animation/biped -> name of the child's copy
    "citizen/idle_relax_m_a": "idle_relax_m",
    "citizen/idle_relax_f": "idle_relax_f",
    "citizen/walk_relax_m": "walk_relax_m",
    "citizen/walk_relax_f": "walk_relax_f",
    "citizen/run": "run",
    "infantry/death_a": "death_a",
    "infantry/death_b": "death_b",
}


def scale_pmd(data: bytes, scale: float) -> bytes:
    """Scale a `.pmd` (PSMD, version 3 or 4) about the origin: vertices, bone bind translations, prop points."""
    buf = bytearray(data)
    assert buf[:4] == b"PSMD"
    version = struct.unpack_from("<I", buf, 4)[0]
    o = 12
    num_vertices = struct.unpack_from("<I", buf, o)[0]
    o += 4
    uv_sets = 1
    if version >= 4:
        uv_sets = struct.unpack_from("<I", buf, o)[0]
        o += 4
    for _ in range(num_vertices):
        pos = struct.unpack_from("<3f", buf, o)
        struct.pack_into("<3f", buf, o, *(c * scale for c in pos))
        o += 12 + 12 + 8 * uv_sets + 20  # position, normal, UVs, blend (4 bone bytes + 4 weights)
    num_faces = struct.unpack_from("<I", buf, o)[0]
    o += 4 + 6 * num_faces
    num_bones = struct.unpack_from("<I", buf, o)[0]
    o += 4
    for _ in range(num_bones):  # translation (3 floats), rotation (4 floats)
        t = struct.unpack_from("<3f", buf, o)
        struct.pack_into("<3f", buf, o, *(c * scale for c in t))
        o += 28
    num_props = struct.unpack_from("<I", buf, o)[0]
    o += 4
    for _ in range(num_props):
        name_len = struct.unpack_from("<I", buf, o)[0]
        o += 4 + name_len
        t = struct.unpack_from("<3f", buf, o)
        struct.pack_into("<3f", buf, o, *(c * scale for c in t))
        o += 12 + 16 + 1  # position, rotation, bone index
    assert o == len(buf), f"unexpected trailing data ({len(buf) - o} bytes)"
    return bytes(buf)


def scale_psa(data: bytes, scale: float) -> bytes:
    """Scale a `.psa` (PSSA, version 1): the translation of every bone key in every frame."""
    buf = bytearray(data)
    assert buf[:4] == b"PSSA"
    o = 12
    name_len = struct.unpack_from("<I", buf, o)[0]
    o += 4 + name_len + 4  # name, frame time
    num_keys, num_frames = struct.unpack_from("<II", buf, o)
    o += 8
    for _ in range(num_keys * num_frames):  # translation (3 floats), rotation (4 floats)
        t = struct.unpack_from("<3f", buf, o)
        struct.pack_into("<3f", buf, o, *(c * scale for c in t))
        o += 28
    assert o == len(buf), f"unexpected trailing data ({len(buf) - o} bytes)"
    return bytes(buf)


def main() -> None:
    with zipfile.ZipFile(GAME_ZIP) as z:

        def vanilla(path: str) -> bytes:
            """The engine's cached conversion of `art/<path>.dae`."""
            return z.read(f"art/{path}.dae.cached.{'psa' if path.startswith('animation') else 'pmd'}")

        for body in BODIES:
            out = ART / f"meshes/skeletal/woikos/child_{body}.pmd"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(scale_pmd(vanilla(f"meshes/skeletal/new/{body}"), BODY_SCALE))
            print(f"[child] {out.relative_to(REPO)}")
        for head in HEADS:
            out = ART / f"meshes/props/woikos/child_{head}.pmd"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(scale_pmd(vanilla(f"meshes/props/new/{head}"), HEAD_SCALE))
            print(f"[child] {out.relative_to(REPO)}")
        for source, name in ANIMATIONS.items():
            out = ART / f"animation/woikos/child/{name}.psa"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(scale_psa(vanilla(f"animation/biped/{source}"), BODY_SCALE))
            print(f"[child] {out.relative_to(REPO)}")


if __name__ == "__main__":
    main()
