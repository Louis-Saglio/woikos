# Woikos art pipeline

Buildings are modelled by **Blender Python scripts** and exported as plain
COLLADA meshes plus PNG textures into the mod's `art/` tree, where ordinary
0 A.D. actor files pick them up. Nothing is modelled by hand in a GUI: a model
is a script, a rebuild is one command, a change is a reviewable diff.

```
tools/blender/<model>.py ──blender -b──▶ mod/art/meshes/structural/woikos/<model>.dae
   + woikos_art/ (shared kit)            mod/art/textures/skins/structural/woikos/<model>.png, _norm.png
                                         mod/art/actors/structures/woikos/<model>.xml   (hand-written)
tools/build_art.py                       rebuilds every model (and the hand-held props, lbk_tools)
tools/build_skins.py, build_actors.py, build_child.py   people: skins, actor XML, children (section Units)
tools/art-preview/preview.py             shows it in 0 A.D. and takes screenshots → docs/art/
```

## What exists

| Actor (path under `art/actors/`) | What | Triangles | Footprint (model frame) |
|---|---|---|---|
| `structures/woikos/longhouse.xml` | Linear Pottery (LBK) longhouse | 3 280 | walls 26 × 7 m, roof 27.8 × 8.7 m, ridge 6.6 m |
| `structures/woikos/fndn_longhouse.xml` | its foundation: the five post rows | 1 776 | same, posts up to 5.9 m |
| `structures/woikos/granary.xml` | thatched hut raised on six posts, with a ladder | 1 428 | platform 3.4 × 4.4 m, roof 4.6 × 4.9 m, ridge 4.7 m |
| `structures/woikos/pen.xml` | round wattle-fenced pen with a gate gap | 1 358 | circle of radius 5 m (gate gap 2.2 m) |
| `structures/woikos/palisade.xml` | 4 m segment of split-oak stakes | 748 | 4.0 × 0.7 m, 3.4 m high, tiles along Z |
| `structures/woikos/forager_camp.xml` | three domed hide-and-bark huts round a hearth, rack of hides, firewood, jars | 5 170 | about 8 × 8 m, huts 1.9 m high |
| `structures/woikos/founders_camp.xml` | settlers' camp on arrival: two lean-tos, a hearth under a tripod, bundles, Linear Pottery jars | 5 098 | about 10 × 10 m |
| `structures/woikos/work_camp.xml` | bark-roofed wattle lean-to, woodpile, chopping block, small fire | 2 286 | about 6 × 6 m |

Longhouses also use two ground decals (`props/structures/woikos/longhouse_ground.xml`:
trampled earth and the two clay pits beside the long walls; `pen_ground.xml`).
For comparison a vanilla house is 1 000–4 000 triangles.

![longhouse](art/longhouse_corner.png)

| | |
|---|---|
| ![](art/longhouse_front.png) | ![](art/longhouse_side.png) |
| ![](art/longhouse_back.png) | ![](art/longhouse_top.png) |
| ![](art/longhouse_frame_corner.png) | ![](art/granary_corner.png) |
| ![](art/pen_corner.png) | ![](art/palisade_corner.png) |

Every screenshot shows a vanilla female citizen (1.7 m) for scale, with the
building placed at the game's default placement angle (3π/4).

## Units

People are **not** modelled from scratch: 0 A.D.'s skeletal citizens come with some forty animations
(walk, run, idle, gather, build, fight, die, carry) that only fit its skeleton, and rebuilding that is
months of work. A Woikos person is the vanilla body **re-dressed**: vanilla mesh, vanilla animations, new
textures (repainted from the vanilla ones, same UV layout) and new props (tools modelled in Blender).
Everything is generated and reproducible (`tools/build_skins.py`, `tools/blender/lbk_tools.py`,
`tools/build_child.py`, `tools/build_actors.py`).

![farmers](art/farmers_row_close.png)

Left to right: vanilla woman (for scale), farmer man, farmer woman, axe man, adze woman, adze man, boy, girl.

![foragers](art/foragers_row_close.png)

