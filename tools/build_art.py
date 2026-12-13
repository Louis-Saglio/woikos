#!/usr/bin/env python3
"""Rebuild every Woikos model into mod/art with Blender (headless).

    tools/build_art.py                  # all models
    tools/build_art.py longhouse pen    # some of them
    tools/build_art.py --blend-dir /tmp/blends longhouse   # also keep the .blend scenes

A model is a script tools/blender/<name>.py that ends with `main(MODEL)`
(see tools/blender/woikos_art/model.py). The driver runs

    blender -b --factory-startup --python tools/blender/<name>.py -- --out mod/art

once per model. Blender is started with a minimal PATH: if a Python virtualenv
is first on PATH, Blender picks up that interpreter's standard library instead
of its own and fails with "No module named 'math'".
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
BLENDER_DIR = REPO / "tools" / "blender"


def models() -> list[str]:
    """Names of the model scripts: every tools/blender/*.py that calls main()."""
    return sorted(p.stem for p in BLENDER_DIR.glob("*.py") if "main(MODEL)" in p.read_text())


def build(name: str, out: Path, blend_dir: Path | None) -> None:
    cmd = ["blender", "-b", "--factory-startup", "--python", str(BLENDER_DIR / f"{name}.py"), "--", "--out", str(out)]
    if blend_dir:
        blend_dir.mkdir(parents=True, exist_ok=True)
        cmd += ["--blend", str(blend_dir / f"{name}.blend")]
    env = {**os.environ, "PATH": "/usr/local/bin:/usr/bin:/bin"}
    print(f"== {name}")
    result = subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)
    for line in result.stdout.splitlines():
        if line.startswith("[woikos]") or "Error" in line or "Traceback" in line:
            print(line)
    if result.returncode != 0 or "Traceback" in result.stdout + result.stderr:
        print(result.stdout[-3000:], result.stderr[-3000:], sep="\n", file=sys.stderr)
        raise SystemExit(f"building {name} failed")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="models to build (default: all)")
    ap.add_argument("--out", type=Path, default=REPO / "mod" / "art", help="the mod's art/ directory")
    ap.add_argument("--blend-dir", type=Path, help="also save the Blender scenes here")
    args = ap.parse_args()
    for name in args.names or models():
        build(name, args.out, args.blend_dir)


if __name__ == "__main__":
    main()
