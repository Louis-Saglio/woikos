#!/usr/bin/env python3
"""Show Woikos models in 0 A.D. next to vanilla units and save screenshots.

    tools/art-preview/preview.py longhouse                # all shots of the longhouse
    tools/art-preview/preview.py longhouse --shots front  # one shot
    tools/art-preview/preview.py --actor structures/woikos/pen.xml --shots overview

What it does:

1. builds an isolated HOME under the scratch directory with two mods: the
   Woikos art (a copy of mod/art, with a generated mod.json) and the
   `woikos-art-preview` mod of this directory (a flat map, a camera director);
2. writes the scene (actor, vanilla units for scale, camera shots) as JSON;
3. starts `pyrogenesis` in a window, waits for the director's `[ARTPREVIEW]
   shot <name>` lines and screenshots the window with `grim` (Wayland /
   Hyprland) after each one;
4. stops the game and reports errors from the engine's `interestinglog.html`.

The engine ignores `$HOME` when XDG_*_HOME variables are set, so those are
unset for the game (same trick as tools/bench).
"""

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes  # noqa: E402  (people at work: scenes.py)


REPO = HERE.parent.parent
SCRATCH = Path(os.environ.get("TMPDIR", Path.home() / ".hermes/cache/scratch")) / "woikos-art-preview"
MAP_CENTRE = 256.0  # metres; the map is 128 tiles of 4 m

# Vanilla unit giving the human scale (about 1.7 m tall), owned by the same player.
SCALE_UNIT = "units/brit/support_female_citizen"

# Camera shots. `look_at` is (x, z, height) in the *model's* frame: x to the right, z along
# the long axis (negative z is the front, with the door, in Blender's +Y terms: see docs/ART.md),
# height above the ground. `yaw` is in degrees: for "relative" shots it is added to the yaw
# that looks at the model's front from outside (0 = facing the front, 180 = from behind);
# otherwise it is the world yaw (0 = looking towards +Z, like the game's default camera).
SHOTS = {
    "overview": {"yaw": 0, "pitch": 35, "zoom": 70},
    "front": {"relative": True, "yaw": 0, "pitch": 22, "zoom": 38, "look_at": (0, -12, 2.5)},
    "back": {"relative": True, "yaw": 180, "pitch": 22, "zoom": 38, "look_at": (0, 12, 2.5)},
    "side": {"relative": True, "yaw": 90, "pitch": 18, "zoom": 48, "look_at": (0, 0, 2.5)},
    "corner": {"relative": True, "yaw": 35, "pitch": 28, "zoom": 45, "look_at": (0, -4, 2)},
    "top": {"yaw": 0, "pitch": 80, "zoom": 60, "look_at": (0, 0, 0)},
    # Rows of people (--row): the camera looks along +Z at figures facing it; `zoom` is the row's width times 1.2.
    "row": {"yaw": 0, "pitch": 8, "zoom": 12, "look_at": (0, 0, 1.0)},
    "row_close": {"yaw": 0, "pitch": 4, "zoom": 8, "look_at": (0, 0, 1.2)},
    "row_back": {"yaw": 180, "pitch": 4, "zoom": 8, "look_at": (0, 0, 1.2)},
}

# Per-model presets: actor, where the scale units stand (x, z relative to the model) and default shots.
PRESETS = {
    "palisade": {
        "actor": "structures/woikos/palisade.xml",
        "copies": [(0.0, 4.0), (0.0, -4.0)],  # the same actor again, to show the segments tile
        "units": [(-2.5, 0.0), (2.5, 1.0)],
        "shots": ["overview", "front", "corner", "side"],
        "scale": 0.3,
    },
    "pen": {
        "actor": "structures/woikos/pen.xml",
        "units": [(0.5, -7.0), (-1.0, 1.0)],  # one outside the gate, one inside
        "shots": ["overview", "front", "corner", "top"],
        "scale": 0.45,
    },
    "granary": {
        "actor": "structures/woikos/granary.xml",
        "units": [(0.0, -4.5), (-3.2, -1.0)],
        "shots": ["overview", "front", "corner", "back"],
        "scale": 0.3,  # camera distances relative to the longhouse's
    },
    "forager_camp": {
        "actor": "structures/woikos/forager_camp.xml",
        "units": [(0.0, -3.0), (-1.5, 0.6), (2.0, 4.2)],
        "shots": ["overview", "corner", "front", "top"],
        "scale": 0.3,
    },
    "founders_camp": {
        "actor": "structures/woikos/founders_camp.xml",
        "units": [(0.0, -3.5), (-1.2, 0.8), (2.5, 4.0)],
        "shots": ["overview", "corner", "front", "top"],
        "scale": 0.34,
    },
    "work_camp": {
        "actor": "structures/woikos/work_camp.xml",
        "units": [(0.0, -2.2), (1.4, 1.4)],
        "shots": ["overview", "corner", "front", "top"],
        "scale": 0.25,
    },
    "longhouse_frame": {
        "actor": "structures/woikos/fndn_longhouse.xml",
        "units": [(1.0, -15.5), (-6.5, -6.0)],
        "shots": ["overview", "corner", "front"],
    },
    "longhouse": {
        "actor": "structures/woikos/longhouse.xml",
        "units": [(3.2, -14.5), (-6.5, -6.0), (6.5, 8.0)],  # model frame: x right, z along the model Z (front = -z)
        "shots": ["overview", "front", "corner", "back", "side", "top"],
    },
}


