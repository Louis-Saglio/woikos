#!/usr/bin/env python3
"""Run a Woikos game headless (or in a window) and report what happened.

Each run gets its own HOME under the scratch directory with the working
copy's mod/ linked in as `woikos`, plus the test harness mod
(tools/harness/mod) that prints the state of the world as `[WOIKOS] {json}`
lines every few game years and ends the game after --years.

    tools/run.py --years 30                         # 1 village, nobody playing it
    tools/run.py --years 60 --players 2 --autopilot  # two villages run by the autopilot
    tools/run.py --years 5 --visual                  # watch it
    tools/run.py --years 200 --no-villages           # the ecosystem alone (carrying capacity)

The JSON lines are written to OUT/report.jsonl; errors and warnings of the
engine log are printed at the end and make the exit code non-zero.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
SCRATCH = Path(os.environ.get("TMPDIR", Path.home() / ".hermes/cache/scratch")) / "woikos-run"


def isolated_env(home):
    """The engine honours XDG_*_HOME before HOME: drop them so a run stays in its HOME."""
    env = {k: v for k, v in os.environ.items() if not (k.startswith("XDG_") and k.endswith("_HOME"))}
    env["HOME"] = str(home)
    return env


def prepare_home(home, args):
    shutil.rmtree(home, ignore_errors=True)
    mods = home / ".local/share/0ad/mods"
    mods.mkdir(parents=True)
    (mods / "woikos").symlink_to(REPO / "mod")
    shutil.copytree(REPO / "tools/harness/mod", mods / "woikos-harness")
    settings = {
        "years": args.years,
        "reportEvery": args.report_every,
        "removeVillages": args.no_villages,
        "victory": args.victory,
        "tour": args.tour,
        "scenario": args.scenario,
    }
    (mods / "woikos-harness/simulation/data/woikos_harness.json").write_text(json.dumps(settings))
    if args.autopilot:
        shutil.copytree(REPO / "tools/autopilot/mod", mods / "woikos-autopilot")
        players = args.autopilot_players or list(range(1, args.players + 1))
        autopilot = {"players": players, "interval": 2000}
        (mods / "woikos-autopilot/simulation/data/woikos_autopilot.json").write_text(json.dumps(autopilot))


def build_command(args):
    cmd = [
        "stdbuf",
        "-oL",
        "pyrogenesis",
        f"-autostart=random/{args.map}",
        f"-autostart-seed={args.seed}",
        f"-autostart-aiseed={args.seed}",
        f"-autostart-size={args.size}",
        f"-autostart-players={args.players}",
        "-autostart-biome=generic/temperate",
        "-autostart-victory=endless",
        "-mod=public",
        "-mod=woikos",
        "-mod=woikos-harness",
    ]
    if args.autopilot:
        cmd.append("-mod=woikos-autopilot")
    for player in range(1, args.players + 1):
        cmd.append(f"-autostart-civ={player}:lbk")
    if args.visual:
        # Sound stays on (muted): the session GUI assumes music exists.
        if args.reveal:
            cmd.append("-autostart-visibility=revealed")
        cmd += [
            "-autostart-player=1",
            "-conf=sound.mastergain:0",
            "-conf=windowed:true",
            "-xres=1600",
            "-yres=900",
            f"-autostart-speed={args.speed}",
        ]
    else:
        cmd += ["-autostart-nonvisual", "-autostart-player=-1", "-autostart-disable-replay"]
    return cmd


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--map", default="woikos_loess_valley")
    parser.add_argument("--years", type=float, default=20, help="game years before the harness ends the game")
    parser.add_argument("--report-every", type=float, default=5, help="game years between two reports")
    parser.add_argument("--players", type=int, default=1)
    parser.add_argument("--victory", action="store_true", help="play with the population victory condition")
    parser.add_argument("--scenario", choices=["raid"], help="test scenario played by the harness")
    parser.add_argument(
        "--no-villages", action="store_true", help="remove the players' entities: the ecosystem runs alone"
    )
    parser.add_argument("--autopilot", action="store_true", help="players are run by the autopilot (tools/autopilot)")
    parser.add_argument("--autopilot-players", type=int, nargs="+", help="only these players are run by the autopilot")
    parser.add_argument("--size", type=int, default=256)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--visual", action="store_true")
    parser.add_argument("--speed", type=float, default=1, help="visual: game speed (0 A.D. caps it at 2 for a player)")
    parser.add_argument("--reveal", action="store_true", help="visual: the whole map is revealed")
    parser.add_argument(
        "--tour", type=float, default=0, help="visual: select one entity of each kind in turn, this many seconds each"
    )
    parser.add_argument("--timeout", type=float, default=3600)
    parser.add_argument("--out", type=Path, help="output directory (default: scratch)")
    parser.add_argument("--quiet", action="store_true", help="print only the final summary")
    parser.add_argument("--verbose", action="store_true", help="also print the autopilot's decisions")
    args = parser.parse_args()

    tag = f"{args.map}-p{args.players}-s{args.size}-seed{args.seed}" + ("-eco" if args.no_villages else "")
    home = SCRATCH / tag
    out = args.out or home / "out"
    prepare_home(home, args)
    out.mkdir(parents=True, exist_ok=True)
    report = (out / "report.jsonl").open("w")
    log = (out / "stdout.log").open("w", buffering=1)

    started = time.monotonic()
    turns = 0
    with subprocess.Popen(
        build_command(args),
        env=isolated_env(home),
        cwd=home,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    ) as proc:
        assert proc.stdout is not None
        for line in proc.stdout:
            if line.startswith("Turn "):
                turns += 1
                continue
            log.write(line)
            if line.startswith("[TOUR] ") or line.startswith("[WOIKOS-RAID] "):
                print(line.rstrip(), flush=True)
            if line.startswith("[AUTOPILOT] ") and args.verbose:
                print(line.rstrip(), flush=True)
            if line.startswith("[WOIKOS] "):
                report.write(line[len("[WOIKOS] ") :])
                report.flush()
                if not args.quiet:
                    print(summarise(json.loads(line[len("[WOIKOS] ") :])), flush=True)
            if time.monotonic() - started > args.timeout:
                proc.kill()
                print("run: timeout", file=sys.stderr)
                break
    elapsed = time.monotonic() - started

    errors = []
    interesting = home / ".local/state/0ad/log/interestinglog.html"
    if interesting.exists():
        text = interesting.read_text(errors="replace")
        entries = re.findall(r"(?:ERROR|WARNING)[^\n]*(?:\n(?!<p)[^\n]*)*", text)
        errors = [re.sub(r"<[^>]+>", "", entry).strip() for entry in entries]
    print(
        f"run: {turns} turns in {elapsed:.0f}s ({turns / max(elapsed, 1e-9):.0f} turns/s), exit {proc.returncode}, "
        f"{len(errors)} errors/warnings, report {out / 'report.jsonl'}"
    )
    for error in errors[:40]:
        print("  " + error[:600])
    return 1 if errors or proc.returncode not in (0, None) else 0


def summarise(state):
    """One line per report: year, climate, ecosystem and villages."""
    parts = [f"year {state['year']:5.1f}", state.get("climate") or ""]
    census = state.get("census") or {}
    plants = census.get("plants", {})
    by_species = {}
    for key, count in plants.items():
        species = key.split("/")[0]
        by_species[species] = by_species.get(species, 0) + count
    parts.append("plants " + " ".join(f"{k}={v}" for k, v in sorted(by_species.items())))
    parts.append("animals " + " ".join(f"{k}={v}" for k, v in sorted(census.get("animals", {}).items())))
    for village in state.get("villages", []):
        stages = village["stages"]
        parts.append(
            f"P{village['player']}: pop {village['population']} "
            f"({stages['child']}c {stages['adolescent']}y {stages['adult']}a {stages['elder']}e) "
            f"room {village['room']} food {village['food']:.0f} ratio {village['foodRatio']:.2f}"
        )
    return " | ".join(parts)


if __name__ == "__main__":
    sys.exit(main())
