# Woikos — Game Design

Woikos is a real-time strategy game set in the European Neolithic, built as a
mod of [0 A.D.](https://play0ad.com) (Pyrogenesis engine). Its name comes from
the reconstructed Proto-Indo-European *wóykos*, "house, village, clan": a word
known only through the languages that descend from it, like the people the
game is about.

This document describes the game Woikos aims to be: its premise, its rules and
the reasons behind them. Values given as numbers are starting points to be
tuned by play-testing.

## Premise: the scale of an RTS is the scale of a Neolithic village

Classic historical RTS games (Age of Empires II, 0 A.D.) let a player embody
an empire — Byzantines, Romans, Han — with a few dozen buildings, a few
hundred units and a map that can be crossed in a minute. Nothing about that is
the scale of an empire. It is, almost exactly, the scale of a Neolithic
community:

- **Population.** An early farming village in central Europe (Linear Pottery
  culture, c. 5500–5000 BC) had roughly 5 to 10 longhouses and 50 to 200
  people.
- **Work.** Villagers who fell trees, gather berries, herd cattle and quarry
  stone are what Neolithic people did. There were no professional armies: the
  people who farmed were the people who fought.
- **War.** Battles in an RTS look like raids: a few dozen units, a few dozen
  dead at most. Neolithic violence was raids: surprise attacks on a village,
  killings, captives taken (Talheim, Schöneck-Kilianstädten, Herxheim).
- **Map.** A large 0 A.D. map is about 2 × 2 km (512 tiles of 4 m): the
  territory a village exploits, not an empire that takes months to cross.

Woikos keeps the RTS form and changes the period so that the form fits.

## Pillars

These are the general directions of the game, not strict rules: exceptions
are welcome where they make the game better.

1. **The scale is real.** Population, buildings, distances and fights stay
   within what a Neolithic community could be.
2. **The game is about managing people.** The player's attention goes mostly
   to units, and the depth of the game comes from them: who they are
   (experience, age, sex), what they can do and how the player uses them.
   Units should be rich. Supporting systems (tool wear, ecosystem, water,
   building decay, food distribution) tend to run by themselves so that they
   do not compete with the units for the player's attention.
3. **A living, slow game about resources.** The game is closer to a simulation
   of villages competing for one territory than to a fast competitive RTS.
   The best long-term management of resources wins, not eradication of the
   enemy. Chance plays a part: climate phases and disasters.
4. **Educational by fidelity, never by text.** A player should come away with
   a fair idea of how these cultures lived: what they looked like, what they
   did all day, what they needed and what they feared. This comes from the
   look of units and buildings (as faithful as 0 A.D.'s), from the activities
   units perform and from the way the game plays, rather than from an
   encyclopedia or walls of text.
5. **Broadly correct, not pedantic.** Gameplay comes before detailed accuracy.
   Where the evidence is thin, a reasonable hypothesis is acceptable; the game
   does not restrict itself to what is known for certain.

## Setting and story

Each game starts with **about five people**: survivors of a community struck by
disaster or attack, who flee into an unknown territory and found a new
village there.

This premise matches how farming actually spread across Europe: by small
groups that split from their village and settled further on, generation after
generation (the "pioneer front"), carrying a whole package with them — cereals
(emmer, einkorn), sheep, goats and cattle, pottery, polished stone axes, the
know-how to build a longhouse. The ancestors of the first central European
farmers came from Anatolia; the first Linear Pottery groups set out from what
is now western Hungary.

It also solves the technology problem. The founders **already know** every
technique of their culture. "Researching" a technology means having grown
enough to put it to use: a longhouse needs large oak posts, pottery needs
clay, a kiln and fuel. Some techniques need materials the map lacks, which can
only be obtained by trade. Nothing is invented in minutes that took
millennia.

### Time

A game covers about **ten generations** of the village. One year lasts about
40 seconds, a generation about 17 minutes, a three-hour game about ten
generations.

There are **no seasons**: at that speed a year passes too fast for sowing and
harvest to be played. Instead the game has **climate phases** lasting several
years: dry, wet, cold, mild. This is also closer to what pollen and ice cores
record (the cold spells of the 6th millennium BC, around 5700 and 5200 BC,
are candidates for the founders' flight; the better-known 8.2 ka event ended
some six centuries before the Linear Pottery culture began).

### Maps and cultures

Maps represent Neolithic environments (loess valleys, Mediterranean coasts,
lake shores, uplands). Cultures are archaeological cultures — named, as
archaeologists name them, after their pottery. Maps and cultures are chosen
independently: a player may set Linear Pottery farmers on a Mediterranean
coast. They will struggle without loess soils and with cattle unsuited to
scrubland, and the player learns by playing why each culture lived where it
did. A future campaign may pair each culture with its own environment.

Several players may play the same culture: a culture was made of many tribes.

**Hunter-gatherers are part of the map**, not a playable culture (see
[Hunter-gatherers](#hunter-gatherers)).

## Victory

A player wins by **holding a target population for a set time** (for instance
one climate phase).

The target is set so that **a fair share of the map cannot sustain it**, even
perfectly managed. With N players, the target requires about k/N of the map's
sustainable carrying capacity, with k > 1 (k ≈ 1.5: three quarters of the map
with two players, 15 % with ten). Each player must therefore exploit land the
others also need, and conflict follows from the economy rather than from a
rule.

- The target is **derived from the map's carrying capacity**, so it suits
  any generated map.
- It is measured against **sustainable** capacity (see
  [Carrying capacity](#carrying-capacity)), and the population must be
  **held**: a player who strips forests and game for a short peak collapses
  before the timer ends. Holding also gives opponents a window to react, and
  a dry or cold phase punishes a player who aims too close to the limit.
- If players choose not to compete and stay in their corner, nobody reaches
  the target. That is their choice, as in any RTS.

The expected arc: each player expands at home, contact comes when both reach
about half the map, then the contested land decides the game. Maps place the
richest resources — the best loess soils along rivers — between players.

## Population

### Births

Units are not trained: **people are born**. The birth rate of a village
depends on:

- the number of fertile women — the main limit on growth;
- the birth interval of the way of life: about 4 years for mobile
  hunter-gatherers, 2–3 years for sedentary farmers (the Neolithic demographic
  transition — the real reason farmers outnumbered hunter-gatherers);
- food available per person;
- housing: a house shelters one household, and births need room.

### Ages

Ages are states the player sees, not things to manage:

| Stage | Controllable | Role |
|---|---|---|
| **Child** | No | Wanders around the village, eats, can be captured by enemies who come close. Grows into an adolescent. |
| **Adolescent** | Yes | Weaker, not yet fertile, but learns faster: training one is an investment. |
| **Adult** | Yes | Full strength and output. |
| **Elder** | Yes | Weaker and slower; speeds up the learning of people who work next to them. |

People **die of old age**. With high child mortality, life expectancy at birth
was about 20–30 years, but adults commonly reached 40, 50 or more. A discreet
warning ("X is getting old") precedes death so a skilled unit does not die
unannounced in the middle of a task. Child mortality, from disease and
shortage, is the main natural regulator of population.

### Food

Every person eats each year. When food runs short:

1. fewer children are born;
2. under real famine, people starve, in a **fixed order** applied by the game
   (the weakest — young children and elders — first).

Work output stays intact until the shortage is severe, so that famine does
not spiral (less food → less work → less food) faster than a player can
react.

### Sex

Women and men can do every activity. Men are somewhat stronger and have more
endurance in combat; the difference is moderate. The decisive difference is
demographic: women limit growth, so sending them to fight or far from the
village is a risk the player weighs. The historical division of labour should
emerge from that choice, not from a rule.

## Units and roles

Every unit is controlled individually, with limited autonomy (as in 0 A.D.:
gathering, returning resources, fighting back). Left alone, a unit does
little.

**Everyone can do everything; experience specialises.** Each activity —
felling, hunting, farming, herding, building, knapping — has its own
experience. Practice makes a unit better at it. Choosing whom to specialise is
a real decision, and losing a unit costs what it knew: sending the village's
best flint knapper on a raid is a gamble.

**Combat roles are chosen from a menu on the unit**: unarmed, bow, axe or
adze. Experience from the related activity applies: a good hunter is a good
archer, a good woodcutter handles the axe well.

How labour is divided may differ between cultures, kept within what is
plausible.

## Resources

| Resource | Sources | Uses |
|---|---|---|
| **Food** | fields, herds, hunting, gathering, fishing | eating, births |
| **Wood** | forest | houses (large oak posts), fuel (cooking, pottery) |
| **Stone** | flint outcrops and mines, hard-rock sources | tools and weapons (consumed by work), construction |
| **Clay** | river banks, clay pits | pottery (storage, trade goods), daub for walls |
| **Prestige goods** | trade only (*Spondylus* shell, alpine-jade axe blades, obsidian) | trade, marriages, monuments |

**Food is a single resource** whose sources differ in how well they keep:
grain stores, meat spoils quickly, and a herd is a larder on legs — slaughtered
when needed, but liable to be driven off by raiders. Diversity protects
against climate phases without making the player manage several foods.

**Stone** covers flint and the hard rocks used for polished blades (the
Linear Pottery adzes were amphibolite from Bohemia, hundreds of kilometres
away). It is **consumed automatically according to the time spent on each
activity**, as tools wear out. The player only sees that some work costs more
stone than other work:

| Activity | Tool | Wear |
|---|---|---|
| Felling trees | polished axe or adze | high |
| Hunting | flint arrowheads (lost, broken) | high |
| Building | adze, knives | medium |
| Harvesting | sickle with flint blades | medium |
| Butchering a carcass | blade, scraper | low |
| Gathering, herding | — | none |

Without stone, work slows down sharply (makeshift wood and bone tools), and
arrows fall back on fire-hardened wood, bone or antler points, which hit
less hard.

**Water** is not gathered or stored. It is a placement constraint: a house
must be within reach of water (river, spring, well), or it has no births. In
dry phases small streams and weak springs dry up, and settlements that relied
on them suffer; villages on a large river hold. A **well** makes a site
independent of streams and resists drought (timber-lined wells such as
Erkelenz-Kückhoven are among the oldest known wooden structures).

## Environment

Neolithic communities depended on their environment far more than we do, with
much less control over it. The ecosystem is therefore one of the hearts of
the game: it lives, it regenerates — slowly, not enough to feed a large
population easily — and it reacts to what the players do. Growing requires
spreading out.

The ecosystem is made of visible things that live, reproduce and die, not of
abstract map cells. The landscape shows the players' choices: a forest
reclaims an abandoned clearing tree by tree, a hunted-out valley empties and
slowly fills again from its neighbours.

### Trees

- **Life cycle:** sapling → young tree → mature tree → death of old age.
  Harvestable wood grows with age, and only mature trees give the large posts
  a longhouse needs.
- **Seeding:** now and then a mature tree sprouts a sapling nearby, on free
  ground (not on a field, a path or a building). Forests spread this way.
- **Limits:** a sapling does not take where the trees around are already too
  dense (light), which caps the density of a forest without a global cap;
  deer and livestock browse saplings, which keeps clearings open where
  herbivores graze — hunting out the deer lets the forest advance; and
  players clear land.
- **Species,** possibly: oak (slow, large timber), hazel (fast, nuts, rods
  for wattle), lime. A single species is enough to start.

### Animals

- **Abundant wildlife** — red deer, roe deer, wild boar, aurochs, wolves,
  bears — that lives and **reproduces up to a maximum density per area**,
  depending on the habitat (deer at forest edges and in clearings, boar in
  the forest, aurochs on open land). Overhunting empties an area, which
  refills slowly from neighbouring ones.
- **Predators:** wolves eat deer and multiply when prey is plentiful, which
  gives predator–prey cycles without scripting them; when game runs short
  they turn to unguarded livestock.
- **Behaviour:** animals flee humans, avoid villages and move in herds. It
  stays simple, and is simplified further if the number of moving animals
  costs too much performance.

Food for animals (grass, browse) may later be modelled as a hidden forage
value per area that regrows by itself; for now, the density cap stands in
for it.

### Fields and climate

- **Fields** of Linear Pottery farmers are small permanent gardens kept
  fertile with **manure** (stable-isotope studies of charred cereals), not
  shifting slash-and-burn plots. Without livestock, fertility declines.
  Slash-and-burn may belong to other cultures. An abandoned field is
  reclaimed by seeding trees.
- **Climate phases** change the rates: a dry phase slows regrowth, breeding
  and harvests; a wet phase favours forest.

### Non-renewable resources

Stone and clay do not regenerate. Deposits are generous and Neolithic
consumption was low, so they do not run out over a game: stone is scarce by
its quality and location — good hard rock comes from trade — rather than by
exhaustion.

### Carrying capacity

Because the ecosystem's equilibrium emerges from its dynamics, a map's
carrying capacity cannot be read from what the generator places. It is
estimated by running the ecosystem alone, without players, until it settles;
the victory target is derived from that estimate.

## Buildings

Buildings generally answer a constraint of the economy rather than a step in
a technology tree.

| Building | Constraint it answers |
|---|---|
| **Longhouse** (or round hut, pile dwelling, by culture) | one household: room for births; drop-off point |
| **Granary, storage pits** | keeping food through dry phases — and a target for raids |
| **Pen** | protecting livestock from wolves and thieves; collecting manure |
| **Field** | cereals, with fertility to maintain |
| **Knapping floor, pottery kiln** | faster learning and production of tools and pots |
| **Well** | surviving droughts |
| **Palisade, ditch** | slowing and exposing raiders |
| **Monuments** (long barrows, dolmens, circular enclosures such as Goseck) | the culture of the community (see [Open questions](#open-questions)) |

**Buildings age.** A Linear Pottery longhouse stood for about one generation
before its posts rotted. The game warns when a house needs rebuilding, and
the player assigns people to it. Rebuilding demands a steady supply of large
timber, which weighs on the forest and makes a large village costly to
maintain.

**Villages grow by fission.** Past a certain size, expansion means founding
hamlets further away, which is how farmers historically expanded and how a
player reaches the land needed for victory.

## Trade

Trade with distant tribes happens **off the map**. Trading posts stand at the
map edge; a unit sent there leaves the map, stays away for a while and comes
back with goods. Neolithic goods mostly travelled from hand to hand: what the
unit brings back from the neighbours beyond the edge may come from much
further away.

- Each exit leads to different partners: one to the mountains (hard stone for
  axes), one to the south (shell), another to salt or obsidian. Each map has
  its own trade geography, and an exit near an opponent becomes worth
  fighting for.
- Trade is an exchange: surplus food, local stone, pottery, prestige goods.
- The outcome varies: travel time and returns change, and climate phases
  affect the partners too.
- Units wear a path into the ground by use, and loaded traders coming home
  along it are an obvious place for an ambush.
- **Marriages through the trading post.** A bride can be obtained for goods.
  Isotope studies show that women in Linear Pottery villages often came from
  elsewhere. Marriage is the peaceful counterpart of the raid: two strategies
  for the same demographic limit.

## Conflict

War is raiding: surprise a village, take what matters, leave before the
defence gathers.

- **Targets.** Women above all, since they limit growth; children who stray
  close to the raiders; stores; livestock (the herd follows the raiders);
  houses and granaries set on fire.
- **Capture is worth more than killing.** Victory is counted in population:
  killing weakens the enemy, capturing also strengthens the raider.
- **Fights are to the death.** There are no formations, no morale and no
  contagious rout — that belongs to pitched battles between city-states, not
  to raids. Once a fight starts, units fight until they die or the player
  pulls them out. Damage keeps an Age of Empires II pace: real, but not
  instant.
- **Weapons:** bow (the main weapon), polished adze and axe (most Talheim
  skulls bear adze wounds), clubs. No armour, no cavalry (the horse comes at
  the very end of the period), no metal, no siege engines: fire takes their
  place.
- **Defence:** palisades and ditches, which appear at the end of the Linear
  Pottery culture.
- Non-combatants (children, unarmed adults) flee from enemies on their own.

A well-placed raid must hurt without deciding the game alone.

### Hunter-gatherers

Mesolithic hunter-gatherers are part of the map, like native settlements in
Age of Empires III or neutral camps in Northgard. Players can trade with them,
learn from them (where game or good flint is), fight them or integrate them
through marriage — the most likely outcome according to ancient DNA, which
shows hunter-gatherer ancestry rising again among Middle Neolithic farmers and
the two populations living side by side for centuries (Blätterhöhle).

They need a large, sparsely used territory where farmers need a small,
intensively used one: farmers won by numbers, not by arms.

## The snowball

The main design risk: in most RTS games the leader gets more of everything
and wins more easily, which makes the game one-dimensional. In Woikos, a
larger population should be harder to run. Candidate brakes, to be measured
rather than assumed:

- **Hamlets are exposed.** Expanding means scattered settlements, more
  borders and more targets; the raider chooses where to strike, the defender
  must be everywhere.
- **Children are a burden.** Fast growth produces children who eat but do not
  work or fight for years: a booming village is briefly fragile.
- **Upkeep.** Houses must be rebuilt every generation; a larger village needs
  more timber.
- **Climate margin.** The leader lives closer to its carrying capacity, and a
  dry phase hits it harder.
- **Hunter-gatherers react.** They may turn hostile to the player who takes
  most of their forest and game, and trade with the other.
- **Holding the target** gives every opponent a guaranteed window to strike.

The effect of these brakes is measured with AI-versus-AI games: for instance,
how often the leader at mid-game ends up winning.

## Cultures

The first playable culture is the **Linear Pottery culture** (LBK, central
Europe, c. 5500–5000 BC): the best documented, and enough on its own to carry
every mechanic above. Hunter-gatherers are present on its maps.

The next culture is the **Cardial** (western Mediterranean, c. 5800 BC), which
plays differently:

| | Linear Pottery | Cardial |
|---|---|---|
| Environment | loess valleys, oak and lime forest | Mediterranean coasts, scrub, caves and rock shelters |
| Housing | large longhouses: much room, much timber | small huts: cheap, less room |
| Livestock | cattle (manure, meat) | sheep and goats (content with poor land) |
| Food beyond fields | intensive cereal gardens | fishing and shellfish |
| Trade | amphibolite adzes, *Spondylus* | obsidian, shell, by sea |
| Character | sedentary, dense, vulnerable to timber shortage | more mobile, spread out, less storage |

Later Europe: Neolithic Britain (colonists crossing with cattle, causewayed
enclosures, megaliths), alpine lake dwellings (Cortaillod, Pfyn), the
Villeneuve-Saint-Germain culture where the Danubian and Mediterranean streams
met. Beyond Europe, as expansions: Lapita seafarers colonising empty islands,
rice farmers moving into Southeast Asia, Saharan herders of the Green Sahara.
Herders are a third way of life besides farmers and hunter-gatherers.

Cultures may also differ in social organisation (patrilocal for the Linear Pottery culture, as strontium isotopes in its
cemeteries suggest, and patrilineal in later lineages such as Gurgy; possible
matrilineal communities are reported elsewhere).

## Technical approach

Woikos is a mod of 0 A.D. 0.28 (Pyrogenesis). 0 A.D. is open source and
moddable, and its art direction — historically faithful units and buildings —
is the model for Woikos. Spring/Recoil is faster but built for vehicles and
robots. A fork of the engine remains possible later.

0 A.D. mods layer over the base game by default, while Woikos replaces almost
everything. All gameplay code (simulation components, unit AI, AI players,
GUI) lives in the base `public` mod; only the engine and interface core live
in `mod`.

Existing engine features to build on:

- `ResourceSupply` growth (used by berries and fish) for regrowing resources;
- promotion (one entity becoming another, keeping health and experience) for
  growing up, ageing and changing combat role;
- `Capturable`, today for buildings only, as a base for capturing people;
- garrisoning, for houses as refuges and trading posts as off-map journeys;
- fauna roaming, for wandering children;
- the existing European fauna (deer, boar, wolf, bear, rabbit, cattle, goats,
  horses); the aurochs is missing.

New systems — demography (eating, births, ageing, deaths) and the ecosystem
(tree growth and seeding, animal breeding) — are simulation components
ticked once per game year or so. They use
the simulation's random generator only, so that multiplayer games stay in
sync.

Art follows 0 A.D.'s structure: units are assemblies (body, head, textures,
props) over shared skeletons and animations, so a Neolithic look is mostly
textures and props (hide and linen clothing, polished axes, flint sickles,
bows). Geometrically simple buildings (longhouses, granaries, palisades) are
modelled by Blender Python scripts.

The AI opponent is written for Woikos's own rules; 0 A.D.'s Petra does not
understand births, ageing or climate.

## Deferred ideas

Ideas kept for later versions, once the core has been play-tested:

- **Hand-managed tools.** Visible tools that wear out and must be made would
  fix units conjuring tools out of nothing, but add too much management while
  units already carry experience, age, sex and food. Revisit if unit
  management proves light enough.
- **Anti-raid measures:** captives escorted one at a time and slowly,
  non-combatants sheltering in houses on alarm, dogs as sentries, travel
  distance.
- **Player-chosen rationing** in famine, instead of the fixed order.
- **Irrigation**, mainly for a Near Eastern expansion (Samarra, c. 6000 BC).
- **Salt** as a resource.

## Open questions

- **Cohesion and monuments.** A village beyond about 150–200 people tends to
  split. Monuments, feasts and enclosures could hold a growing community
  together — giving culture a gameplay function and pushing players to
  reproduce the cultural practices of the period. Not yet designed.
- The values of k and of the holding time.
- How labour division differs between cultures.
- Damage values that make raids hurt without deciding the game.

## Prototype decisions (to review)

Choices made while building the first prototype (December 2026) that this
document did not settle, each with its reason. They are proposals: any of
them can be revisited. Sources for the numbers are in
[RESEARCH.md](RESEARCH.md); tunable values live in
`mod/simulation/data/woikos/*.json`.

### Scope and technique

- **A mod that depends on 0 A.D.'s `public` mod**, overriding what it must
  (civilisations, resources, templates) rather than a fork of everything:
  the fastest way to a playable prototype, and nothing prevents a full
  replacement later. 0 A.D.'s civilisations are hidden from the game setup.
- **0 A.D. assets as stand-ins** where Woikos has none yet (trees, animals,
  icons). People are 0 A.D.'s citizens re-dressed (linen, hide, fur, stone
  tools) so that every animation keeps working; the longhouse, granary, pen,
  palisade and the three camps are Blender-made (see [ART.md](ART.md)).
- **One entity per stage**: a plant's stage (sapling, young, mature, dead)
  and a person's sex, life stage and weapon are template layers; changing
  stage replaces the entity, as 0 A.D.'s promotion does. Templates stay plain
  data, and 0 A.D.'s components (health, gathering, attack) apply unchanged.
- **Yearly systems run in slices**: a calendar cuts each 40 s year into 40
  slices and settles in each slice the entities whose id falls in it, so no
  single turn carries a whole year of work.
- **Test tooling in the repository**: `tools/run.py` runs games headless and
  prints the state of the world as it goes; `tools/autopilot` is a scripted
  player used to measure the economy. It is not the game's AI, which remains
  to be written for Woikos's rules.

### Resources

- **Timber is a resource of its own**, split from wood: only mature oaks give
  it, and longhouses need it. Wood (young trees, dead wood, hazel rods) covers
  wattle, fences and fuel. Reason: the design wants large posts to weigh on
  the forest; with a single wood resource any tree would do.
- **Clay takes metal's slot** (0 A.D. has four resource slots in places);
  Woikos has no metal. Prestige goods are not in the prototype.
- **Stone tools wear automatically**: each activity consumes stone per second
  of work (felling and hunting most); without stone, work slows to 55 % and
  arrows hit less hard.
- **Food has a storage capacity**: the founders' camp, longhouses and
  granaries keep some food; food beyond it spoils at 40 % a year. Reason: a
  simple stand-in for 'grain stores, meat spoils' that gives granaries a role.

### People

- **Seven founders**: three women, two men, an adolescent girl and boy (a
  household and a half), with three cattle and two sheep, 350 food, 80 stone,
  a little wood. Reason: with five founders (two women) the autopilot's
  villages stagnated at five to eight people for decades and often died out:
  births hang on so few women that chance decides everything. The research
  brief's sustained growth of about 1.5 % a year still needs ten generations
  to reach a large village.
- **The founders' camp**: hide shelters that house ten people and receive
  resources, and rot after about fifteen years. Reason: without any building
  the founders had nowhere to drop resources, and a longhouse costs too much
  to be the first building; the camp also sets an early goal (build a
  longhouse before it falls apart).
- **Work camps**: cheap lean-tos that receive resources far from home and rot
  in a few years.
- **Food per year**: child 12, adolescent 20, adult 25, elder 20; a farmer
  brings in about 90-150 food a year depending on skill, fertility and the
  walk to the stores, so one farmer feeds four to five people. Reason: the
  autopilot showed that at two to three people per farmer the founders starve
  within two generations whatever the allocation. This is a gameplay value:
  the game's compressed year has no measured equivalent.
- **Adolescence starts at 10**: children in farming societies take on real
  work from about that age (a general ethnographic observation, not an LBK
  measurement), and it lets a young village recover from a bad decade.
- **Births**: a fertile woman (16-40) gives birth with probability 1/3.2 a
  year (a completed fertility of about 7.5, Galeta & Bruzek's estimate for
  the LBK), scaled down when last year's food ratio was short, and only
  while the village has room in houses with water.
- **Deaths**: yearly mortality by age band from the research brief's life
  table (24 % in the first year, 4 % a year to 5, about 1.2 % to 16, 1.6-1.9 %
  for adults, 3.8 % past 45) plus old age, drawn when someone becomes an
  elder (at 45) and announced two years ahead. Together they give a growth
  of about 2 % a year in good times. Reason: with lower mortality and a birth
  every 2.5 years the autopilot's villages grew 4-5 % a year (7 to 230 people
  in 80 years), far beyond the 1-2 % measured on LBK cemeteries.

- **Famine** kills in a fixed order when the year's food ratio falls under
  75 %: youngest children, then elders, then the others. Work output is never
  reduced by hunger, as the design asks.
- **Experience**: each activity has a skill in [0, 1] that grows with
  practice, faster for adolescents and next to an elder; output goes from
  0.7x (novice) to 1.5x (master). Founders start with random skills.
- **Names** are invented from syllables (no Proto-Indo-European pretension):
  a recognisable name helps the player care about a person.
- **Children** are vanilla citizens scaled to about 1.07 m (see ART.md); they
  only walk, idle and die, since children do not work in the prototype.

- **Raiders can seize people**: an unarmed person or a child can be captured
  (0 A.D.'s capture attack, here called 'seize') and then belongs to the
  captor's village; people holding a weapon cannot be seized, only killed.
  Reason: the research brief (Talheim, Schöneck-Kilianstädten, Asparn) shows
  massacres with young women missing, read as abductions; capture gives a
  raid a goal other than killing and makes guarding the village matter.
- **Armed people defend themselves** (defensive stance), the unarmed flee.

### Buildings

- **Longhouse**: room for 10, receives every resource, roots the territory,
  needs water within 250 m (river, flowing spring or well); 150 timber, 60
  wood, 50 clay. It rots after 25 years (10 % of its hitpoints a year) and
  shelters nobody once half rotten; repairing it costs 60 % of its price in
  proportion to the damage. Reason: the research brief's house generation of
  25-30 years, and repairs are attested.
- **Fields**: 20 x 20 m gardens with a fertility that falls slowly with each
  harvest (down to 50 %) and rises with livestock kept within 45 m (manure);
  a field nobody harvests for six years is abandoned. Fields are about five
  times smaller than real household gardens (~1.5 ha) to stay in view.

### Environment

- **Trees**: oak (sapling ~10 years, young ~50, mature ~250), lime (a little
  faster) and hazel (nuts within ~5 years; it needs light). Stage durations are
  random around their mean. Post-grade oak comes after ~60 years instead of
  the research's 80-130 so that a ten-generation game sees oaks mature.
- **One tree entity stands for a clump of trees**: equilibrium forest has one
  entity per ~90 m2 (real stands: one stem per ~17 m2). Reason: performance
  and readability; the art can later use clump models.
- **Seeding** happens around mature trees (mean ~25 m, sometimes up to 150 m:
  acorns cached by jays) on free ground; crowding (at most 4 plants within
  12 m, about one per 110 m2) caps forest density without a global cap, as
  the design asks. Each mature tree drops 0.15-0.3 seeds a year: few enough
  that settling seeds stays cheap (each sapling is a new entity), enough for
  cleared land to grow back within a few decades. Over two centuries without
  villages the forest holds steady (oak and lime within 1 %).
- **Hazel needs light**: it takes only where at most one canopy tree stands
  within 6 m, so it lives on forest edges and in clearings and spreads where
  people open the forest. The research brief calls hazel a shade-tolerant
  understory shrub: it survives under the canopy but bears few nuts there,
  and the game only models nut-bearing hazel.
- **Floods kill saplings on low ground** (less than 2 m above the river, more
  in wet phases). Reason: without it the forest closed over the whole map,
  floodplain included; with it the floodplain stays a wet meadow (aurochs,
  pasture), as pollen records suggest for the Wetterau.
- **Wildlife densities are game densities**, 3-5 times those of Białowieża
  (red deer 20/km2 at best, boar 12, aurochs 4, wolves 1.5); real densities
  would leave a few deer on a whole map. Wild births follow the room left on
  the whole map, from a yearly survey of the tree cover; local crowding only
  makes herds move on. Livestock breeds with the pasture around it.
- **The map is part of a larger land**: a wild species that runs low gets a
  herd walking in from a map edge now and then. Reason: the design's 'a
  hunted-out valley refills from its neighbours', and no species dies out for
  good on a small map (wolves and bears could not live on a single map).
- **Wolves** eat about one deer each a year (real: ~50 prey) and hunt
  livestock only when no wild prey is in reach and nobody guards it.

### Hunter-gatherers

- **A band per ~3 km2**, camping deep in the forest: 6-8 people who hunt game
  around their camp and move it every 5-9 years, away from villages.
- **Attitude per village**, from hostile to friendly: every village structure
  within 300 m of the camp sours it each year, time heals it, trade and
  marriage improve it, attacking a forager worsens it a lot. A hostile band
  raids the village's livestock or people. Reason: the design's 'they may
  turn hostile to the player who takes most of their forest'.
- **Hunter-gatherers and villagers fight on sight only when the band is
  hostile** to that village. 0 A.D. makes gaia the enemy of every player, so
  without this they shot every woodcutter who came near their camp and
  villagers attacked them on sight, a war nobody chose that wiped villages
  out in the autopilot runs. Raiders strike one target, then walk home.
- **Exchanges at the camp** when someone of the village stands next to it:
  flint for grain, meat for pots; a friendly band gives a bride (an adult
  woman skilled in hunting and gathering) for a gift of food and pots, at most
  once every six years.

- **No fog-of-war ghosts for trees**: a player sees the current state of the
  forest in land they have explored, instead of the trees as they last saw
  them. Reason: performance (see PERFORMANCE.md); knowing that a distant oak
  has grown is not a secret worth the cost.

### Victory

- **Target** = 1.5 / (number of players) x 40 people/km2 x map area, at least
  20; hold it for 15 years in a row. First measurement with the autopilot
  (one village alone on a normal map of 2.4 km2, three seeds, 160 years):
  two villages grew from 7 to 140-150 people in about 120 years (2-2.5 % a
  year), then fell back to about 100 and held there; flint ran out first
  (stone stock at zero, tools worn, work slowed), then room, as longhouses
  rotted faster than they were rebuilt. That is about 40-45 people/km2
  sustained, so 40 stays. The third village never grew past nine people and
  died out around year 75 after losing its fertile women: with seven founders
  chance still decides some games. Once the autopilot also bought flint
  (7-40 deals) and brides (5-7) from the hunter-gatherers, the two growing
  villages grew more slowly early on (bride gifts cost food) and reached
  105-141 people at year 160 without the flint collapse; the third survived
  to about year 130 instead of 75 but never grew: a hamlet of ten with one
  field, one envoy and repairs to do has little margin. Small founding
  groups failing is attested too; a player can do better than the autopilot.
  Two autopilot villages on a large map (4.2 km2, target 126 each) reached
  117 and 96 people in 200 years: neither won, as intended for players who
  share the land.
- A village whose people are all dead is defeated.