def isolated_env(home: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if not (k.startswith("XDG_") and k.endswith("_HOME"))}
    env["HOME"] = str(home)
    return env


def install_mods(
    home: Path,
    items: list,
    shots: list,
    art_dir: Path,
    hold_ms: int,
    show_gui: bool,
    templates: dict[str, str] | None = None,
) -> None:
    """Fresh mods folder: copy of the Woikos art + the preview mod with this run's scene."""
    mods = home / ".local/share/0ad/mods"
    shutil.rmtree(mods, ignore_errors=True)
    art_mod = mods / "woikos-art"
    art_mod.mkdir(parents=True)
    shutil.copytree(art_dir, art_mod / "art")
    (art_mod / "mod.json").write_text(
        json.dumps(
            {
                "name": "woikos-art",
                "version": "0.1.0",
                "label": "Woikos art",
                "description": "Woikos art tree under test.",
                "dependencies": ["0ad=0.28.0"],
            }
        )
    )
    preview_mod = mods / "woikos-art-preview"
    shutil.copytree(HERE / "mod", preview_mod)
    for name, xml in (templates or {}).items():  # templates of a scene (scenes.py)
        path = preview_mod / "simulation/templates" / f"{name}.xml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(xml)
    (preview_mod / "simulation/data/woikos_art_preview.json").write_text(
        json.dumps({"items": items, "shots": shots, "holdMs": hold_ms, "showGui": show_gui}, indent=1)
    )


def compress(path: Path) -> None:
    """Shrink a screenshot for the repository: 1280x720, 160-colour palette (about 0.6 MB instead of 2.5)."""
    from PIL import Image

    image = Image.open(path).convert("RGB").resize((1280, 720), Image.LANCZOS)
    image.quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(
        path, optimize=True
    )


def process_tree(pid: int) -> set[int]:
    """The process and its descendants: the engine re-launches itself when it restarts into the
    selected mods, so the window may belong to a child of the process we started."""
    found, todo = {pid}, [pid]
    while todo:
        pgrep = subprocess.run(["pgrep", "-P", str(todo.pop())], capture_output=True, text=True, check=False)
        children = pgrep.stdout.split()
        for child in map(int, children):
            if child not in found:
                found.add(child)
                todo.append(child)
    return found


def find_client(pid: int) -> dict | None:
    out = subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True, check=True).stdout
    tree = process_tree(pid)
    return next((c for c in json.loads(out) if c["pid"] in tree), None)


