#!/usr/bin/env python3
"""Run a visual game with the selection tour and screenshot every stop.

    tools/tour_shots.py OUTDIR [--years 12] [--speed 4] [--seed 1] [--size 320] [--warmup SECONDS]

Starts tools/run.py --visual --autopilot --tour, waits for the game window
(Hyprland), and each time the tour selects something takes a screenshot of
the window with grim: OUTDIR/<n>_<class>.png. Stops after one full tour once
the given number of game years has passed, or when the game ends.
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent


def window_geometry():
    clients = json.loads(
        subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True, check=True).stdout
    )
    for client in clients:
        if client.get("class") == "pyrogenesis":
            (x, y), (w, h) = client["at"], client["size"]
            return f"{x},{y} {w}x{h}"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("--years", type=float, default=12)
    parser.add_argument("--speed", type=float, default=4)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--size", type=int, default=320)
    parser.add_argument("--stop-seconds", type=float, default=6)
    parser.add_argument("--shots", type=int, default=16, help="stop after this many screenshots")
    parser.add_argument("--warmup", type=float, default=0, help="real seconds before the first shot")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        str(REPO / "tools/run.py"),
        "--visual",
        "--autopilot",
        "--years",
        str(args.years),
        "--speed",
        str(args.speed),
        "--seed",
        str(args.seed),
        "--size",
        str(args.size),
        "--tour",
        str(args.stop_seconds),
        "--report-every",
        "100",
        "--reveal",
    ]
    shots = 0
    started = time.monotonic()
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as proc:
        assert proc.stdout is not None
        for line in proc.stdout:
            if not line.startswith("[TOUR] ") or time.monotonic() - started < args.warmup:
                continue
            # Let the camera move and the panels refresh.
            time.sleep(1.5)
            geometry = window_geometry()
            if not geometry:
                continue
            kind = line.split()[1]
            path = args.out / f"{shots:02d}_{kind}.png"
            subprocess.run(["grim", "-g", geometry, str(path)], check=False)
            print(path, flush=True)
            shots += 1
            if shots >= args.shots:
                proc.terminate()
                break
    return 0


if __name__ == "__main__":
    sys.exit(main())