Vanilla woman, farmer archers (man, woman), forager archers (man, woman).

### Actor contract

Simulation templates point a `VisualActor` at these files; `{phenotype}` is substituted by the engine from
`Identity/Phenotype` (`male` or `female`), e.g. `<Actor>units/woikos/lbk/axe_{phenotype}.xml</Actor>`.

| Actor (under `art/actors/`) | Who | Holds | Animations |
|---|---|---|---|
| `units/woikos/lbk/unarmed_{phenotype}.xml` | farmer, everyday clothes | nothing; flint knife to fight or butcher | walk, run, idle, carry (food, wood, timber, stone, clay, meat), gather (tree, grain, fruit, rock, pit, meat), build, melee (knife), die |
| `units/woikos/lbk/bow_{phenotype}.xml` | farmer archer | elm self-bow, bark quiver, arrow | the same plus ranged attack (vanilla archer's) |
| `units/woikos/lbk/axe_{phenotype}.xml` | farmer with stone axe | polished stone axe | the same, melee with the axe swing |
| `units/woikos/lbk/adze_{phenotype}.xml` | farmer with shoe-last adze | shoe-last adze (Schuhleistenkeil) | the same, melee with the adze |
| `units/woikos/lbk/child_{phenotype}.xml` | child | nothing | idle, walk, run, die only |
| `units/woikos/forager_{phenotype}.xml` | Mesolithic hunter-gatherer | bow, quiver | as `bow_*`; furs instead of linen |

What a template has to set: `Identity/Phenotype` = `male` or `female`, and one `VisualActor/Actor` per role.
Nothing else: the actors work with any UnitAI that uses vanilla's animation names. The names they answer to
are Woikos' resource names: `carry_food`, `carry_wood`, `carry_timber`, `carry_stone`, `carry_clay`,
`carry_meat`; `gather_tree` (axe, for wood and timber), `gather_grain` (the adze hafted long, as a hoe),
`gather_fruit`, `gather_rock` and `gather_pit` (antler pick), `gather_meat` (knife), `build`, `attack_melee`,
`attack_ranged`, `attack_slaughter`, `attack_capture`, `approach_*`, death. Children have no tools and no
fights: if a template lets them gather, they just stand still while "working".

### Prop points used (vanilla skeleton)

`head` (hair and face), `weapon_R` (adze, axe, knife, pick, hoe, carried bundles, the arrow while the bow is
ready), `weapon_L` (axe while felling), `weapon_bow` (bow), `back` (quiver, basket of food), `root` (berry
basket), `projectile` / `loaded-projectile` (arrows: vanilla's, set by vanilla's ranged variant). Every
variant lists the attach points it empties; otherwise the previous tool would stay in the hand.

### What is reused from vanilla, what is new

| | Vanilla | New |
|---|---|---|
| Body meshes | `m_tunic_short`, `f_dress`, `f_naked` (skeleton, skinning, prop points) | |
| Animations | all (`biped/citizen`, `gatherer`, `infantry/axe`, `archer`, `knife`, death) | |
| Variants | `attack_capture`, `gather_fruit`, `gather_praise`, `approach_fruit/praise`, build, death, archer movement | `art/variants/woikos/biped/`: gather, approach, carry, attack variants with Woikos tools; child variants |
| Heads | vanilla head meshes and faces | dark Neolithic hair (`props/units/heads/woikos/`) |
| Clothing textures | layout and weave of germ/`tunic_legwraps`, `dress_female_01`, `furs_01`, hele/`tunic_fur_01` | recoloured: undyed linen (3 shades), hide leggings and shoes, red-deer / aurochs / roe fur; woven hem band tinted by the owner's colour; no plaid, no dyes |
| Props | arrow, basket, mallet, wood and stone shuttles | adze, hoe, axe, knife, pick, bow, quiver (`tools/blender/lbk_tools.py`, 290-490 triangles each) |
| Children | | scaled copies of body, heads and seven animations (below) |

Removed from vanilla's look: helmets, shields, spears, swords, the iron axe, pick and dagger of the gather
variants, mail and padded armour, dyed and plaid cloth.

### Choices

- **Skins.** Linen is undyed because dyes are not attested for the LBK; leggings, shoes and straps are tanned
  hide. The player colour is a woven band at the hem of tunic and dress (alpha 0 in the texture), so owners
  read at RTS distance without dressing everyone in a team colour. Foragers wear fur in brown shades; fur,
  bare skin and the bow tell them apart from farmers.
- **Tools** (RESEARCH.md section 11): the *Schuhleistenkeil* is a long narrow polished blade lashed
  crosswise on the knee of a bent haft (an adze, not an axe); hafted long it is the hoe of `gather_grain`
  (LBK adzes were used for tilling too). The stone axe has a wooden head with the celt through it; the flint
  knife a wooden grip; the pick is a red-deer antler with a bent brow tine; the bow is an elm self-bow with
  a flat belly and broad limbs (Holmegaard type), 1.4 m; the quiver is bark and hide. Props are modelled in
  metres, scaled by 2.24 (the skeleton's scale: a 1.72 m person is 3.85 mesh units) and share one 512 px
  atlas (`lbk_tools.png`).
- **Children.** 0 A.D. has no child, and an actor cannot be scaled. But the engine loads `.pmd` meshes and
  `.psa` animations directly when there is no `.dae` source, and both are small binary formats. So
  `tools/build_child.py` multiplies every vertex, bone translation, prop point and animation translation key
  of the vanilla files by 0.62 (rotations and skin weights stay), and the heads by 0.85: a child of about
  1.07 m with a relatively big head, with seven animations copied (idle, walk, run, two deaths). It works
  on the unchanged skeleton, with no engine change. The price: the files in `art/animation/woikos/child/`
  and `meshes/skeletal/woikos/` are derivatives of vanilla data (CC-BY-SA, see below) and must be
  regenerated if vanilla changes its meshes.

![child walking](art/walk_walk_lbk_child_male.png)

### In action

`tools/art-preview/preview.py --scene work|fight|walk` puts *real units* (vanilla templates with only the
actor replaced) on the map next to a tree, a bush, a rock, a field, a foundation or a dummy enemy, gives
them orders and photographs them (`tools/art-preview/scenes.py`).

| | |
|---|---|
| ![](art/work_tree_lbk_axe_male.png) felling (axe) | ![](art/work_stone_lbk_unarmed_male.png) digging (antler pick) |
| ![](art/work_fruit_lbk_unarmed_female.png) foraging (back basket) | ![](art/work_build_lbk_adze_male.png) building |
| ![](art/fight_axe_lbk_axe_male.png) melee (axe) | ![](art/fight_adze_lbk_adze_female.png) melee (adze) |
| ![](art/fight_bow_lbk_bow_male.png) farmer archer | ![](art/fight_bow_forager_male.png) forager archer |

### Camps

| | |
|---|---|
| ![](art/forager_camp_corner.png) forager camp | ![](art/founders_camp_corner.png) founders' camp |
| ![](art/work_camp_corner.png) work camp | ![](art/founders_camp_top.png) founders' camp from above |

The camps share one atlas (`structural/woikos/camps.png`: hide, player-coloured hide, bark shingles, wattle,
posts, soot, fire-cracked cobbles, log ends, Linear Pottery ware with incised bands, sack cloth) and one set
of parts (`tools/blender/woikos_art/camps.py`: domed hut, lean-to, hearth, jar, bundle, woodpile, rack), each
with a ground decal of trampled earth and ash. The player colour is on one hut band of the forager camp and
one lean-to hide of the founders' camp. Obstruction sizes for the templates: 7 × 7, 9 × 9 and 5 × 5 m.

### Known weaknesses

- **Bodies are vanilla's**: Celtic faces and builds (broad shoulders), one body type per sex, boys with the
  vanilla bearded faces. The look is a *re-dress*, not a re-model.
- The textures are recolourings of vanilla's 256 px layouts, not hand paintings: the V-straps, belts and
  leg wraps are vanilla's; fur and linen are less rich than an artist's.
- The bow is a rigid mesh: the limbs do not flex in the draw animation (vanilla's bow is skinned). Arrows in
  the hand and in flight are vanilla's.
- The felling and farming poses are vanilla's, made for a longer axe and a long hoe: the short adze-hoe
  looks small in the farming animation.
- Children are scaled adults (adult proportions at small size) and have no work animations.
- Camps: 2 300 – 5 200 triangles (vanilla houses 1 000 – 4 000), hide and bark are procedural; the huts have
  a dark interior seen through the door but no real interior. The founders' tripod jar rests on the ground.
- Units in field shots are seen through the wheat as player-coloured silhouettes (the engine's occlusion
  outline); screenshots are 1280 × 720 with a 160-colour palette.

### Attribution

0 A.D.'s art is CC-BY-SA 3.0 (Wildfire Games and contributors). The skeletal textures under
`textures/skins/skeletal/woikos/` are recoloured from 0 A.D. 0.28 textures (`germ/tunic_legwraps_01`,
`germ/dress_female_01_01`, `germ/furs_01`, `hele/tunic_fur_01`); the child meshes, animations and heads
(`meshes/skeletal/woikos`, `animation/woikos/child`, `meshes/props/woikos/child_*.pmd`) are scaled copies of
0 A.D.'s `m_tunic_short`, `f_dress`, citizen and death animations and four head meshes; the clay-pit
cursor (`textures/cursors/action-gather-pit.png`) is 0 A.D.'s rock cursor recoloured. All are distributed
under CC-BY-SA 3.0, like 0 A.D.'s art. Nothing from 0 A.D.'s art is committed unchanged; the scripts read it
from the installed game.

## Conventions

**Axes.** In Blender: X = width, **Y = length**, Z = up; 1 unit = 1 m; the
model is centred on the origin with the ground at z = 0. The COLLADA exporter
writes `Y_UP` and the engine's converter maps Blender (x, y, z) to the game's
model space (x, z, y): **Blender's Y is the game's Z**.

**Front.** Author the front (door, ladder, gate) at **+Y**. The engine draws
every model turned by half a turn (`CCmpPosition::GetInterpolatedTransform`
uses `rotY + π`), so `woikos_art.model.main` rotates the finished mesh by π
about Z before export. Net effect in game: the front faces the direction the
entity faces. At the game's default placement angle (3π/4) the door of the
longhouse looks south-east, and the plank wall north-west. In template or
map terms: *an entity with rotation `r` has its front towards `(sin r, cos r)`
in the world's (x, z)*. (Beware `rmgen`'s random-map scripts: they take an
angle from the X axis and convert it with `π/2 − angle`.)

**One mesh, one material, one atlas.** The engine's converter accepts a single
`<triangles>` group: one material, hence one texture atlas per model, and at
most 65 535 vertices. Positions, normals and one UV set are required.

**Texture atlas.** A square PNG (256–1 024 px; 1 024 for the longhouse, 512 for
the small buildings) divided into named rectangular regions with a 6 px
gutter. Region names are shared across models: `thatch` (roof, straw running
down the image), `ridge`, `butts` (cut ends of straw at the eaves),
`underside`, `daub`, `planks`, `post`, `hide`, `dark`, `wattle`, `oak`.
Regions the model repeats along a surface are painted tileable horizontally
(the roof reuses its thatch tile four times along the ridge: *UV tiling by
segments*). About 70–150 px per metre.

**Textures** (`textures/skins/structural/woikos/`):

- `<name>.png`: RGB colour; **alpha is the player-colour mask** (255 = keep,
  0 = multiplied by the owner's colour, see `shaders/glsl/model_common.fs`). The
  longhouse's painted ochre zigzag under the eaves and the door hide are tinted
  this way, and nothing else is.
- `<name>_norm.png`: tangent-space normal map (OpenGL convention), made from
  the height field the painters return.
- `specTex` is vanilla's `null_black.dds` (matte; no spec maps).
- No `textures.xml` is needed: vanilla's `art/textures/textures.xml` already
  tells the engine to convert every PNG to DXT5 with mip-maps, `*_norm*.png`
  as normal maps. The converted `.dds` are cached by the engine at first load.
- Decals are RGBA with a real alpha (opacity over the terrain) and use the
  `terrain_norm_spec.xml` material.

**Material.** `player_trans_norm_spec.xml` (player colour + normal map). The
parallax variant used by the vanilla longhouse is left out: it costs more and
a painted normal map is enough at this detail.

**Actors.** Hand-written XML, same shape as vanilla's: one `<variant>` with
`<mesh>`, `<props>` (the ground decal) and `<textures>`, an `alive` /
destruction group using the stock `structures/destruction_*.xml` variants, and
for foundations the `Idle`/`scaffold` group with `particle/construction_dust.xml`.
Simulation templates refer to actors by path relative to `art/actors/`, e.g.
`<Actor>structures/woikos/longhouse.xml</Actor>`, and
`<FoundationActor>structures/woikos/fndn_longhouse.xml</FoundationActor>`.
(The granary, pen and palisade reuse vanilla foundations, `structures/fndn_3x3.xml`
and similar, until they get their own.)

## Rebuilding

```sh
tools/build_art.py                 # every tools/blender/*.py that ends with main(MODEL)
tools/build_art.py longhouse pen   # some of them
tools/build_art.py --blend-dir /tmp/blends granary   # also keep the .blend scenes to look at
# or one model by hand:
blender -b --factory-startup --python tools/blender/longhouse.py -- --out mod/art
tools/build_cursors.py             # cursors vanilla lacks: action-gather-pit (rock cursor tinted clay)
```

Every resource subtype needs an `art/textures/cursors/action-gather-<subtype>` cursor (png + hotspot
txt): the GUI asks for it when a selected gatherer points at the resource, and a missing one crashes
the engine in SDL right after logging `Can't load hotspot for cursor`.

The driver starts Blender with a minimal `PATH`: with a Python virtualenv
first on `PATH`, Blender picks that interpreter's standard library and dies
with `No module named 'math'`. Needs Blender ≥ 4.1 (custom normals API),
numpy and Pillow (both bundled with Blender).

Builds are deterministic (all noise is seeded), so a rebuild without a change
leaves `git status` clean.

## Previewing in game

```sh
tools/art-preview/preview.py longhouse                  # all shots of a preset
tools/art-preview/preview.py pen --shots overview,top
tools/art-preview/preview.py --actor structures/woikos/pen.xml --angle 0
tools/art-preview/preview.py longhouse --keep-open --hold-ms 600000   # keep the game up to look around
tools/art-preview/preview.py people --row units/britons/citizen_female.xml units/woikos/lbk/axe_male.xml   # a row of actors
tools/art-preview/preview.py --scene work|fight|walk     # real units at work (see Units)
```

It builds a throwaway HOME under `$TMPDIR/woikos-art-preview` with the Woikos
art (a copy of `mod/art` under a generated `mod.json`) and the
`woikos-art-preview` mod of `tools/art-preview/mod`: a flat random map
that places `actor|<path>` entities (bare actors, no gameplay) and vanilla
units for scale, plus a GUI "director" that moves the camera through the shots
and prints `[ARTPREVIEW] shot <name>` when the picture is steady. The script
then screenshots the game window with `grim` and reads the engine's
`interestinglog.html` for errors. Screenshots are downscaled to 1280×720 with
a 160-colour palette before they are written (`--full-size` to skip).

Things learned the hard way, so that nobody has to again:

- The engine honours `XDG_*_HOME` before `$HOME`: unset them for the test game.
- A game with no unit of the player shows a black map (fog of war):
  `-autostart-visibility=revealed`.
- The camera refuses to go below 16 m or closer than 50 m unless
  `-conf=view.height.min:1 -conf=view.zoom.min:5` (and the pitch is limited
  to 28–60° without `view.rotate.x.min/max`).
- `SetCameraData` takes the camera *position*, not the pivot.
- On Hyprland ≥ 0.55 window control is Lua: `hyprctl dispatch
  'hl.dsp.window.float({ action = "set", window = "address:0x…" })'`.
  The preview floats and resizes the game window so shots have a fixed size.
- The vanilla art in the `0ad` source tree is Git-LFS stubs; only XML is real
  there. The installed `public.zip` only holds the engine's cached `.pmd` and
  `.dds`.

## Adding a model

1. Copy the closest `tools/blender/<model>.py`. Declare `REGIONS` (atlas
   rectangles, at least 12 px apart), a `paint(atlas)` that fills them with the
   painters of `woikos_art/materials.py` (add one there if a new material is
   needed: it takes `(h, w)` and returns colour, height and optionally a
   player mask) and a `build(atlas) -> MeshBuilder` that describes the shape.
   End the file with `MODEL = Model(...)` and `main(MODEL)`.
2. Shape: `MeshBuilder` (`woikos_art/geometry.py`) offers quads, parametric
   `grid`s (displaced with `smooth_noise` to get hand-made unevenness), `box`,
   `post`, `beam`, convex `prism_xz`; `woikos_art/parts.py` has the pieces shared by
   several houses: `GabledRoof`/`gabled_roof` (thatch, eaves, ridge, gable
   overhang), `daub_wall`, `gable_end`, `plank_gable_end`, `posts_along`.
   Faces are counter-clockwise seen from outside; `outward_from=` fixes the
   winding of convex solids. Shape and texture are separate: `atlas.uv(region,
   u0, v0, u1, v1)` returns the UV rectangle to give a face.
3. `tools/build_art.py <model>`; write `mod/art/actors/structures/woikos/<model>.xml`
   from an existing one.
4. Add a preset (actor, scale units, shots) in `tools/art-preview/preview.py`
   and run it; read the screenshots, iterate.
5. Add the model to the table above; commit meshes and textures along with the
   scripts (they are the build output the game needs, so they are tracked).

## Choices and findings

- **COLLADA writer.** Blender 5 has no COLLADA exporter. `woikos_art/collada.py`
  writes the minimal COLLADA 1.4.1 the converter wants (welded vertices, one
  index stream, `Y_UP`). It was checked in game: the converter accepts it
  with no warning (`interestinglog.html` is empty). As a cross-check, the
  glTF → `assimp export model.glb model.dae` route also works: the granary
  exported that way (Blender glTF export, then assimp) loads and renders
  identically. The own writer was kept because it is one step, has no
  dependency beyond Blender, and guarantees the single-material,
  single-geometry shape the converter needs.
- **PNG, not DDS.** Textures ship as PNG and are converted (and cached) by the
  engine, as vanilla's normal maps are.
- **Winding.** The converter mirrors Z to get to the game's left-handed system
  and does not reorder triangles; counter-clockwise Blender faces come out
  front-facing.

## Limits of the current art (honest assessment)

The shapes are right: proportions, scale against units, roof pitch, rows of
posts, door, pits and the construction frame read as a believable LBK
longhouse, and the pipeline renders in game without engine errors. The
weaker side is **surface richness**. Vanilla 0 A.D. buildings are hand
painted by artists in 2048 px atlases with baked ambient occlusion and
hand-placed detail (door leaves, shutters, lintels, cracks that follow
the structure); these are procedural noise fields, so they look
cleaner and more uniform than vanilla at close zoom, and the thatch is
the part that betrays it most. At the default RTS distance the silhouette
and colour carry the picture and the difference shrinks. Other known gaps:

- the painted player-colour bands are small and sit under the eaves in
  shadow: team colour is more legible from the door end (hide curtain) than
  from the side;
- no animation or smoke (a hearth smoke particle at the ridge would help);
- the granary is hypothetical and small (3.4 m platform) next to a 26 m
  longhouse; scale it up in the actor if gameplay needs a more visible target;
- the pen's hay heap and trough are placeholders; the pit decals of the
  longhouse are flat paintings with a normal map, not real depressions;
- the three small buildings use vanilla foundations and a vanilla dirt decal.
