# Woikos — research brief for the prototype's default values

Linear Pottery culture (LBK), central Europe, c. 5500–5000 BC. Compiled 13 Dec 2026 for `docs/DESIGN.md`.
Philosophy: *broadly correct, not pedantic* — every number below says where it comes from and how much to trust it.

**Tags used on every claim**

| Tag | Meaning |
|---|---|
| **[S]** | read in the source cited (paper/report text actually opened) |
| **[W]** | read only in a secondary summary (Wikipedia, encyclopedia, student thesis, blog) — plausible, re-check before quoting |
| **[D]** | derived by me from sourced numbers (arithmetic shown) |
| **[M]** | from memory, **unverified** — treat as a hypothesis |
| **[G]** | a game-design suggestion, not a fact |

**Time conversions used throughout** (design doc: 1 game year = 40 s): a generation of 17 min = **25.5 game years**; 10 generations ≈ 255 years; 25 yr = 16.7 min, 50 yr = 33 min, 100 yr = 67 min, 150 yr = 100 min, 300 yr = 200 min. A 2 × 2 km map = **4 km² = 400 ha**.

---

## 0. Myths to correct, and discrepancies with the design doc

1. **"LBK longhouses housed whole clans (20–200 people, like Iroquois longhouses)."** Old idea; modern estimates are **one household of ~5–10 people** per house (§1). Biermann (2001) even argues the usual figures are too *low*, but nobody argues for clans.
2. **"Longhouses were cow barns / pit-dwellings."** 19th–20th-century readings (harvest barns, "Kurvenkomplexbauten" = the lateral pits mistaken for huts). The post-built longhouse was the dwelling; the long side-pits are the clay pits dug for wall daub and reused as rubbish/cellars (§4). A stable function is "largely ruled out" (no manure phosphate in the floor; Biermann 2001, de.wikipedia).
3. **"A house stood about one generation."** This is the *mainstream archaeological chronology* (Stehli's "house generation" of 25–30 yr), but it is a chronological convention, partly circular. Oak posts buried in soil can last far longer (≈100 yr+ experimentally; Schmidt et al. 2005; Coudart: "may easily survive over a century" with repairs). The design doc's one-generation life is defensible as a **gameplay choice**; do not present it as established fact (§4).
4. **"LBK farmers were slash-and-burn shifters"** (de.wikipedia still says ~2.5 ha of *Schwendbau* per house). Stable-isotope and weed evidence points to **small, permanent, manured garden plots** (Bogaard et al. 2013). The design doc is on the right side.
5. **"Hunter-gatherers vanished when farmers arrived."** False — but note Blätterhöhle's farmer-era layer dates to **3986–2918 cal BC** (Bollongino 2013), i.e. *Middle/Late* Neolithic, not LBK. For the LBK era itself the evidence is La Hoguette/Limburg pottery on LBK sites, and admixed individuals at the earliest LBK site Brunn 2 (12 %, 57 %, <1 % hunter-gatherer ancestry) (§6).
6. **"The 8.2 ka event (c. 6200 BC) is a candidate for the founders' flight."** It ended ~600–700 years *before* the LBK began (c. 5600/5500 BC). It may matter for the Balkan/Anatolian Neolithic; for LBK the relevant cold spells are the ~7.7 and ~7.2 ka Greenland events and the 5150–5000 BC social tipping point (§8). Suggest rewording the doc ("8.2 ka" → "the climate swings of the 6th millennium").
7. **"LBK = peaceful pioneers."** Overturned by Talheim (1983), Asparn-Schletz, Schöneck-Kilianstädten, Halberstadt, but all are **late LBK (c. 5100–4900 BC)**. Herxheim is *not* a massacre site (ritualised processing of 500+ bodies) — don't use it as a raid model (§9).
8. **"Wikipedia: Mörlener Bucht study = 18 km² with 732 people."** The study area is **72 km²** (18 km² is the surface-surveyed part; Ebersbach & Schade 2004). So the peak density is ~10 people/km², not 40.
9. **Hunter-gatherer birth interval "4 years" vs farmers "2–3"** (design doc) is right in order of magnitude: ≈3.3–3.6 yr for foragers (Pennington 2001; Gainj 43 months) [W]; the farmer shift is measured as **+2 children per woman** (Bocquet-Appel 2011) rather than directly as an interval.

---

## 1. LBK demography

### 1.1 Household and village size

| Quantity | Value | Source |
|---|---|---|
| People per house | 5–7 (nuclear family model) | Lüning 1982, cited in Biermann 2001 [S via review] |
| | 6–7 (later Modderman); 6.25 (1000 people / 160 houses, Lüning & Stehli 1989) | Biermann 2001 [S] |
| | 8–10 (2 couples + 4–6 children) | van de Velde 1979, in Biermann 2001 [S] |
| | 7–10, mean 8.5 | Schiesberg 2007, in Broich diss. Köln [W] |
| | 8–10 vs 5–7 across the whole LBK territory | Dubouloz 2008 (ResearchGate summary) [W] |
| Settlement size | 3–8 houses typical | Coudart/Hachem, EXARC 2013 [S] |
| | "rarely more than a dozen contemporary houses, many only a handful" | Gidden 2016 (Cardiff PhD, after Lüning/Stehli/Bofinger…) [S] |
| | Elsloo, last phase ≈17 houses = 40–200 people (various calcs); Langweiler 8, generation 12: 16 contemporaneous houses in the main village + hamlets | Biermann 2001; Ebersbach & Schade 2004 [S] |
| | Cuiry-lès-Chaudardes: 33 house plans over its life (only fully excavated large site in Paris basin) | Ilett 2012 via search snippet [W] |
| | Hamlets of several houses lay ~3 km apart; houses ~20 m apart inside a hamlet | de.wikipedia "Linearbandkeramische Kultur" [W] |
| Regional peak density | **~10 people/km²** (732 people, 122 houses, 47 settlements on 72 km²; started at 318 people / 53 houses / 14 settlements) over ~400 yr | Ebersbach & Schade 2004 [S] (computed: 732/72) |
| | 11.9 people/km² (Wetterau, Saile 1999) | Biermann 2001 [S] |
| | 0.6 people/km² averaged for the whole Rhineland LBK | Zimmermann, Hilpert, Wendt 2009 (summary) [W] |

**Map-size sanity check [D].** At the regional peak (~10/km²) a 4 km² map holds only **~40 people**; the design doc's 50–200 people per village fits a *local cluster* (Elsloo, Langweiler 8), not the regional average. Ebersbach & Schade's own land-use model needs ~0.5 ha of field per person plus 10 ha of forest pasture per cow (≈1 cow/person) → ≈**0.6 km² per 6-person farmstead**; six farmsteads (~36 people) would fill a 4 km² map under *their* assumptions. With the smaller herds of the "garden" model (below) the map can carry perhaps 15–20 households. The doc's win condition ("a fair share of the map cannot sustain it") works either way, but **calibrate carrying capacity empirically, as the doc already plans**.

### 1.2 House lifespan
- Stehli/Modderman "house generations" = **25–30 yr** (Stehli's average 23.3 yr); Modderman first guessed 20–25 then 30–45 (Biermann 2001; Gidden 2016) [S].
- Experiments on oak in the ground: houses could have lasted **~100–125 yr** (Schmidt et al. 2005; Rück 2009) [S via Gidden]. Bakels (1978): oak post durability 10–25 yr in damp soil, 25–50 yr in dry soil, almost no insect damage [S via Coudart/EXARC].
- Causes of abandonment suggested: rot, repairs no longer worth it, death of the household head (Gidden's footnote), fire. Replacement posts set into the original holes (Sturovo, Elsloo) show houses **were repaired** [S, EXARC].

### 1.3 Fertility (Neolithic Demographic Transition)
- Bocquet-Appel 2011 (Science 333:560, doi 10.1126/science.1208880): cemetery age profiles show an abrupt rise in the proportion of juvenile skeletons at the foraging→farming transition, = **TFR increase of about 2 births per woman** [S abstract].
- Foragers: birth interval ≈ **39–43 months** (Pennington 2001; Gainj) [W]; Hadza TFR 6.1, e0 32.7 yr, infant mortality 21.8 % (Borgerhoff Mulder review of Blurton Jones) [S snippet].
- Galeta & Bruzek 2009 (Documenta Praehistorica 36): to expand across central Europe without admixture, LBK would need TFR **6–13 (95 % of runs 6.75–10.6, mean ~7.9)** for growth of 0.64–1.96 %/yr — higher than any horticultural population, so they conclude admixture with foragers was likely [S].
- **Age at first birth:** not extracted from a source. Traditional foragers/horticulturalists ≈ 17–20 yr (Gurven & Kaplan 2007; Hadza ≈ 19) [M]. Use 16–18 for farmers (design: "adolescent" until ~15).

### 1.4 Mortality (no direct LBK life table is reliable: infants are under-represented in LBK cemeteries, graves are selective — I did not find a published LBK life table; use ethnographic anchors)
Gurven & Kaplan 2007 (Population & Development Review 33:321–365), 12 traditional populations [S]:
- survival to 15: **57 %** (hunter-gatherers), **64 %** (forager-horticulturalists) ⇒ **36–43 % die before 15**;
- of those reaching 15, **61–64 % reach 45**; life expectancy at 45 ≈ **20 yr**;
- e0 ranges **21–37 yr** among foragers (Ache high, Agta low);
- **modal age of adult death ≈ 72 (range 68–78)**; mortality roughly flat ~15–40, then Gompertz-type rise.
- Skeletal LBK: Vedrovice shows 10–40 % immigrants and a "cosmopolitan" gateway community (Zvelebil & Pettitt 2013 [W]); I did not retrieve its age-at-death histogram.

**A composite game life table [D/G]** (interpolated; hits G&K's 57 % at 15 and ~60 % of 15-year-olds reaching 45):

| Age | 1 | 5 | 15 | 30 | 45 | 60 | 70 | 80 | 90 |
|---|---|---|---|---|---|---|---|---|---|
| Survivors per 1000 births | 760 | 640 | 570 | 450 | 340 | 190 | 80 | 15 | 1 |

→ e0 ≈ **29 yr**, e15 ≈ **34 more years** (death at ~49 on average for those who reach adulthood). Adult deaths split ≈ 21 % at 15–30, 19 % at 30–45, 26 % at 45–60, 19 % at 60–70, 14 % at 70+. Annual adult hazard: 1.6 % (15–30), 1.9 % (30–45), 3.8 % (45–60), 8.3 % (60–70), 15 % (70–80). This matches the doc's "life expectancy at birth 20–30, adults commonly reach 40, 50 or more".

### 1.5 Growth of pioneer populations
- Neustupný (1983) from LBK skeleton life tables: **1–2 %/yr**; Petrasch (2001) similar [S via Galeta & Bruzek]. Wave-of-advance models assume 2–3.5 %/yr [S via same]. Galeta & Bruzek: 0.64–1.96 %/yr (95 %: 0.77–1.58) [S]. Older "Neolithic average" figures 0.1–0.7 %/yr [S via same].
- Shennan et al. 2013 (Nat. Commun. 4:2486): after farming arrives, regional populations show **boom-and-bust**, not steady growth; the bust is probably endogenous [S].
- LBK collapse: Mörlener Bucht fell back to initial levels (~320 people) "though much of the arable land was still available" (Ebersbach & Schade; Wikipedia summary) [W].

### Suggested game values — demography

| Value | Justification |
|---|---|
| **Household = 6 people at saturation** (cap 8–10, min 4), 1 house per household | mid-point of 5–10 range; Lüning/Modderman 6–7 |
| **Village 5–10 houses typical; fission pressure at ~12–15 houses (≈80–120 people)** | Coudart 3–8, Gidden ≤ dozen, Elsloo 17 as outlier; doc's 150–200 cohesion limit is an upper bound |
| **House lifespan 25–30 yr (17–20 min); +10–15 yr if repaired** (enable "repair" for half cost) | house-generation chronology; Coudart repairs; keeps doc's "one generation" |
| **Adult women fertile 16–40; mean birth interval 2.7 yr (farmer), 3.7 yr (forager)** → TFR ≈ 7–8 at best | Bocquet-Appel +2; Galeta & Bruzek mean 7.9; Pennington 39 months |
| **Life table above** (36–43 % die before 15; modal old age ~70; hard cap 85) | Gurven & Kaplan 2007 |
| **Warning at 55–60; elder from ~50; natural death hazard as in table** | adult hazard rises 4×–8× after 45 |
| **Growth ceiling ~1.5 %/yr sustained (×1.46 per generation), 3 % burst** | Neustupný 1–2 %, Galeta 0.6–2 %; 1.5 % gives ×46 over 10 generations |
| Child mortality is the *natural regulator*: scale it ×1.5–2 under famine/disease, ×0.8 in best conditions | Gurven & Kaplan inter-group range 21–37 e0 |

---

## 2. Fauna of the early/mid-Holocene temperate forest

### 2.1 The best available proxy: Białowieża Primeval Forest (Poland), Jędrzejewski et al. 2000 (J. Mammalogy 81:197–212) [S]
Average of 1991–96, **per 100 km², March counts** (drive censuses), with wolves present and hunting also ongoing (so below carrying capacity for the prey):

| Species | Density /km² (mean, range) | Juveniles per adult female | Juveniles born (/100 km²) | Notes |
|---|---|---|---|---|
| Red deer | **4.6** (3.6–6.1; historic 0.4–5.7 over 1947–91) | 0.9 (46 % of herd = adult females) | 192 → **~42 %** of March density | wolves took 11 % of density = 29 % of mortality; hunters 21 % |
| Roe deer | **3.8** (2.9–4.9) | 1.45 | 253 → ~66 % | wolves 3.5 % of density |
| Wild boar | **3.0** (2.1–4.6) | 5.2 (but only 16 % adult females in the hunted herd) | 230 → ~77 % | wolves 4–8 % of density |
| Moose (elk) | **0.16** (0.12–0.37) | 1.0 | 7 | wolves ~10 % |
| Wolf | **0.023** (2.3/100 km²; 7–19 wolves in 2–4 packs) | – | – | pack territory ≈ **483 km² / 2.25 packs ≈ 215 km²** |

- **Wolf kill rate:** 0.78 ungulates per pack per day = **0.14 prey per wolf per day ≈ 50/yr**; mean prey mass 55 kg; consumption 5.3 kg/day/wolf; 57 % of kills fully eaten in 1 day (Jędrzejewski 2000; Jędrzejewski et al. 2002, Ecology 83:1341, doi 10.1890/0012-9658(2002)083[1341:KRAPBW]2.0.CO;2) [S]. Wolves killed 117–160 ungulates/100 km²/yr, i.e. **~51–70 per wolf per year**.
- **Wolf response to prey (functional response):** with a 14-fold rise in red-deer density, red deer in wolf diet went from ~10 % to ~80 %; as red deer rose, roe/boar were taken less (switching) [S]. Wolf numbers there were stable (2–4 packs) → wolves are territorial and **numerically sluggish**; Fuller et al. 2003: even at high prey (15 deer/km²) a 4-wolf pack needs ~75 km²; at 8 deer/km², ~300 km² [S]. Pack size can change "by many multiples" with prey and packs split/proliferate; dispersal makes populations resilient [S].
- **Wolf pack size:** 4–6 (average 5.5 in Europe) [W]; BPF 7–19 wolves/2–4 packs [S].

### 2.2 Per-species parameters

| Species | Habitat (gameplay) | Group size | Breeding/lifespan | Source quality |
|---|---|---|---|---|
| **Red deer** | forest-edge, clearings, floodplain meadows; thin in closed forest | hinds + young herds of ~5–30, stags separate | hind first calf ~2–3 yr, 1 calf/yr; adult hind survives to 10–15, record 21 yr (*elaphus*) | breeding/longevity [W]/[M]; record 21 y 4 m Weigl 2005 via wildlifeonline [S]; Rum puberty 16 mo [S] |
| **Roe deer** | forest edge, scrub, young forest — *the* edge species | solitary/pairs, small winter groups | twins common (1.45 juveniles/female BPF); lives 6–12 y [M] | BPF [S]; roe fecundity in 195 km² forest mosaic: arable edges raise body mass, not fecundity (Zini et al. 2019, PLoS ONE 14:e0226666) [S] |
| **Wild boar** | closed oak/beech forest with mast, wet alder carr | sounders (sows + young) 5–20 | ≈ 6.7 ± 2.1 embryos/litter, >½ of piglets die in first summer (Hungarian study, Wildlife Biology 9 suppl.) [S]; matures 8–24 mo [W] | capable of doubling per year (λ up to ~2) [M] |
| **Aurochs** | open woodland, riparian forest, wetlands, lake shores (van Vuure 2005) | winter herds **20–30**; ~**500 ha per animal** (≈0.2/km²) | cows ~1 calf/yr [M]; bulls ≤1.8 m at shoulder [W]; last died 1627 (Jaktorów) [W] | space/herd figures via student thesis quoting van Vuure [W] |
| **Elk (moose)** | alder/birch carr, wetland forest, river valleys; marginal on loess | solitary | 1 calf per cow (BPF 1.0) | BPF [S]; by 5500 BC mostly in the north/east lowlands and wetlands [M] |
| **Brown bear** | closed forest, mast (acorns/hazel/berries) | solitary; female + 1–3 cubs (usually 2) | females first breed **5–7 yr (range 3–12)**, cub care 1–3 yr ⇒ a litter every 2–4 yr; oldest wild 37 y; rare to breed after 28 | IBA bearbiology.org [S] |
| **Beaver** | rivers, alder carr; every stream >1–2 m wide | family of 2–7 | 3 kits (2–6), mature at ~3 y [W] | family and **~3.5 km of river per territory** (howtorewild) [W]; 0.4–0.5 colonies/km on Volga rivers [W] |
| **Hare** | open land, meadows, fields | solitary | high λ (several litters/yr) [M] | not sourced — leave as a cheap game filler |
| **Wolf** | whole forest, den in thickets | pack 4–6 | one litter/yr, first breeding ~2 y, wild life 6–8 y [M] | numbers from BPF above |

**Behaviour towards humans.** Aurochs: wary and fast; wounded bulls dangerous (from Caesar/Herberstein-type accounts) [M]. Wild animals avoid humans where hunted; bear and wolf avoid villages but wolves raid livestock when prey is scarce (doc's hypothesis; plausible, [M]). Aurochs bones are rare in LBK sites; wild fauna ≈ **15 % of identified fragments (25 % by weight)** at Vaihingen, with cut marks especially frequent on wild taxa (Fraser et al. 2013) [S] — i.e. hunting mattered but was secondary.

### 2.3 Effect of herbivores on trees (see §3.4) and predators on herbivores
Wolves removed ~11 % of red-deer density per year and ~29 % of red-deer mortality; hunters 21 % and 72 % of yearly increase, so human hunting at that level is **additive** and drove declines (Jędrzejewski 2000) [S]. A hunted valley that drops from 4.6 to 0.4 red deer/km² (as in 1947) is therefore historically realistic.

### Suggested game values — fauna

(Per km²; "real" = Białowieża-type reference; "game" = my multiplier so that a 4 km² map is not empty.)

| Species | Max density: closed forest / edge+clearing | Growth | Notes |
|---|---|---|---|
| Red deer | **2 / 6** per km² (real mean 4.6) | ×1.35/yr max (≈42 % recruitment − ~15 % adult loss) [D/M]; first breeding 2 yr; natural death ~12–15 yr | herds of 5–15; flee humans 40–60 m |
| Roe deer | **2 / 6** per km² (real 3.8) | ×1.4/yr max; twins | solitary/pairs; **edge specialist** |
| Wild boar | **4 forest (mast) / 1 edge** per km² (real 3.0) | ×1.6–2/yr when food-rich, but *dies back in poor mast years* | sounder 5–10; dangerous when cornered |
| Aurochs | **0.3 open/wetland, 0.1 forest** per km² (real ~0.2) | ×1.15/yr (1 calf/yr, 3–4 yr maturity) [M] | herds 10–25; hardest to kill, biggest carcass |
| Elk | **0.2 wetland**, 0 elsewhere | ×1.2/yr | rare, loners |
| Brown bear | **0.03–0.05** per km² (≈1 per 20–30 km², [M]) | female breeds from 5–6 y, litter 2, every 3 yr | solitary, avoids villages; kills raiders |
| Beaver | **1 family (4–6) per 3–4 km of river**; ~1 lodge per map edge | ×1.3/yr | cheap resource: pelts, castoreum |
| Wolf | **1 pack of 4–6 per 2–4 maps** in reality (≈ 200 km² each). **Game compression:** allow ≤1 pack (4–6) per map, territory ≥ the map | pack grows when kills/wolf > 40/yr; falls < 25/yr; ≤ +30 %/yr | kill rate **~50 prey/wolf/yr** (≈1/week); preference red deer > boar > roe; livestock if wild prey < ~50 % of normal |
| Hare | 10 per km² (open land) | ×3/yr | filler |

Predator–prey dynamics: use the **wolf kill rate (0.14/wolf/day)** and Białowieża mortality shares (wolves ≈ 11 % of red-deer stock/yr at 2.3 wolves/100 km²) as the calibration target: at game scale, pack kills should remove **~10 % of local deer/yr** at equilibrium.

---

## 3. Forest dynamics

### 3.1 Oak (*Quercus robur/petraea*)
- **Seed-bearing age 40–100 yr** (EUFORGEN guidelines); lives 800+ yr; mast years irregular [S]. Open-grown oaks bear earlier (~30–40 yr) [M].
- **Ring widths** of large old oaks: central 90 % of rings **0.54–3.38 mm** (Drobyshev & Niklasson 2010, Ecol. Bull. 53) [S]. [D] Years to reach a diameter at breast height of 30 / 40 / 60 cm at 1 / 1.5 / 2 / 3.4 mm per year: 30 cm: 150/100/75/44 yr; 40 cm: 200/133/100/59; 60 cm: 300/200/150/89 (slow, shaded forest = the 1 mm column).
- Field anchor: **90–120-year-old coppice-with-standards oaks in the Steigerwald have 25–55 cm diameter** (EXARC 2015 felling trials) [S]. LBK well timbers: oaks up to **300 yr, ≤1 m diameter**; the whole log lining of Altscherbitz well A came from **13 oaks of ~0.8–1.0 m** felled in 5102 BC (Tegel et al. 2012, PLoS ONE 7:e51374) [S].
- **So:** sapling (0–10 yr) → pole/browse-safe young tree (10–40 yr) → *post-grade* tree 25–40 cm at **~80–130 yr** → large timber 50–100 cm at **150–300 yr**. In game time: post-grade oak = 3–5 generations (55–90 min). The whole game is 10 generations, so mature oak is effectively a **non-renewable stock within one game** — consistent with the doc's "weighs on the forest".
- **Acorn dispersal:** jays cache acorns ~**69 m (mean), median 49 m, 95 % within 197 m, max 545 m** (Pons & Pausas 2007, Oecologia 153:903–911; radio-tagged acorns, *Q. suber/ilex* in Spain — jays and oaks differ, but the behaviour is the same species of jay) [S]. Gravity alone ≈ crown radius (≤ 15 m) [M]. Oak clusters on abandoned farmland come from hoarding by birds and rodents (Broughton et al. 2021) [S].

### 3.2 Lime (*Tilia*), hazel (*Corylus*)
- Lime: flowers from **~30 yr** (up to 10 yr earlier when open-grown), lives up to ~500 yr, mast years infrequent, seeds poorly in cool climates, **resprouts vigorously** (coppice); trees favour good loamy soils (EUFORGEN) [S]. Lime was also dropped from lowlands when farming began there (EUFORGEN) [S]. Bast fibre use [M].
- Hazel: dominates early-Holocene pollen; shade-tolerant understory shrub that responds to coppicing (7–15 yr rotation in historic coppice, [W]); starts nutting at ~6–8 yr [M]. **Nuts:** Mesolithic Duvensee nut-gathering returns of up to **6.8 kg nutmeat per person per day** (Holst 2010, J. Archaeol. Sci. 37:2871, doi 10.1016/j.jas.2010.06.028) [S snippet]. Hazel rods = wattle for walls (Coudart) [S].
- Reasonable game roles: **hazel** — fast (nuts at 7 yr, fully grown in 15–20 yr), weak timber, rods; **lime** — medium (flowers 30 yr), soft light timber, bast; **oak** — slow, strong post timber.

### 3.3 Stem density
- Białowieża oak-lime-hornbeam stand: **~580 stems/ha** (all trees above the survey threshold), mean standing volume 395 m³/ha, basal area dominated by pedunculate oak (Mesophication paper, PMC6988544) [S snippet; threshold unknown].
- Old-growth basal areas 34–? m²/ha (Nilsson et al. 2002, For. Ecol. Manage.; abstract truncated in my extraction) [W]. The number of **very large oaks (≥50 cm) is low, a handful to some tens per ha** [M]; mean spacing of mature trees ~4–5 m [D from 580/ha].

### 3.4 Clearing, regrowth and browsing
- **Old-field succession next to a woodland seed source (Broughton et al. 2021, PLoS ONE, Cambridgeshire "Wilderness" plots):** after 23 yr: 86 % woody cover, mean 2.9 m tall; after 53 yr: 100 % cover, 13.1 m, overstorey (≥8 m) covering 91 %, "approaching ancient woodland structure in ~50 yr". Live trees 132/ha after 24 yr (57 % oak), 390/ha after 59 yr (52 % oak). Closed canopy re-established despite herbivores and weather [S]. (Species there are ash/oak in an English landscape, so treat as the *fast* end.)
- **Browsing (Kuijper et al. 2010, J. Ecol. 98:888, doi 10.1111/j.1365-2745.2010.01656.x):** exclosure vs control, 30 pairs, 7 yr, Białowieża (red deer + roe + bison + moose + boar): the density of saplings reaching **>50 cm was >3× higher** in exclosures; 3.1 vs 1.7 tree species recruited; hornbeam dominates in the browsed plots. Early stages (seedlings) governed by light/herb cover; browsing matters only for the >50 cm stage [S].
- **Hazel/oak response to repeated browsing:** oak saplings tolerate browsing for years in shade (iForest 9:569 case) [W].

### Suggested game values — trees

| Value | Justification |
|---|---|
| Oak: sapling 0–10 yr, young 10–40, **mature (post-grade) at 90 yr**, large ≥150 yr, dies 300–400 | Drobyshev, EXARC, Tegel |
| Oak seed production starts at 40 yr, a few acorn-sprouts per year per mature tree, **dispersal mean 70 m, 95 % < 200 m** | EUFORGEN, Pons & Pausas |
| Hazel: nuts from 7 yr, mature 15 yr, lifespan 60 yr (clumps resprout) ; lime: seeds from 30 yr, mature 60–80 | Holst, EUFORGEN [M] |
| Sapling cannot establish where canopy/local stem density > ~600/ha-equivalent (light cap) | BPF 580/ha |
| **Browsing: multiply sapling recruitment (>50 cm) by ~0.3 where large-herbivore pressure ≈ BPF level (~10 ungulates/km² total)**; ×1 when hunted out | Kuijper et al. (>3×) |
| **Abandoned field: scrub (hazel/birch/ash) in ~25 yr, closed young forest in ~50 yr (2 generations), big-oak forest takes 150+ yr** | Broughton et al. |
| Timber per house: see §4.5; one mature oak yields 1–3 post-length lengths + 2–4 split planks | [D] |

---

## 4. LBK houses

### 4.1 Dimensions and structure (sources: Coudart/Hachem EXARC 2013 [S]; de.wikipedia [W]; Biermann 2001 [S])
- Length **10–40 m**, width **5–8 m** (Coudart: "between ten and forty metres"; de.wiki: 20 × 5 up to 40 × 8 m; Bylany 45 m; extreme Schwabhausen (Thuringia) **71 m**); Rhineland large houses up to ~255 m² [W]. Standard classes (Modderman): large (3 modules), medium (2), small (central module only).
- Load-bearing structure: **cross-rows of 3 posts** perpendicular to the ridge, 4 (or 5) longitudinal rows ⇒ interior divided into "naves"; in the central module the post spacing is wider; early/middle LBK have the **Y-post** setting (probably supports a side entrance/dormer or roof opening) [S/W].
- **Posts:** trunk diameter **20–40 cm (sometimes 50)**; wall height ~2 m, ridge-supporting posts ~4.5–5 m long; longitudinal beams span 3.5–5.5 m. Oak was the commonest species (best preserved, charred), but maple, elm, wild cherry, pine, alder, ash, lime and willow were also suitable (Coudart; durability table above) [S]. Trunks of **≥18 m length and 75 cm diameter were cleaved into 12 pieces** for walls (Stein, Bakels 1978); cleaving oak with wooden wedges takes minutes (experiment at West Stow) [S].
- **Walls:** pairs of wall posts joined by wattle, daubed with loess clay; the NW/rear module often has a wall trench with **split planks** (Spaltbohlen), the most "private" part; some later houses have doubled wall rows (protecting the wall) [S].
- **Roof:** gabled (saddle) roof on purlins; thatch of straw/reed/bark [W] (Oerlinghausen used reed). A hipped rear end is plausible because rear-row posts are dug shallower [S].
- **Division:** three modules — NW (rear: planked wall; sleeping/private?), centre (hearth, living and work), SE front (door; storage and possible loft because of extra post-holes) [W]; function remains debated (Modderman once put stables in the NW; discarded) [S].
- **Entrance and orientation:** long axis **NNW–SSE / NW–SE**; the door lies in the **front (SE) gable section, facing the region of origin (Middle Danube)** (Coudart; Hachem). A recent 3D-light study (Let the Sunshine In, EJA) analyses 1,546 houses for sun alignment [W].
- **Side pits (Langgruben):** long lateral pits along the walls, dug to take clay/loess for daub; later filled with household rubbish; the largest rubbish deposits sit in the front lateral pit by the door (Coudart; Ilett et al. 1982) [S]. In the Paris Basin one pit was interpreted as a well [W]. Volume of clay: ~10–30 m³ for a 30 m house [D: ~70 m perimeter × 2 m × 0.1 m wall + repairs — not sourced].

### 4.2 Timber per house — nobody published a reliable number; here is a derivation [D]
A medium/large house (25–30 m) has roughly 3 interior posts × 12–20 cross-rows ≈ 40–60 load-bearing posts of 20–40 cm, plus ~60–100 thinner wall posts/stakes. A mature oak of 40 cm × 10–15 m clean trunk yields 2–3 post lengths (ridge posts 5 m + ~1 m in the ground, wall posts 3 m) ⇒ **~15–25 large oaks per large house**, plus ~100 small trees/poles and hundreds of hazel/willow rods. Small houses: 6–10 oaks. By contrast the LBK *well* from Altscherbitz used only 13 big oaks. **Treat 15–20 oaks as the order of magnitude for a long-house, flagged as derived.**

### 4.3 Labour
- No LBK experiment gives a full figure. The Oerlinghausen open-air museum rebuilt a **Rössen** (≈4500–3900 BC, later than LBK) house from Inden 1: **28 elapsed days** — 3 people × 6 d felling; 14 × 4 d hauling timber; 4 × 4 d cutting willow rods (+3 people to carry them); 4 × 1 d digging post holes; 5 × 15 d frame; 4 × 10 d roof; 2 × 4 d wall sealing (Monumente 2006) [S]. [D] ≈ **~220 person-days**, working with replica tools and hauling within walking distance; dimensions were not given in the article. An LBK house of 25–30 m is probably in the same range, **~200–400 person-days** — i.e. **8–15 adults for ~4 weeks**; 10 d felling labour per ~15 oaks fits the felling data in §7.
- Lifespan-labour ratio: 250 person-days / 25 yr ≈ 10 person-days per house-year.

### 4.4 Wells (§10) and houses sit by water. See §10.

### Suggested game values — houses

| Value | Justification |
|---|---|
| Long house (standard): **25 m × 6 m**, 1 household (6, max 8–10); small house 12 m; large 35–40 m rarely | Coudart 10–40 m, de.wiki |
| **Build cost: 15–20 mature oak trunks (post-grade, ≥ 25 cm) + ~100 small poles + clay** (small house 6–10) | [D] §4.2 |
| **Build work: ~250 person-days** (10 workers ≈ 25 working days ≈ 17 min if all busy) — scale to gameplay | [D] Oerlinghausen |
| Door at the SE end; long axis NW–SE | Coudart |
| Spawn 1–2 "clay pits" along the long walls (clay resource, later rubbish/cellar) | Langgruben |
| Decay: oak posts rot after 25–50 yr dry, 10–25 yr damp ground — **wet sites make houses decay ~2× faster** | Bakels table |
| Maintenance option: replace posts ⇒ extends life 10–15 yr | Coudart/Elsloo repairs |

---

## 5. Farming and food

### 5.1 Crops and gardens
- Staples: **emmer and einkorn**, plus barley, **pea, lentil, flax, poppy** (archaeobotany; Kreuz & Schäfer; Biskupice, PMC11368955; central Belgium LBK) — the number of cultivated plants is limited [S snippets]. Hulled wheats (einkorn, emmer, "new type") dominate Vaihingen (Fraser et al. 2013) [S].
- **Manured intensive gardens:** Bogaard et al. 2013 (PNAS 110:12589, doi 10.1073/pnas.1305918110): δ¹⁵N of charred cereals/pulses from 13 sites (5900–2400 BC) shows **livestock manure and water management** raised yields; pulses show comparably high manuring; manure "inextricably linked plant cultivation and animal herding"; some barley grown on separate low-manured plots [S]. Weed ecology says plots were long-established and intensively disturbed. At Vaihingen, manured crops were the **dominant protein source** ["(manured) crops probably formed the dominant protein source"] (Fraser et al. 2013) [S].
- **Plot size:** literature estimates for field area **0.3–0.5 ha per person** (Ebersbach & Schade 2004 used 0.5 ha/person = 3 ha per 6-person farmstead) [S]. The intensive-garden reading implies less: a 6-person household needing ~150 kg grain/person/yr from 800 kg/ha net yield needs only ~1–1.5 ha [D]. I did **not** find a published per-household plot size from Bogaard's own work; "~0.25 ha per person (1.5 ha/house)" is my compromise [G].
- **Yield:** modern traditionally-grown einkorn ≈ **2.1 t/ha** (ethnobotany Romania/Slovakia, snippet) [W]; Neolithic experiments usually 0.5–1.5 t/ha [M]; unmanured/long-fallow worse.
- **How many people per ha?** [D] Per person ~730 000 kcal/yr; if 60 % comes from cereals (3,300 kcal/kg): net 500 kg/ha feeds ~3.8 people/ha; 800 kg/ha ~6; 1000 kg/ha ~7.5. **Use 4 persons per manured hectare** (conservative; loses ~20–25 % to seed, storage and pests).

### 5.2 Animals
- Livestock = cattle, sheep/goat, pig. Vaihingen: **cattle 66 % of domestic fauna in the oldest LBK, 44 % in the later LBK; pigs rise to 37 %; sheep/goat 19 %**; wild taxa **~15 % of fragments (25 % of weight)**; cattle mostly meat, **no intensive dairying**; pigs hybridised with wild boar; male pigs killed <1 yr (Fraser et al. 2013) [S].
- Dairying existed: milk residues in ~65 % of 70 LBK sites studied (Wikipedia summary of residue studies) [W]; mortality profiles show non-intensive milking across Europe (Gillis et al. 2017, in the Bohemian paper) [S snippet].
- **Herd size:** a viable cattle herd ≈ **30–50 animals** (Bogucki 1982; Dahl & Hjort); at Langweiler 8 that = **3 animals per house** or ~0.5 per person if shared by a hamlet; earlier models (Bakels, Gregg) used 1.2–2 per person (Ebersbach & Schade) [S]. **Pasture: ~10 ha per head in closed forest (12–15 on poor highland/dense forest)**; far less on water meadows; palynology says the Wetterau flood-plain meadows were open early on [S].
- Forests: cattle in LBK Bohemia/Central Europe were kept in forested landscapes with diverse husbandry (Nature Ecol. Evol. 2024 "Diverse prehistoric cattle husbandry strategies in the forests of Central Europe") [W: abstract only].

### 5.3 Gathered food and storage
- Hazelnuts are the best-documented wild plant food (Duvensee returns above); crab apple, sloe, acorn, fruits, tubers — LBK archaeobotany gives them minor weight [M/W]. Fish: Vaihingen has 400 fish remains [S].
- Storage: pits (the front lateral long-pits and freestanding pits), **houses' lofts/south modules** (Lüning, in Biermann: "only parts of the houses had a storage function") [S]; granaries (Speicher) and pots [M]. Capacity not quantified.
- Ethnographic share: manured cereals + pulses ≈ most calories and protein; meat from herd (mostly cattle), 10–25 % wild game, some milk, nuts/fruit.

### Suggested game values — farming/food

| Value | Justification |
|---|---|
| **Field = 1 manured hectare feeds 4 people**; household plot 1.5 ha | §5.1 [D/G] |
| Without manure (no animals near): yield ×0.5 after ~3–5 years, recovery slow | Bogaard; doc's "without livestock fertility declines" |
| **Diet share from calories: cereals/pulses ~60 %, domestic meat+milk ~20 %, wild game ~10 %, nuts/fruit ~10 %** | Fraser 2013 (crops dominant), Vaihingen 15–25 % wild |
| **Herd: 3 head per household; 30–50 viable group herd**; pasture 10 ha/head in forest | Ebersbach & Schade |
| Cattle meat: carcass ~200 kg; sheep/goat/pig ~20–50 kg [M] | design only |
| Hunting yields: red deer ~100–150 kg meat/carcass (3 days of food for a household) [M] | design only |
| Granary/pit: decay 3–5 %/yr, raid target | [G] |

---

## 6. Mesolithic hunter-gatherers contemporaneous with LBK

- **Band size/territory:** I did **not** find a sourced central-European figure. Typical temperate-forest forager groups were small (**20–50 people, Birdsell-type 25-person bands**) with densities of **~0.05–0.2 people/km²** [M]; so a band's range ≈ 100–500 km² (cf. the wolf pack territory of ~215 km² above). This is also why farmers "won by numbers, not by arms": Rhineland LBK 0.6/km² average and 10/km² on loess vs ≤0.2/km² for foragers.
- **Mobility/subsistence:** seasonal camps; hazelnut and fish/waterfowl in wetlands (Duvensee camps, hazel harvest return 6.8 kg/person-day; Holst 2010) [S]; red deer/roe/boar/aurochs hunting with microlith-tipped arrows and elm bows (§7) [M].
- **Contact:** La Hoguette and Limburg pottery occur on LBK sites in the west (Rhine/Meuse) — interpreted as hunter-gatherer or herder groups in contact (Gronenborn 1999; Jeunesse; Lipson et al. 2019) [S/W]. Lithic assemblages of the earliest LBK on the western margin contain non-LBK Mesolithic types (Gronenborn 1990/1997, in the Climate-crises paper) [S].
- **aDNA:** Brunn 2 (one of the oldest LBK sites): of three individuals, WHG-related ancestry **12 ± 3 %, 57 ± 8 %, <1 %** — interbreeding began within the first few generations (Sci. Rep. 2019, doi 10.1038/s41598-019-56029-2) [S]. Across Early Neolithic Germany WHG ancestry is ~4 %, rising to ~17 % in the Middle Neolithic (Lipson et al. 2017, Nature 551:368, doi 10.1038/nature24476; ancestrify summary) [W]. Eastern LBK sites (Alföld, Polgár) carry systematically more WHG ancestry than western ones (Gelabert et al. 2024, Nat. Hum. Behav., doi 10.1038/s41562-024-02034-z) [S].
- **Parallel societies:** Blätterhöhle cave (Hagen): Mesolithic layer 9210–8340 cal BC; "Neolithic" layer **3986–2918 cal BC**; some Neolithic-period individuals have forager + freshwater-fish isotopes and typical hunter-gatherer mtDNA ⇒ foraging lifeways persisted >2000 yr after farming arrived (Bollongino et al. 2013, Science 342:479; https://www.ucl.ac.uk/life-sciences/sites/life_sciences/files/Bollongino_Sci13_parallel_societies.pdf) [S].
- **Demographic model:** Galeta & Bruzek 2009 argue that with plausible TFR, LBK could not have expanded without absorbing foragers; their simulations imply **10–50 % farmer share** of the founders' offspring (the rest foragers) [S].
- **What could they trade?** Plausible: game meat, hides/furs (beaver, otter, deer), antler, fish, hazelnuts, knowledge of terrain and local flint/chert outcrops, bows/arrow craft [M/G]; from farmers: grain, cattle/pig, pottery, polished adzes, [M/G]. Not documented in sources I retrieved.

### Suggested game values — hunter-gatherers

| Value | Justification |
|---|---|
| Band of **20–40 people** (8–12 men/women of fighting age), camp moves every 1–2 game years | [M] |
| Territory 100–300 km² (i.e. whole map-edge area); never settles on loess fields | wolf-pack analogue; farmer density 50× |
| Trade: they sell **furs, meat, antler, flint-knowledge/outcrop access, brides**; buy grain, pottery, adzes | [G] |
| Marriage: ~12–50 % of children of a "mixed" band; WHG share rising to ~17 % by Middle Neolithic | Lipson 2017, Brunn 2 |
| Birth interval 3.7 yr, TFR ~5–6; e0 ≈ 32 (Hadza-like) | Gurven & Kaplan, Borgerhoff Mulder |

---

## 7. Stone, tools and weapons

### 7.1 Sources and distances
- **Rijckholt (Maastricht flint), Netherlands/Belgium** — the commonest flint at Neolithic sites in the Benelux and Rhineland, esp. **older and middle LBK (5500–5200 BC)**; mined from shafts 5–12 m deep over ~8 ha in the *later* 4th–3rd millennia (≈3950–2650 BC); estimated total yield 19,500–23,000 t; "~25,000 blades/yr" over the life of the mines (de.wikipedia "Rijckholt-Feuerstein") [W]. LBK use was probably from outcrops/surface/shallow digging [M]. Distances: ≈ 30–60 km to the Aldenhoven plateau, up to ~150–250 km into the Rhineland/Hesse/Paris Basin [D from geography].
- **Bavarian Jurassic/plate chert, Abensberg-Arnhofen** (Kelheim): ~120,000 shafts on ~40 ha, 6–8 m deep, used mainly **5000–4000 BC** (earlier LBK use likely; see Binsteiner [M]); distributed **>400 km** north to the Ruhr and down the Danube; replaced Rijckholt as the main flint in the Middle Neolithic (de.wikipedia "Feuersteinbergwerk von Abensberg-Arnhofen") [W].
- **Polish chocolate flint** (Świeciechów, S-Poland), c. 100–300 km to the settlements, [M] — not retrieved.
- **Amphibolite for adze blades:** metabasite quarries in the **Jizera Mountains (Jistebsko, Bohemia/Silesia)** supplied the very beginning of the Neolithic in Saxony and further west (Ramminger 2007; Kegler-Graiewski 2007, cited in Burgert 2024) [S via citation]; adze blades occur in both settlements and graves, some graves of males with adzes (Nowak 2008, "Approaching Linear Pottery economics", Kerig et al.) [S]. Distance from Jistebsko to the Rhineland ≈ 500–600 km [D].

### 7.2 Felling with a polished stone adze
- **EXARC field trials (Early Neolithic stone adzes, Steigerwald, 2011–2012; EXARC Journal 2015-2)** [S]: first oak, DBH 42 cm: "well over **eight hours spread over three days**" (poor hafting at 60°, broken blades and hafts, unskilled team); next year a 55 cm oak (~0.24 m²): **felled in less than five hours with up to three people working simultaneously**; a similar oak with a Roman **steel axe: a bit over one hour, one man**. Hafting at 70–80° with rawhide lashing worked; flint axe parallel-hafted worked too.
- Ethnographic New Guinea: felling with a stone adze takes **~¾–1 hour** per tree (as written in the EXARC text: "between one and three quarters of an hour"), depending on species and diameter (Cranstone 1971; Godelier 1973) [S].
- Small saplings (3.5–5.6 cm laurel oak): stone axe needed on average **75 more strokes** than steel; pre-bending the tree cut strokes by 72–73 % (Forests 2023, 14:202) [S].
- **Conclusion:** stone adze ≈ **1–4× slower than steel** for skilled use (skilled-vs-steel ~1; unskilled replicators 4–5×); and blades chip/hafts break often — wear is the real cost [S/D]. 10 oaks ≈ 10–20 person-hours skilled, 60+ unskilled [D].
- Tool wear: LBK adze blades are *resharpened/ground* and last long; flint tools are consumed faster [M]; ground stone survives long enough to be put in graves.

### 7.3 Sickles, arrows, bows
- **Sickle:** composite flint-blade sickles (haft of wood/antler, birch pitch [M]) with the glossy use-wear on edges; flint blade life: tens of hours of reaping [M]. A 23,000-year-old Ohalo II experiment (different period) tested tools between 30 min and 10 h of use [S snippet]. Use ~**8–12 person-days per household-hectare** of cereal harvest with flint sickles [M].
- **Arrows:** impact experiments with flint-tipped arrows: **~50 % of points break on the first impact**; 12 of 50 survived two shots, 8 survived three (Cheshier & Kelly, lithiccastinglab summary) [W]. Arrows that miss in forest are mostly lost [M]. Suggested game: **hit = 40–50 % chance the arrowhead is destroyed; miss = ~50 % lost**.
- **Bows:** the Holmegaard bow (Zealand, ~6500 BC) is **elm (*Ulmus glabra*), ~152 cm long**, 4.4 cm wide flat limbs, from a ~5 cm trunk; Ringkloster elm bow 154 cm; later "Holmegaard type" examples to 1700 BC (Bow International) [S]; La Draga (Spain, 5400–5200 BC) is a rare Neolithic bow site [W]. **Draw weight 25–50 lb (≈11–23 kg)** [M]. Yew bows later (Ötzi ≈ 182 cm, 3300 BC) [M]. LBK-era bows themselves are not preserved; arrowheads at LBK sites are few [M].
- Arrow points: flint (triangular/asymmetric, microliths), bone and antler; shafts hazel/viburnum [M].

### Suggested game values — stone/tools

| Value | Justification |
|---|---|
| **Felling time per post-grade oak ≈ 1 h skilled / 4–5 h unskilled (3 workers)**; with stone ≈ 3× steel | EXARC trials |
| **Axe/adze wear:** a polished blade endures ~100–200 h of felling before it needs replacement; edge-chipping makes 1 in ~8 hours bite out a regrind | [G/M] |
| Arrowhead: **50 % destroyed on hit, 50 % lost on a miss** ⇒ ~1 point per kill in practice | Cheshier & Kelly |
| Flint source distances: Rijckholt 50–250 km, Abensberg 100–400 km, amphibolite 300–600 km ⇒ **flint is "regional", polished-stone blades are "trade"** | §7.1 |
| Bow ≈ 150 cm elm/yew; range effective ~30–40 m [M]; wood/bone points weaker damage | Holmegaard |
| Sickle blade: 10–30 hours per insert [M] | [G] |

---

## 8. Climate

- **8.2 ka event** (≈6250–6090 BC): lasted **~160 yr** (Greenland ice layer counts, Thomas et al. 2007, QSR 26:70), temperature drop of **~6 ± 2 °C at Summit, Greenland** (Alley et al. 1997) and **~1.6 °C at Hawes Water, NW England** (Lang et al. 2010); cold *and* dry; some lags of up to 300 yr in human response (Kelly et al. 2013) — all quoted in Griffiths & Robinson 2017 (https://clok.uclan.ac.uk/20621/) [S]. Wikipedia: methane −80 ppb (15 %), 2–4 centuries total [W].
- **LBK period:** Greenland cold spells at **~7.7 and ~7.2 ka BP** (≈5700 and ≈5200 BC) have been linked to LBK expansion/retraction (Weninger et al.; Gronenborn) [W: figshare title]; I could not retrieve effect sizes.
- **End of LBK:** Gronenborn, Strien & Lemmen 2017 (Quaternary International): the band-motif (social diversity) index in Württemberg has a **tipping point around 5150 BC** and falls fastest after 5120 BC; lineage identification had faded by ~5200 BC; **enclosures spread after ~5175 BC** with population increase; social tipping points **precede population decline by several generations**; climate excursions "shaped the location of tipping points" [S]. Shennan et al. 2013: boom-and-bust regional collapses are mostly endogenous [S]. Many regions lose population c. 5000 BC; violence peaks then (§9).
- **Summary:** best reading is "social overshoot + climate shocks + violence" rather than a single cause.

### Suggested game values — climate

| Value | Justification |
|---|---|
| Phases last **6–20 game years** (4–13 min), cold/dry/wet/mild chosen randomly; **at most 1 harsh phase per ~100 game years early, more later** | doc: "several years"; real events lasted 100–200 yr, compressed |
| Dry phase: crop yield ×0.7, small springs dry (50 % of streams), grass/browse regrowth ×0.7 | [G] |
| Cold phase: births ×0.9, mortality +15 %, crops ×0.75 | 8.2 ka cold & dry [G] |
| Wet phase: forest growth ×1.2, rot of posts ×1.5, pasture wetland ×1.3 | [G] |
| Optional "event" ≈ 5150–5000 BC analogue late in the game: ×0.8 harvest + raids | Gronenborn et al. 2017 |

---

## 9. Violence

| Site | Date | Dead | Profile | Weapons/wounds |
|---|---|---|---|---|
| **Talheim** (Baden-Württemberg) | c. 5000 BC (late LBK) | **34**: 16 children, 9 men, 7 women, 2 adults of unknown sex | all lethally wounded; apparently fleeing (no defence wounds); *local group had a deficit of young women* (hypothesis: captured); also some non-local victims | skulls: **18 sharp adze-edge wounds, 14 blunt adze wounds, 2–3 arrow wounds** (Wikipedia citing Wahl & König 1987) [W] |
| **Schöneck-Kilianstädten** (Wetterau) | c. 5000 BC | **≥26** commingled in a ditch-like trench; likely one event | **no children aged 9–16 and no young women** — captured? (Meyer et al. 2015, PNAS, doi 10.1073/pnas.1504365112) | blunt force (stone axes/adzes), arrow wounds, broken limbs [S] |
| **Asparn/Schletz** (Austria) | c. 5000 BC | **67 individuals in just one section (≈5 % of the enclosure ditch)**; many more total | sexed adults: 26 men vs 13 women; 20–40 yr male share 24.6 % vs 7.5 %; young adult women, children, adolescents under-represented | blows with axes and clubs, carnivore gnawing (Biermann 2001; Conversation summary) [S/W]. Gelabert et al. 2024: almost **no relatives** — the dead came from a **large population**, not one small hamlet [S] |
| **Halberstadt** (Saxony-Anhalt) | LBK | 9 | **almost exclusively adult males, non-local**; blows to the back of the head — execution (Meyer et al. 2018, Nat. Commun. 9:2472, doi 10.1038/s41467-018-04773-w) [S] |
| **Herxheim** (Palatinate) | 5300–4950 BC | **>500 (≥450 in some counts, >1000 in others)** individuals, different regions | ritualised destruction: bodies disarticulated, skulls processed, ditch ring; healed skull fractures; not a massacre | (Zeeb-Lanz 2014; Wikipedia) [S/W] |

- **Scale of attackers:** Biermann (2001) argues that taking Asparn-Schletz with ~200 attackers would have drawn the fighting men of ~100 houses and finds it implausible [S]. The doc's "a few dozen" for raids is consistent with Talheim/Schöneck.
- **Pattern:** men and children killed; **young women (and 9–16-year-olds) missing** ⇒ captured. Strong support for the doc's "capture is worth more than killing".
- **Weapons:** adze (both sharp edge and blunt "butt" wounds), stone axe, clubs, **bow and arrow** ("main weapon" in the doc is *plausible but not the main killer in the evidence*: most wounds are from adzes/clubs).
- Context: these are **late LBK (c. 5100–4900 BC)** after enclosures (ditches/palisades) multiplied (Gronenborn et al. 2017) — match the doc's "palisades appear at the end".

### Suggested game values — violence

| Value | Justification |
|---|---|
| Raid party **10–30**; they aim at women 15–30, children, stores | Talheim/Schöneck |
| Typical raid result: **20–35 dead, 3–10 captured**, village (60–120 people) loses ¼–⅓ | Talheim 34, Schöneck 26 |
| Weapons ranking by wound frequency: **adze (sharp+blunt) > club/axe > bow** | Talheim [W]; Schöneck [S] |
| Execution of captured adult males is a gameplay option | Halberstadt |
| Defensive earthworks appear **late** (after ~ generation 6–7) | Gronenborn et al. 2017 |

---

## 10. Social: patrilocality, exchange, water

- **Patrilocality:** Bentley et al. 2012 (PNAS 109:9326, doi 10.1073/pnas.1113710109): ⁸⁷Sr/⁸⁶Sr from 311 individuals (Flomborn, Schwetzingen, Aiterhofen, Nitra, Vedrovice, etc.): **females are more variable in strontium than males** and **men buried with ground-stone adzes are the least variable** ⇒ women more often came from outside the loess (non-local), men with adzes stayed on the best loess. At Schwetzingen all 8 sexed individuals with ⁸⁷Sr/⁸⁶Sr >0.711 were female. Authors infer **patrilocality with differential land access**, while noting alternative readings [S]. **Gelabert et al. 2024** (aDNA, 250 individuals): more structure on male than female lines and more male relatives within each site ⇒ **patrilocality confirmed genetically** [S].
- **Exchange:** *Spondylus gaederopus* shell from the Aegean/Mediterranean, bangles, buckles, beads and pendants; main use **~5350–4200 BC**; reaches the Rhine/Paris Basin (Wikipedia; Siklósi 2004; Bonnardin 2009) [W]. Also Hungarian/Slovak obsidian, amphibolite and flint (§7), Alpine rocks from the middle Neolithic [M].
- **Wells:** Tegel et al. 2012 (PLoS ONE 7:e51374, doi 10.1371/journal.pone.0051374): **four wells** at Altscherbitz (A), Brodau (B) and Eythra (E1, E2) in Saxony with **151 oak timbers dated 5469–5098 BC**; felling dates 5099 (A), 5190 ± 10 (B), 5098 (E1), after 5206 BC (E2); well A (settlement of "nearly 100 typical longhouses" + two dozen graves) used **13 oaks** of 0.8–1.0 m felled in 5102 BC; timbers radially/tangentially split with wooden wedges, smoothed with adzes, cut to length with **fire**; **log-construction lining with sophisticated joints** [S]. Erkelenz-Kückhoven (Rhineland, ~5090 BC; the doc's "oldest known wooden structure") [M]. Mohelnice (Moravia) [M: not retrieved].
- **Distance from water:** settlements often right beside streams but also **up to ~1 km** from them (Kückhoven, Arnoldsweiler); wells in all settlement locations show drinking water was a priority; the distance to flowing water sometimes only a few hundred m (de.wikipedia) [W]. LBK sites hug **river terraces and loess margins, below ~300 m a.s.l.** [W].
- **Sexual division of labour (grave tools):** use-wear of 400+ stone tools in graves (Vedrovice, Nitra…): **men with tools for woodwork, butchery, hunting/violence; women with tools for hide working** (Masclans et al. 2021, PLoS ONE 16:e0249130) [S]; the pattern changes along an east–west cline.

### Suggested game values — social

| Value | Justification |
|---|---|
| Marriage: **patrilocal — brides move to the husband's village, ~70 % of wives born elsewhere** [G] (Sr: females more variable); grooms stay | Bentley, Gelabert |
| Bride "price": exchange of goods incl. Spondylus; no marriage into the same village if kin | [G] |
| House must be within **~300 m of water, ≤1 km max**; well removes the limit and survives dry phases | Tegel; de.wiki |
| Well: 13 oak trunks (0.8–1 m) or ~50 split planks + ~10 person-days digging; lasts 20–40 yr [M] | Tegel |
| Trade goods: Spondylus (south), amphibolite (north-east/Bohemia), obsidian (Carpathians, [M]), flint (west/south) | §7 |

---

## 11. Appearance (for the artists)

**What is directly evidenced:** no clothing survives from the LBK. Skeletal and grave data give **ornaments and tools**; everything about dress is reconstruction.

- **Ornaments:** *Spondylus* bangles (arms), buckles/belt plaques, beads, pendants, discs; also freshwater/land shell and **snail-shell beads** (Gehlen 2017, Mesolithic/LBK graves with snail shell adornments: Kleinhadersdorf, Mitterndorf, Ratzersdorf, Vedrovice, Aiterhofen, Essenbach-Ammerbach…) [S titles]; animal-tooth pendants (red deer canine, boar tusk) [M]; stone/bone/antler beads. At Vedrovice pendants + bracelets occur together in only 2 graves (Siklósi 2004) [S snippet] — ornaments are rare and often status items.
- **Clothing:** by analogy with the 4th-millennium finds (Ötzi, 3300 BC: leather coat, hide leggings, bark/grass items [M]; Alpine-lake linen textiles [M]) and the LBK's own flax seeds and sheep/goats possibly kept for **hair/wool** (Vaihingen, Fraser et al. 2013 [S]) → **hide/leather garments (cow, deer, sheep), linen tunics/skirts**, plant-fibre/lime-bast cords and belts; leather shoes/wraps; woolen cloth uncertain. Spindle whorls and loom weights are not typical of the LBK; *textile production artefacts are scarce* [M] — cord and net work are plausible.
- **Hairstyles:** unknown (no LBK portraits; some "figurines" are rare). Use mixed cropped/long braided hair; bun/headband [G].
- **Typical carried tools:** polished **shoe-last adze** (Schuhleistenkeil) and flat adze; flint sickle (blades in a haft); flint blades/scrapers on a knife; bone/antler awls; the bow and a quiver (Holmegaard-type, ~150 cm), clubs, polished stone axe-adze [S/M].
- **Body:** farmers were somewhat shorter than hunter-gatherers and sometimes had more caries/dental wear (cereal diet) [M]; adult male ≈ 165–170 cm, female ≈ 155–160 cm [M, from LBK skeleton series].
- **Museum reconstructions to copy:** Asparn an der Zaya Urgeschichtemuseum (Austria), Archäologisches Freilichtmuseum Oerlinghausen, Kelheim Museum's Hienheim model (a Hienheim house at stream), the Kraków-area reconstruction (c. 5300 BC, per de.wikipedia caption), Archeon (NL) [M/W].

### Suggested art values

| Value | Justification |
|---|---|
| Women: linen/ wool dress or hide skirt, Spondylus bangle (rare), shell bead necklace, cord belt | grave ornaments |
| Men: hide kilt/leggings, belt with adze and flint knife, bow, arrow quiver | grave tools; Masclans 2021 |
| Elder/leader: more shell ornaments (Spondylus buckle), tooth necklace | Bentley (adze burials = status) |
| Children: simple hide/linen tunics; no ornaments | grave data |
| Palette: undyed linen, tanned hide, ochre/red accents [G] | design |

---

## 12. The 15 most important numbers for the prototype

1. **Household 6 people** (5–10), **6–8 houses per village**, max 12–15 before fission.
2. **House life 25–30 yr** (17–20 min), repairable +10–15 yr.
3. **Birth interval: 2.7 yr farmers / 3.7 yr foragers; TFR ≈ 7–8 at best.**
4. **Life table:** 57 % reach 15 (≈ 43 % die before 15), 60 % of those reach 45, **modal old-age death ~70, cap 85–90**; e0 ≈ 29.
5. **Sustained growth ≤ 1.5 %/yr** (×1.46 per generation); burst 3 %.
6. **Long-house build: 15–20 mature oaks + ~250 person-days;** small house 6–10 oaks.
7. **Oak: 40 yr to first acorns, ~90 yr to post-grade (≥25–30 cm), 150–300 yr for big timber; dispersal mean 70 m.**
8. **Browsing: sapling recruitment ×0.3 where ~10 ungulates/km² browse; hunted-out valley → ×1.**
9. **Abandoned field: scrub 25 yr, closed young forest 50 yr, old oak forest 150+ yr.**
10. **Game densities (per km²): red deer 6 edge/2 forest; roe 6/2; boar 4 forest; aurochs 0.2–0.3; bear 0.03–0.05; wolf ≈ 1 pack per 200 km² (game: ≤1 per map).**
11. **Wolf kills 50 prey/wolf/yr; take ~10 % of the red-deer stock/yr; packs of 4–6.**
12. **1 manured hectare feeds ~4 people; household garden ~1.5 ha; herd 3 head/house (viable group herd 30–50), ~10 ha forest pasture per head.**
13. **Diet: crops ~60 % calories, domestic animals ~20 %, wild game ~10 % (15–25 % of bones), nuts/fruit ~10 %.**
14. **Stone adze fells a 55 cm oak in ~5 h (3 people, unskilled) / ~1 h skilled; steel ≈ 1 h; half of flint arrowheads break per impact.**
15. **Raids kill 20–35 and capture young women/adolescents; raid parties 10–30; patrilocal marriage (≈70 % of wives from elsewhere); houses ≤300 m from water, wells after a dry phase.**

---

## 13. Things I could not verify / gaps (do not quote as fact)

- Age at first birth of LBK women (used forager range).
- A published **LBK life table** / age-at-death histogram (Vedrovice, Nitra, Schwetzingen) — I did not retrieve it; infants are under-represented in cemeteries.
- Timber **number of oaks** and **labour days** for an LBK house — derived from the Rössen Oerlinghausen experiment, not LBK.
- Plot size per household in Bogaard's intensive-garden model, and Neolithic grain yields in kg/ha (used 500–1000 net).
- Hunter-gatherer band size, territory and density for the central European Mesolithic (used general ethnographic ranges).
- Red deer/roe/boar maximum λ, aurochs fecundity and behaviour, bear/beaver density — partly from general knowledge; the Białowieża recruitment (42 %/66 %/77 %) is the sourced base.
- Polish chocolate flint distances, Jistebsko amphibolite distances (derived from geography), start date of Abensberg-Arnhofen mining.
- Mohelnice well and Erkelenz-Kückhoven specifics (the doc already states them; I only re-confirmed Altscherbitz/Brodau/Eythra).
- Arrow loss rate in the wild, sickle blade lifespan, draw weights of Mesolithic/Neolithic bows.
- Clothing, hairstyles, body height: reconstruction only.

## 14. Sources

(URLs opened during this work; DOIs where I could confirm them.)

- Biermann, E. 2001. *Überlegungen zur Bevölkerungsgröße in Siedlungen der Bandkeramik.* Rheinland-Archäologie — https://web.archive.org/web/20180929191823/http://www.xn--rheinland-archologie-ozb.de/biermann2000c.pdf
- Bocquet-Appel, J.-P. 2011. *When the world's population took off: the springboard of the Neolithic Demographic Transition.* Science 333:560 — doi:10.1126/science.1208880
- Bogaard, A. et al. 2013. *Crop manuring and intensive land management by Europe's first farmers.* PNAS 110:12589 — doi:10.1073/pnas.1305918110
- Bollongino, R. et al. 2013. *2000 years of parallel societies in Stone Age Central Europe.* Science 342:479 — https://www.ucl.ac.uk/life-sciences/sites/life_sciences/files/Bollongino_Sci13_parallel_societies.pdf
- Bentley, R.A. et al. 2012. *Community differentiation and kinship among Europe's first farmers.* PNAS 109:9326 — doi:10.1073/pnas.1113710109
- Broughton, R.K. et al. 2021. *Long-term woodland restoration on lowland farmland through passive rewilding.* PLoS ONE — https://pmc.ncbi.nlm.nih.gov/articles/PMC8208563
- Coudart, A. / Hachem, L. (EXARC 2013). *The Reconstruction of the Danubian Neolithic House…* — https://exarc.net/issue-2013-3/ea/reconstruction-danubian-neolithic-house-and-scientific-importance-architectural-studies
- Drobyshev, I. & Niklasson, M. 2010. *How old are the largest southern Swedish oaks?* Ecol. Bull. 53 — https://www.dendrochronology.se/wp-content/uploads/2021/03/drobyshev__niklasson_2010.pdf
- Ebersbach, R. & Schade, C. 2004. *Modelling the intensity of Linear Pottery land use — the Mörlener Bucht.* — https://web.archive.org/web/20070927045403/http:/pages.unibas.ch/arch/archbiol/pdf/Ebersbach2004.pdf
- EUFORGEN technical guidelines for *Quercus robur/petraea* and *Tilia* — https://www.euforgen.org/
- EXARC 2015. *Field trials in Neolithic woodworking — (re)learning to use Early Neolithic stone adzes.* — https://exarc.net/issue-2015-2/ea/field-trials-neolithic-woodworking-relearning-use-early-neolithic-stone-adzes
- Forests 2023, 14:202. *Tree felling with stone axes: pre-bending matters but feller sex does not.* — https://www.mdpi.com/1999-4907/14/2/202
- Fraser, R.A., Bogaard, A. et al. 2013. *Integrating botanical, faunal and human stable carbon and nitrogen isotope values… LBK Vaihingen an der Enz.* World Archaeology 45:492 — doi:10.1080/00438243.2013.820649
- Fuller, T.K., Mech, L.D., Cochrane, J.F. 2003. *Wolf population dynamics.* In *Wolves* — https://wrrb.ca/sites/default/files/Fuller%202003.pdf
- Galeta, P. & Bruzek, J. 2009. *Demographic model of the Neolithic transition in Central Europe.* Documenta Praehistorica 36 — https://journals.uni-lj.si/DocumentaPraehistorica/article/download/36.8/1771
- Gelabert, P. et al. 2024. *Social and genetic diversity in first farmers of central Europe.* Nat. Hum. Behav. — doi:10.1038/s41562-024-02034-z
- Gehlen, B. 2017. *Mesolithic burials / LBK graves with snail shell adornments.* — https://crc806db.uni-koeln.de/data/D/D1/Gehlen_MesoBurials_Halle_2017.pdf
- Gidden, K. 2016. PhD thesis, Cardiff (LBK settlement in the Lower Rhine) — https://orca.cardiff.ac.uk/id/eprint/91118/1/2016giddenshphd.pdf
- Griffiths, S. & Robinson, E. 2017. *The 8.2 ka BP Holocene climate change event and human population resilience.* — https://clok.uclan.ac.uk/20621/
- Gronenborn, D., Strien, H.-C., Lemmen, C. 2017. *Population dynamics, social resilience strategies and adaptive cycles in early farming societies of SW Central Europe.* Quat. Int. — https://www.hereon.de/imperia/md/content/hzg/zentrale_einrichtungen/bibliothek/journals/2017/gronenborn_34774.pdf
- Gurven, M. & Kaplan, H. 2007. *Longevity among hunter-gatherers.* Pop. Dev. Rev. 33:321 — https://www.gurven.anth.ucsb.edu/sites/secure.lsit.ucsb.edu.anth.d7_gurven/files/sitefiles/papers/GurvenKaplan2007pdr.pdf
- Holst, D. 2010. *Hazelnut economy of early Holocene hunter-gatherers (Duvensee).* J. Archaeol. Sci. 37:2871 — doi:10.1016/j.jas.2010.06.028
- Jędrzejewski, W. et al. 2000. *Prey selection and predation by wolves in Białowieża Primeval Forest, Poland.* J. Mammalogy 81:197 — http://www.velkeselmy.cz/knihovna/b/rok2000/Jedrzejewski_et_al_2000_Prey_selection_and_predation_by_wolves_in_Bialowieza_Primeval_Forest,_Poland.pdf
- Jędrzejewski, W. et al. 2002. *Kill rates and predation by wolves on ungulate populations in Białowieża Primeval Forest.* Ecology 83:1341 — doi:10.1890/0012-9658(2002)083[1341:KRAPBW]2.0.CO;2
- Kuijper, D.P.J. et al. 2010. *Bottom-up versus top-down control of tree regeneration in the Białowieża Primeval Forest.* J. Ecol. 98:888 — doi:10.1111/j.1365-2745.2010.01656.x
- Lipson, M. et al. 2017. *Parallel palaeogenomic transects reveal complex genetic history of early European farmers.* Nature 551:368 — doi:10.1038/nature24476
- Brunn 2 study. 2019. *Interactions between earliest Linearbandkeramik farmers and central European hunter gatherers…* Sci. Rep. — doi:10.1038/s41598-019-56029-2 (first author not checked) — https://pmc.ncbi.nlm.nih.gov/articles/PMC6925266
- Masclans, A., Hamon, C., Jeunesse, C., Bickle, P. 2021. *A sexual division of labour at the start of agriculture?* PLoS ONE 16:e0249130 — doi:10.1371/journal.pone.0249130
- Meyer, C. et al. 2015. *The massacre mass grave of Schöneck-Kilianstädten…* PNAS — doi:10.1073/pnas.1504365112
- Meyer, C. et al. 2018. *Early Neolithic executions indicated by clustered cranial trauma in the mass grave of Halberstadt.* Nat. Commun. 9:2472 — doi:10.1038/s41467-018-04773-w
- Monumente 2006. *Wie baute man ein Haus vor 6000 Jahren?* — https://www.monumente-online.de/de/ausgaben/2006/6/wie-baute-man-ein-haus-vor-6000-jahren.php
- Nowak, K. 2008. *Approaching Linear Pottery economics — distribution and supply of amphibolite adzes.* — http://archiv.ub.uni-heidelberg.de/propylaeumdok/513/1/11_07_nowak_adzes.pdf
- Pons, J. & Pausas, J.G. 2007. *Acorn dispersal estimated by radio-tracking.* Oecologia 153:903 — https://www.uv.es/777DBUnMiI!Mhk=/papers/PonsPausas2007-Oecol_acorn-dispersal.pdf
- Shennan, S. et al. 2013. *Regional population collapse followed initial agriculture booms in mid-Holocene Europe.* Nat. Commun. 4:2486 — doi:10.1038/ncomms3486
- Tegel, W. et al. 2012. *Early Neolithic water wells reveal the world's oldest wood architecture.* PLoS ONE 7:e51374 — doi:10.1371/journal.pone.0051374
- Zini, V., Wäber, K., Dolman, P.M. 2019. *Habitat quality, configuration and context effects on roe deer fecundity.* PLoS ONE 14:e0226666 — doi:10.1371/journal.pone.0226666
- International Association for Bear Research & Management, *Ursus arctos* — https://www.bearbiology.org/the-eight-bear-species/ursus-arctos-brown-bear
- Secondary pages used ([W]): de.wikipedia *Linearbandkeramische Kultur*, *Rijckholt-Feuerstein*, *Feuersteinbergwerk von Abensberg-Arnhofen*; en.wikipedia *Linear Pottery culture*, *Talheim Death Pit*, *8.2-kiloyear event*, *Spondylus*, *Herxheim (archaeological site)*; wildlifeonline.me.uk (red deer ageing); howtorewild.co.uk (beaver); The Conversation (Schöneck summary); lithiccastinglab (arrow breakage); Bow International (Holmegaard).
