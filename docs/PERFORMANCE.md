# Performance budget

How many living things the engine can afford, measured before designing the
ecosystem around them. Rerun with `tools/bench/run.py` after an engine upgrade
or a change to animal behaviour.

Machine: AMD Ryzen 7 255 with Radeon 780M integrated graphics (laptop),
0 A.D. 0.28.0, 12/12/2026.

## Simulation cost (headless)

Map of 384 × 384 tiles (1.5 km a side), 2 in-game minutes per probe, no
player units. Milliseconds of wall time per simulation turn (one turn
simulates 200 ms of game time), mean over the steady part.

| Animals | Vanilla roaming, no trees | Vanilla roaming, 5000 trees | Always moving, no trees | Always moving, 5000 trees |
|---:|---:|---:|---:|---:|
| 0 | 0.1 | 0.2 | — | — |
| 500 | 1.3 | 1.5 | 3.9 | 5.6 |
| 1000 | 2.9 | 3.3 | 8.5 | 10.7 |
| 2000 | 6.5 | 6.3 | 18.9 | 21.9 |
| 4000 | 13.0 | 12.8 | 42.0 | 47.3 |

- *Vanilla roaming* is 0 A.D.'s red deer: it walks 2–8 s, then grazes
  15–60 s, so it moves about 15 % of the time.
- *Always moving* (`bench/deer_drift`) walks 20–30 s between pauses of
  0.2–0.5 s: the upper bound of a herd that drifts all the time.
- Cost grows linearly: about **3 µs per roaming animal** and **10–11 µs per
  moving animal** per turn. Static trees cost almost nothing to simulate.

## Frame rate (visual)

Same map, game window 1600 × 900, frame cap and vsync lifted, camera at the
default height over the centre of the map, 30 s of samples after an 8 s
warm-up. Animals always moving.

| Animals | No trees | 8000 trees |
|---:|---:|---:|
| 0 | 1378 fps | 396 fps |
| 2000 | 89 fps | 247 fps (5th percentile 139) |
| 4000 | 334 fps (5th percentile 179) | 140 fps (5th percentile 95) |

The visual numbers are noisy: they depend on what happens to be in view, and
the frame that runs a simulation turn is slower than the others. They show
the order of magnitude, not a curve.

## What it means for the design

- **Animals are cheap.** Real densities of the period (red and roe deer,
  boar, a few aurochs and wolves) give about 50–100 large animals on a map
  this size; even ten times that, with every animal always on the move, costs
  under 10 ms a turn on a laptop.
- The ecosystem can therefore afford rich behaviour (herds, fleeing,
  predators that really chase their prey) for **up to about 1500 moving
  animals**, which keeps the simulation under ~20 ms a turn and leaves room
  for players, their AI and the rendering. Beyond that, behaviour should be
  simplified (longer pauses) before counts are capped.
- **Trees are free to simulate**; their cost is in rendering (≈ 400 fps with
  8000 trees in this test) and in yearly bookkeeping scripts, which must be
  spread over many turns rather than run in one.

## Seeding cost (prototype, December 2026)

Settling a year costs little per tree, but every seed that takes is a new
entity, and creating entities is expensive (about a millisecond each,
obstruction check included). Headless runs on a normal map (384), first ten
years, no villages:

| Seeding | Turns/s |
|---|---|
| no seeding at all | 94 |
| 14 m / 2 plants, 0.5 seeds a year | 81 |
| 12 m / 4 plants, 0.15-0.3 seeds a year (kept) | ~55 |
| 10 m / 4 plants, 0.5 seeds a year | 30 |

The kept setting fills the gaps the map generator leaves during the first
decades (hundreds of saplings a year), then settles to a few dozen a year.
Generating the map at the forest's equilibrium density would remove the
start-up cost.

## Memory: 0 A.D.'s modifier cache (prototype, December 2026)

A two-village game on a large map (512) ran out of script memory around its
85th year (`JavaScript error: out of memory`, 3 turns/s before the end; the
simulation's script heap is capped at 384 MB). With the number of entities
steady, the process kept growing by about 6 MB a game year.

Cause: 0 A.D.'s `ModifiersManager` caches every modified value per property
and per entity and never drops the entries of destroyed entities. Vanilla
games destroy few entities; Woikos destroys thousands a year (saplings, trees
changing stage, seeds that do not take). `WoikosPatchModifiersManager.js`
drops a destroyed entity's entries. Measured on a normal map (320), no
villages, 30 years: cache entries 310k -> 642k without the fix (growing with
every entity ever created), 227k -> 314k with it (about 20 per live entity,
following the entity count). The harness reports these numbers each year
(`engine` in report.jsonl). The same bug is worth reporting to 0 A.D.

What remains is proportional to the live entities: a large map with 40,000
trees carries about 800,000 cached values. Generating fewer, larger tree
entities is the lever if large maps need more headroom.

## Long two-village game (large map, 200 years)

With the fix, two autopilot villages on a large map (512) played 200 years
headless at 25 turns/s with no error: about 42,000-48,000 entities. Two
things grew with time and are now handled or bounded:

- **Fog-of-war mirages**: 0 A.D. keeps a ghost of every entity that changes
  or dies out of a player's sight until the player looks again. Trees change
  all the time: 1,800 ghosts at year 40, 7,400 at year 200. Woikos plants no
  longer use fogging (`template_woikos_plant.xml`): explored forest shows its
  current state. Same game on a normal map at year 40: 1,177 -> 207 mirages.
- **Modifier cache**: about 30-60 cached values per live entity, growing
  slowly as more properties get queried over an entity's life; bounded by
  the number of properties.
