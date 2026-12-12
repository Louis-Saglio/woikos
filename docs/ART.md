# Woikos art pipeline

Buildings are modelled by **Blender Python scripts** and exported as plain
COLLADA meshes plus PNG textures into the mod's `art/` tree, where ordinary
0 A.D. actor files pick them up. Nothing is modelled by hand in a GUI: a model
is a script, a rebuild is one command, a change is a reviewable diff.

```
tools/blender/<model>.py ──blender -b──▶ mod/art/meshes/structural/woikos/<model>.dae
   + woikos_art/ (shared kit)            mod/art/textures/skins/structural/woikos/<model>.png, _norm.png
                                         mod/art/actors/structures/woikos/<model>.xml   (hand-written)
tools/build_art.py                       rebuilds everything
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
```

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
