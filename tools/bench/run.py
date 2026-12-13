#!/usr/bin/env python3
"""Measure how many trees and moving animals the engine can afford.

Each probe runs one game of the `woikos-bench` mod (tools/bench/mod) in its own
HOME under the scratch directory, on a flat map holding the counts given on
the command line.

- Headless (default): times every simulation turn from the engine's `Turn N`
  lines. A turn simulates 200 ms of game time; in a visual game the renderer
  needs most of that budget, so the simulation should stay well below it.
- Visual (--visual): opens a game window looking at the centre of the map and
  reads the frame rate printed by the mod's GUI probe once a second.

    tools/bench/run.py --animals 0,500,1000,2000 --trees 3000 --template bench/deer_drift
    tools/bench/run.py --visual --animals 0,2000 --trees 5000

Prints one line per probe and appends them as JSON lines to --out.
"""

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path


BENCH_MOD = Path(__file__).resolve().parent / "mod"
SCRATCH = Path(os.environ.get("TMPDIR", Path.home() / ".hermes/cache/scratch")) / "woikos-bench"
WARMUP_TURNS = 20


def isolated_env(home):
    """The engine honours XDG_*_HOME before HOME: drop them so a probe stays in its HOME."""
    env = {k: v for k, v in os.environ.items() if not (k.startswith("XDG_") and k.endswith("_HOME"))}
    env["HOME"] = str(home)
    return env


def summarise(samples, prefix):
    samples = sorted(samples)
    if not samples:
        return {}
    return {
        f"{prefix}_mean": statistics.fmean(samples),
        f"{prefix}_p05": samples[int(len(samples) * 0.05)],
        f"{prefix}_p50": samples[len(samples) // 2],
        f"{prefix}_p95": samples[min(len(samples) - 1, int(len(samples) * 0.95))],
        f"{prefix}_max": samples[-1],
    }


def run_probe(args, animals, trees):
    tag = f"a{animals}-t{trees}-{args.template.replace('/', '_')}-s{args.size}{'-visual' if args.visual else ''}"
    home = SCRATCH / tag
    shutil.rmtree(home, ignore_errors=True)
    mods = home / ".local/share/0ad/mods"
    mods.mkdir(parents=True)
    shutil.copytree(BENCH_MOD, mods / "woikos-bench")
    params = {
        "trees": trees,
        "treeTemplate": args.tree_template,
        "animals": animals,
        "animalTemplate": args.template,
        "minutes": 1000 if args.visual else args.minutes,
    }
    (mods / "woikos-bench/simulation/data/woikos_bench_params.json").write_text(json.dumps(params))

    cmd = [
        "stdbuf",
        "-oL",
        "pyrogenesis",
        "-autostart=random/woikos_bench",
        "-autostart-seed=1",
        f"-autostart-size={args.size}",
        "-autostart-players=1",
        "-autostart-player=-1",
        "-autostart-victory=endless",
        "-autostart-disable-replay",
        "-mod=public",
        "-mod=woikos-bench",
    ]
    if args.visual:
        # Lift the 60 fps cap so the probe measures headroom, not the limiter.
        cmd += [
            "-nosound",
            "-conf=windowed:true",
            "-xres=1600",
            "-yres=900",
            "-conf=adaptivefps.session:1000",
            "-conf=vsync:false",
        ]
    else:
        cmd += ["-autostart-nonvisual"]

    turn_stamps, fps = [], []
    started = time.monotonic()
    with subprocess.Popen(
        cmd, env=isolated_env(home), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    ) as proc:
        assert proc.stdout is not None
        for line in proc.stdout:
            if line.startswith("Turn "):
                turn_stamps.append(time.monotonic())
            elif line.startswith("[BENCH] fps "):
                fps.append(float(line.split()[2]))
            if time.monotonic() - started > args.timeout:
                proc.kill()
                break

    result = {
        "animals": animals,
        "trees": trees,
        "template": args.template,
        "size": args.size,
        "visual": args.visual,
        "returncode": proc.returncode,
    }
    if args.visual:
        result.update(summarise(fps, "fps"))
    else:
        steady = [
            1000 * (b - a) for a, b in zip(turn_stamps[WARMUP_TURNS:], turn_stamps[WARMUP_TURNS + 1 :], strict=False)
        ]
        result["turns"] = len(turn_stamps)
        result["load_s"] = (turn_stamps[0] - started) if turn_stamps else None
        result.update(summarise(steady, "ms"))
    log = home / ".local/state/0ad/log/interestinglog.html"
    result["errors"] = re.findall(r"ERROR[^<]*", log.read_text(errors="replace")) if log.exists() else None
    shutil.rmtree(home, ignore_errors=True)
    return result


def describe(r):
    head = f"animals={r['animals']:5d} trees={r['trees']:5d} {r['template']} size={r['size']}: "
    if r["visual"]:
        body = f"fps mean {r.get('fps_mean', 0):.1f} p05 {r.get('fps_p05', 0):.1f} p50 {r.get('fps_p50', 0):.1f}"
    else:
        body = (
            f"{r['turns']} turns, load {r['load_s'] or 0:.1f}s, ms/turn mean {r.get('ms_mean', 0):.1f} "
            f"p50 {r.get('ms_p50', 0):.1f} p95 {r.get('ms_p95', 0):.1f} max {r.get('ms_max', 0):.1f}"
        )
    return head + body + f", errors {r['errors']}"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--animals", default="0,500,1000,2000", help="comma-separated animal counts")
    parser.add_argument("--trees", default="0", help="comma-separated tree counts")
    parser.add_argument("--template", default="gaia/fauna_deer", help="animal template")
    parser.add_argument("--tree-template", default="gaia/tree/oak")
    parser.add_argument("--size", type=int, default=256, help="map size in tiles (4 m each)")
    parser.add_argument("--minutes", type=float, default=3, help="in-game minutes per headless probe")
    parser.add_argument("--visual", action="store_true", help="measure the frame rate in a game window")
    parser.add_argument("--timeout", type=float, default=900, help="wall-clock cap per probe, seconds")
    parser.add_argument("--out", type=Path, help="append results as JSON lines")
    args = parser.parse_args()

    for trees in map(int, args.trees.split(",")):
        for animals in map(int, args.animals.split(",")):
            result = run_probe(args, animals, trees)
            print(describe(result), flush=True)
            if args.out:
                with args.out.open("a") as f:
                    f.write(json.dumps(result) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