def place_window(pid: int, width: int, height: int) -> tuple[int, int, int, int] | None:
    """Float the game's window in Hyprland at a fixed size and return its (x, y, w, h).

    A tiled window would be squeezed next to whatever is on the workspace, so
    screenshots would have an arbitrary size. Hyprland >= 0.55 dispatches
    through Lua (`hl.dsp.*`).
    """
    client = find_client(pid)
    if client is None:
        known = subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True, check=False).stdout
        print(
            f"[preview] no window for pid tree {sorted(process_tree(pid))}; "
            f"clients: {[(c['pid'], c['class']) for c in json.loads(known)]}",
            file=sys.stderr,
        )
        return None
    win = f'window = "address:{client["address"]}"'
    for call in (
        f'hl.dsp.window.float({{ action = "set", {win} }})',
        f"hl.dsp.window.resize({{ x = {width}, y = {height}, {win} }})",
        f"hl.dsp.window.move({{ x = 40, y = 60, {win} }})",
    ):
        result = subprocess.run(["hyprctl", "dispatch", call], capture_output=True, text=True, check=False)
        if "ok" not in result.stdout:
            print(
                f"[preview] hyprctl dispatch {call}: {result.stdout.strip()} {result.stderr.strip()}", file=sys.stderr
            )
    previous = last_seen = None
    for _ in range(30):  # wait until the game has re-created its viewport at the new size
        time.sleep(0.4)
        client = find_client(pid)
        geometry = (*client["at"], *client["size"]) if client else None
        if geometry == previous and client and client["floating"]:
            return geometry
        previous = geometry
        last_seen = geometry or last_seen
    print(f"[preview] window did not settle (last seen {last_seen})", file=sys.stderr)
    return last_seen


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model", nargs="?", help=f"preset name: {', '.join(PRESETS)}")
    ap.add_argument("--actor", help="actor path relative to art/actors (overrides the preset)")
    ap.add_argument("--shots", help=f"comma-separated shots among {', '.join(SHOTS)}")
    ap.add_argument(
        "--scene",
        choices=sorted(scenes.SCENES),
        help="real units at work, in a fight or walking (scenes.py), instead of a static model",
    )
    ap.add_argument("--stations", type=int, help="only the first N stations of a --scene")
    ap.add_argument(
        "--row",
        nargs="+",
        metavar="ACTOR",
        help="line up these actors (paths under art/actors, or templates with a '|') facing the camera, "
        "instead of the preset's model",
    )
    ap.add_argument("--spacing", type=float, default=2.2, help="metres between the actors of a --row")
    ap.add_argument(
        "--scale",
        type=float,
        help="camera distance factor relative to a longhouse shot (small subjects: 0.05-0.3; default: the preset's)",
    )
    ap.add_argument("--units", type=int, help="how many scale units to place (default: the preset's)")
    ap.add_argument(
        "--extra",
        action="append",
        default=[],
        metavar="TEMPLATE@X,Z",
        help="more entities, offsets in metres from the model (repeatable)",
    )
    ap.add_argument(
        "--angle",
        type=float,
        default=3 * math.pi / 4,
        help="rotation of the model about the vertical axis, radians (default: the game's default placement angle)",
    )
    ap.add_argument("--out", type=Path, default=REPO / "docs/art", help="screenshot directory")
    ap.add_argument("--art", type=Path, default=REPO / "mod/art", help="art tree under test")
    ap.add_argument("--size", default="1600x900", help="window size")
    ap.add_argument(
        "--hold-ms", type=int, default=1500, help="how long every shot stays up after its screenshot signal"
    )
    ap.add_argument("--show-gui", action="store_true", help="keep the game's interface in the screenshots")
    ap.add_argument("--full-size", action="store_true", help="keep screenshots at the window's size, uncompressed")
    ap.add_argument("--keep-open", action="store_true", help="do not exit after the last shot (kill the game yourself)")
    args = ap.parse_args()

    preset = PRESETS.get(args.model or "", {"actor": None, "units": [(1.5, 8.0)], "shots": ["overview", "corner"]})
    if args.row:
        preset = {"actor": args.row[0], "units": [], "shots": ["row", "row_close"], "scale": 1.0}
        args.angle = math.pi  # facing the camera, which looks along +Z
    actor = args.actor or preset["actor"]
    if not actor and not args.scene:
        ap.error("give a preset name, --actor, --row or --scene")
    name = args.model or (Path(actor).stem if actor else "scene")
    shot_names = args.shots.split(",") if args.shots else preset.get("shots", [])
    unit_spots = preset.get("units", [])[: args.units] if args.units is not None else preset.get("units", [])

    c = MAP_CENTRE
    # The engine draws a model turned by (rotation + pi): see docs/ART.md. `world` maps a
    # model-frame offset (x right, z along the model's Z axis) to a world offset.
    phi = args.angle + math.pi

    def world(x: float, z: float) -> tuple[float, float]:
        return x * math.cos(phi) + z * math.sin(phi), -x * math.sin(phi) + z * math.cos(phi)

    items = [{"template": f"actor|{actor}", "x": c, "z": c, "angle": args.angle, "player": 1}]
    if args.row:
        items = [
            {
                "template": a if "|" in a else f"actor|{a}",
                "x": c + (i - (len(args.row) - 1) / 2) * args.spacing,
                "z": c,
                "angle": args.angle,
                "player": 1,
            }
            for i, a in enumerate(args.row)
        ]
    for x, z in preset.get("copies", []):
        items.append(
            {
                "template": f"actor|{actor}",
                "x": c + world(x, z)[0],
                "z": c + world(x, z)[1],
                "angle": args.angle,
                "player": 1,
            }
        )
    items += [
        {"template": SCALE_UNIT, "x": c + world(x, z)[0], "z": c + world(x, z)[1], "angle": 2.0 + i, "player": 1}
        for i, (x, z) in enumerate(unit_spots)
    ]
    for extra in args.extra:
        template, at = extra.split("@")
        x, z = (float(v) for v in at.split(","))
        items.append({"template": template, "x": c + world(x, z)[0], "z": c + world(x, z)[1], "angle": 0, "player": 1})
    shots = []
    for shot in shot_names:
        s = SHOTS[shot]
        lx, lz, ly = s.get("look_at", (0, 0, 0))
        wx, wz = world(lx, lz)
        yaw = s["yaw"] + (math.degrees(args.angle) + 180 if s.get("relative") else 0)
        k = (
            args.scale if args.scale is not None else preset.get("scale", 1.0)
        )  # small models: closer camera, look-at points scaled alike
        wx, wz = wx * k, wz * k
        zoom = s["zoom"] * k
        if args.row and shot == "row":
            zoom = max(7.0, 1.3 * args.spacing * len(args.row))
        shots.append(
            {"name": shot, "x": c + wx, "z": c + wz, "height": ly * k, "yaw": yaw, "pitch": s["pitch"], "zoom": zoom}
        )

    templates: dict[str, str] = {}
    players = 1
    if args.scene:
        items, shots, templates, players = scenes.SCENES[args.scene](args.stations)
        name = args.scene
    home = SCRATCH / "home"
    install_mods(home, items, shots, args.art, args.hold_ms, args.show_gui, templates)
    log_dir = home / ".local/state/0ad/log"
    shutil.rmtree(log_dir, ignore_errors=True)
    args.out.mkdir(parents=True, exist_ok=True)

    xres, yres = args.size.split("x")
    cmd = [
        "stdbuf",
        "-oL",
        "pyrogenesis",
        "-autostart=random/woikos_art_preview",
        "-autostart-seed=1",
        "-autostart-size=128",
        f"-autostart-players={players}",
        "-autostart-player=1",
        "-autostart-victory=endless",
        "-autostart-disable-replay",
        "-autostart-visibility=revealed",
        "-mod=public",
        "-mod=woikos-art",
        "-mod=woikos-art-preview",
        "-nosound",
        "-conf=windowed:true",
        f"-xres={xres}",
        f"-yres={yres}",
        "-conf=view.zoom.min:5",
        "-conf=view.height.min:1",
        "-conf=view.rotate.x.min:5",
        "-conf=view.rotate.x.max:89",
        "-conf=hidpi:false",
    ]
    print("[preview]", " ".join(cmd))
    game = subprocess.Popen(cmd, env=isolated_env(home), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    taken = []
    geometry = None
    deadline = time.monotonic() + 300
    try:
        for line in game.stdout:
            if "ARTPREVIEW" in line or "ERROR" in line:
                print("[game]", line.rstrip())
            m = re.search(r"\[ARTPREVIEW\] shot (\w+)", line)
            if m:
                geometry = geometry or place_window(game.pid, int(xres), int(yres))
            if m and m.group(1).startswith("_"):
                continue  # a warm-up shot: no picture
            if m:
                geo = geometry
                target = args.out / f"{name}_{m.group(1)}.png"
                if geo is None:
                    print("[preview] window not found", file=sys.stderr)
                    continue
                x, y, w, h = geo
                subprocess.run(["grim", "-g", f"{x},{y} {w}x{h}", str(target)], check=True)
                if not args.full_size:
                    compress(target)
                taken.append(target)
                print(f"[preview] saved {target}")
            if "[ARTPREVIEW] done" in line and args.keep_open:
                break
            if time.monotonic() > deadline:
                print("[preview] timeout", file=sys.stderr)
                break
    finally:
        if not args.keep_open and game.poll() is None:
            game.terminate()
        try:
            game.wait(timeout=20)
        except subprocess.TimeoutExpired:
            game.kill()

    errors = log_dir / "interestinglog.html"
    if errors.exists():
        text = re.sub(r"<[^>]+>", "", errors.read_text(errors="replace"))
        lines = [ln for ln in text.splitlines() if ln.strip()]
        print(f"[preview] interestinglog.html: {len(lines)} lines")
        for ln in lines[:40]:
            print("   ", ln)
    return 0 if taken else 1


if __name__ == "__main__":
    sys.exit(main())
