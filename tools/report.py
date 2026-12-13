#!/usr/bin/env python3
"""Summarise a report.jsonl written by tools/run.py, one line per report.

    tools/report.py PATH/report.jsonl [--villages] [--ecosystem]

Without options both are shown. Villages: year, climate, resources, people by
life stage, room, last year's events. Ecosystem: plants by species and stage,
animals by species.
"""

import argparse
import json
from pathlib import Path


def village_line(village):
    stages = village["stages"]
    resources = " ".join(f"{k}={int(v)}" for k, v in village.get("resources", {}).items())
    outcome = village.get("outcome", "active")
    status = "" if outcome == "active" else " " + outcome.upper()
    line = (
        f"P{village['player']}{status} pop {village['population']:3d} "
        f"({stages['child']}c {stages['adolescent']}y {stages['adult']}a {stages['elder']}e) "
        f"room {village['room']:3d} fed {village['foodRatio']:.2f} | {resources}"
    )
    last = village.get("lastYear")
    if last:
        events = last["events"]
        line += (
            f" | born {events['births']} died {events['deaths']} starved {events['starved']}"
            f" killed {events.get('killed', 0)} seized {events.get('seized', 0)}"
            f" spoiled {int(events['spoiled'])}"
        )
    return line


def ecosystem_line(census):
    plants = {}
    for key, count in census.get("plants", {}).items():
        species, stage = key.split("/")
        plants.setdefault(species, {})[stage] = count
    stage_order = ("sapling", "young", "mature", "dead")
    plant_text = " ".join(
        f"{species}={sum(stages.values())}({'/'.join(str(stages.get(s, 0)) for s in stage_order)})"
        for species, stages in sorted(plants.items())
    )
    animal_text = " ".join(f"{k}={v}" for k, v in sorted(census.get("animals", {}).items()))
    line = f"plants {plant_text} | animals {animal_text} | herds {census.get('herds', 0)}"
    events = census.get("lastYear")
    if events:
        line += " | " + " ".join(
            f"{event} " + ",".join(f"{k}:{v}" for k, v in sorted(counts.items()))
            for event, counts in events.items()
            if counts
        )
    return line


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("report", type=Path)
    parser.add_argument("--villages", action="store_true")
    parser.add_argument("--ecosystem", action="store_true")
    args = parser.parse_args()
    both = not args.villages and not args.ecosystem

    for line in args.report.read_text().splitlines():
        state = json.loads(line)
        head = f"{state['year']:6.1f} {state.get('climate') or '-':5s}"
        if both or args.ecosystem:
            print(f"{head} {ecosystem_line(state.get('census') or {})}")
        if both or args.villages:
            for village in state.get("villages", []):
                print(f"{head} {village_line(village)}")


if __name__ == "__main__":
    main()
