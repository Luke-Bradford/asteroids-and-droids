# HOWTO: UVs, baking, GLB UV sets, baked light (Blender 5.3.1 script -> Godot 4.8)

Notes from trying each thing out on an RTX 2080 Ti, with what was measured. The game's own scripts that use them: `game/tools/blender/pages.py`
(unwrapping), `bake.py` (baking) and `fitted.gd` (reading them back). Small test scripts named `try/...` below were not kept.

## (a) Baking a procedural material on the GPU  -- WORKS (OptiX and CUDA, with Bevel and AO nodes)

Code: `try/bakelib.py` (`skin()` = worn painted steel, `target`, `emit`, `bake`, `save`), same-mesh run `try/a4.py`, high-to-low `try/a6.py`.

```python
p=bpy.context.preferences.addons['cycles'].preferences       # --factory-startup has NO gpu chosen
p.compute_device_type='OPTIX'; p.get_devices()                # get_devices() is what fills the list
for d in p.devices: d.use = d.type=='OPTIX'
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='GPU'
s.cycles.samples=16; s.cycles.use_adaptive_sampling=False; s.cycles.use_denoising=False
# the target: an Image Texture node in EVERY material of the baked object, selected AND active, not linked to anything
bpy.ops.object.bake(type='NORMAL', margin=16, margin_type='EXTEND', use_clear=True)    # same mesh
bpy.ops.object.bake(type='NORMAL', margin=16, margin_type='EXTEND', use_clear=True,    # high to low
    use_selected_to_active=True, use_cage=True, cage_extrusion=.01, max_ray_distance=.03)  # low = active, high = also selected
```

| 4096 x 4096, 90 parts (timed while other agents also used the GPU, so expect less) | bake | save PNG |
|---|---|---|
| normal, 16 samples (Bevel 8 + Bump) | 22 s | 1.2 s |
| albedo by emission, 8 samples (Bevel + AO 16) | 10 s | 0.8 s |
| AO + roughness + metal in one image, 8 samples | 10 s | 0.9 s |
| **whole script: model, UVs, three maps, saved** | **46 s** | |

About 7 to 15 s of each 4K bake is fixed cost (1 sample costs nearly the same as 4), so: few bakes, packed channels, and 16
samples is cheap. 1K maps take 2 to 5 s: tune at 1K, bake at 4K. CUDA was a little slower (28 s against 22 s at 16 samples).
Turning Cycles tiles off changed nothing I could measure.

**Rules proved by the pictures**
- **Albedo: never `DIFFUSE` + `{'COLOR'}` for metal.** It gives diffuse colour only, so bare steel bakes dark grey (mean 0.38
  against the true 0.45). Plug the colour into an Emission shader and bake `EMIT` (`with B.emit(mat, socket)`). This also bakes any
  mask, and packs AO/roughness/metal through one Combine Color. `ROUGHNESS` works but costs a whole bake for one channel.
- Albedo image: `is_data=False` (sRGB). Normal, ORM: `is_data=True`, or the values are bent.
- **Same-mesh Bevel node** rounds every hard edge AND draws a soft fillet where two separate parts meet, which reads as a weld.
  Free depth on cheap boxes: no high mesh needed. Set the Bevel radius in metres to what a real edge has (3 to 8 mm).
- Edge wear mask that works: `1 - dot(Bevel(radius 2 cm).normal, True Normal)`, times 3, plus noise, through a narrow Map Range.
- **High-to-low needs `use_cage=True`** when the low mesh has hard edges (no cage object needed: it makes its own). Without it 13 %
  of texels pointed backwards and edges were lost; with it 0.4 %.
- **`cage_extrusion` slightly more than the tallest detail, no more.** 1 cm was clean; 5 cm picked up neighbouring parts (18 % bad).
- **Bevelled high mesh must have weighted normals**, or its big flat faces bake as gradients: `high.modifiers.new('wn','WEIGHTED_NORMAL')`,
  `weight=100, keep_sharp=True`. This was plainly visible before and gone after.
- Triangulate the low mesh before baking, and export those same triangles.
- Buried faces bake to rubbish (olive patches) and bleed: cut them first with `uvlib.cull(me)`.
- Bake each part against its own high part only if parts sit closer than the cage distance.
- Make the target images with `alpha=False`; pixels outside the margin stay black and get into far mips, so use margin 16 at 4K, 8 at 2K.

### Better skins: bake in two stages  (idea from the scenario-labs skill, tested here)

`try/bakelib.py: freeze()`, run `try/h1.py`, picture `try/h_two.png` (left one-stage, right two-stage).
Bevel and AO nodes are noisy, and a threshold on a noisy value gives grey mush that MORE SAMPLES DO NOT CURE: the wear mask had 21 %
half-values at 8 samples and 23 % at 64. So: stage 1 bakes the raw signals (R = AO, G = bevel dot) once into a float image at 64 samples;
stage 2 reads that image where the nodes were and does all thresholds on clean values: 1.3 % half-values, the same as a 512-sample truth.
Chips and paint edges come out sharp instead of dusty.

4K: stage 1 25 s, then each final map 4.5 s. Normal 18 s. Whole machine 62 s. Changing colours or wear later needs only stage 2.

## (b) UV unwrapping many separate hard parts  -- WORKS

Use `uvlib.unwrap_all([objects], texels=4096, margin_px=8, shape='AABB')`. It is:

1. **Seams**: every edge sharper than 35 deg becomes a seam, then every closed tube (flat rings are left whole) gets ONE lengthwise cut on the side
   facing away from the viewer (`cut_seams`, 40 lines, finds islands whose Euler number is 0). No stock operator does the
   second step, and without it `unwrap` cannot lay a cylinder flat.
2. `uv.unwrap(method='ANGLE_BASED', margin=0)`
3. `uv.average_islands_scale()`  -> texel density identical on every island (spread measured 1.00..1.00)
4. `uv.align_rotation(method='AUTO')`
5. `uv.pack_islands(rotate=True, rotate_method='CARDINAL', shape_method='AABB', margin_method='ADD', margin=px/2/size)`

Works in `--background` with several objects in edit mode together: they share one sheet (4 objects, 160 parts, 0.16 s).

Measured (90-part machine of boxes, pipes, cones; and 60 awkward parts: gussets, L plates, flanges, half rings):

| recipe | parts | fill | islands | time | stretch |
|---|---|---|---|---|---|
| smart_project alone, 4 px margin | machine | 73.6 % | 535 | 0.04 s | 1.16, density 0.90..1.09 |
| smart + average + pack AABB | machine | 89.9 % | 535 | 0.06 s | 1.16 |
| **seams + ANGLE_BASED + average + pack AABB** | machine | **92.3 %** | 390 | 0.05 s | **1.00** |
| the same, CONCAVE | machine | 92.0 % | 392 | 5.8 s | 1.00 |
| the same, AABB | awkward | 48.0 % | 341 | 0.05 s | 1.00 |
| **the same, CONCAVE** | awkward | **62.0 %** | 341 | 1.9 s | 1.00 |
| the same, AABB / CONCAVE | machine, 400 parts | 81.4 / 81.4 % | 1787 | 0.1 / 6.3 s | 1.00 |

(2 px margin above. Real margins cost: 4 px gap 91.5 %, 8 px gap 88.0 %, 16 px gap 83.0 %.)

What this means
- `smart_project` is not awful, but it cuts pipes into slices (535 islands against 390: more seams to see) and leaves
  curved faces 16 % stretched. The seam recipe wins on every count and is as fast.
- AABB packing is as good as CONCAVE for boxy parts and 100 times faster. Use CONCAVE only for brackets, rings, arcs.
- `rotate_method='ANY'` never beat `'CARDINAL'`. Use CARDINAL: panel edges stay parallel to the texel rows, so lines bake clean.
- **Trap: `margin_method='FRACTION'` + CONVEX/CONCAVE** re-solves the packing many times: 11 s for CONVEX at 535 islands,
  and CONCAVE had not finished after about 2.5 minutes. Use `'ADD'`: after `average_islands_scale` it gave the asked 8 px gap at every
  model size tried (0.1x, 1x, 10x) and fills about 6 points more of the sheet than FRACTION for the same gap. (Skills say FRACTION is the only pixel-true one: not so here.)
- **Trap: `uv.unwrap` returns FINISHED when it fails** (closed shape with no seam): it keeps the old UVs. Set UVs to zero first, or check the area.
- **Trap: ANGLE_BASED shears what is long and thin.** A flat bar 9 m by 5 cm came out with its texture running aslant, like wood.
  `pages.py` now lays every flat island straight down itself, the longest edge of its OUTLINE level (a diagonal inside it wastes the page).
- **Trap: `method='MINIMUM_STRETCH'`** (often recommended as the modern choice) was the WORST here: 1.30 on the machine and
  3.14 on arcs. ANGLE_BASED and CONFORMAL both gave 1.00, because these shapes unroll exactly.
- Hidden faces: `uvlib.hidden(me)` finds faces buried in, or flat against, other parts (158 of 1128, 0.01 s). Deleting them first
  lifted density from 672 to 699 px/m here. Small gain on this model, larger when parts stack deeply. It needs outward normals.
- Density sum: `px/m = size * sqrt(fill / surface_area_m2)`. 88 % fill on 33 m2 of machine at 4K is 670 px/m, 1.5 mm a texel.
  A 20 m wall at that density needs 13K, so big surfaces need trim sheets or tiling plus a mask, not a unique bake.

## (c) Two UV sets through GLB into Godot 4.8  -- WORKS

Blender's glTF exporter writes UV layers **in list order**: first layer = TEXCOORD_0, second = TEXCOORD_1. Names, "active" and
"active render" do not matter (tested). They are written with no material on the mesh too. Godot reads:

| GLB | Godot mesh array | shader |
|---|---|---|
| TEXCOORD_0 (first layer) | ARRAY_TEX_UV | `UV` |
| TEXCOORD_1 (second layer) | ARRAY_TEX_UV2 | `UV2` |
| TEXCOORD_2 + 3 | ARRAY_CUSTOM0, packed as (u2, v2, u3, v3) | `CUSTOM0` in `vertex()`: hand it on through a varying |

- V is flipped on export (Blender .1 becomes .9) and that is right: a picture saved by Blender lines up in Godot with no change.
- **Trap: import setting `meshes/light_baking=2` (Static Lightmaps) throws your second UV set away** and writes its own unwrap
  (tested). Leave it at 1 (Static), which is the default, whenever UV2 is ours. 1 kept ours untouched.
- Tangents: do not export them. With `meshes/ensure_tangents=true` (default) Godot makes them; `ARRAY_TANGENT` was present.
- Make the layer order explicit in the script: create 'UVMap' first, 'Light' second. For a layer to be the one `uv.*` operators
  and the bake write to, set `me.uv_layers.active = layer` (or give `bake(uv_layer='Light')`).

## (d) Baking bounced light only, denoised, 16-bit float, BC6H in Godot  -- WORKS

Bake `try/d1.py`, denoise + save `try/d2.py` (`denoise(arr, path)`), seen working in Godot in `try/e_room.png` (bounce only: red
wall bleeding on to grey, no seams).

```python
i=bpy.data.images.new('light',1024,1024,alpha=False,float_buffer=True,is_data=True)   # float_buffer or it is 8 bit
s.cycles.samples=64; s.cycles.max_bounces=8; s.cycles.diffuse_bounces=6; s.cycles.sample_clamp_indirect=10
s.cycles.caustics_reflective=s.cycles.caustics_refractive=False
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT'}, uv_layer='Light', margin=8, margin_type='EXTEND', use_clear=True)
```
- `{'INDIRECT'}` WITHOUT `'COLOR'` = light arriving, own surface colour left out; direct light left out. In Godot, a white surface shows exactly
  this value, so: `EMISSION = ALBEDO * texture(light, UV2).rgb;` (times AO if you like). Real-time lamps then add the direct light.
- **Trap: `cycles.use_denoising=True` does nothing to a bake.** Same pixels with it on or off (tested). Denoise the image yourself:
  compositor `CompositorNodeImage -> CompositorNodeDenoise -> NodeGroupOutput`, render the scene to EXR. In Blender 5 the tree is a
  node group set on `scene.compositing_node_group`, with an 'Image' socket made on its interface; `scene.node_tree` is gone.
- Gain: 64 samples = 11.3 % error against 1024 samples; denoised = **3.0 %**, mean unchanged. 1024 x 1024: bake 1.8 s + denoise 1.1 s.
  1024 samples took 18 s and still had 3 % pixel-to-pixel noise, so the true gain is probably better. Use 64 to 256 samples + denoise.
- Save: `file_format='OPEN_EXR', color_mode='RGB', color_depth='16', exr_codec='ZIP'` through the scene's `image_settings` (render path).
  1.9 MB for 1K. `.hdr` through `image.save()` with `file_format='HDR'` also works (2.2 MB), a little less exact (0.6 % against 0.5 % after BC6H).

What Godot 4.8 made of them (read from the imported texture; 1K with mips):

| `.import` settings | result | size | error |
|---|---|---|---|
| EXR, compress/mode=0 (default, Lossless) | RGBH half float | 8.0 MB | 0 |
| **EXR, compress/mode=2, hdr_compression=1** | **BPTC_RGBFU = BC6H** | **1.33 MB** | 0.5 % |
| EXR, mode=2, hdr_compression=0 | RGBE9995, not block compressed | 5.3 MB | 0.1 % |
| HDR, mode=2, hdr_compression=1 | BC6H | 1.33 MB | 0.6 % |

- So both formats work: use EXR, `compress/mode=2`, keep `compress/hdr_compression=1`. `high_quality` changes nothing for HDR.
- Write the `.import` settings from the script (or `detect_3d/compress_to` decides later); set `mipmaps/generate=true`.
- Light sums agree between the programs: **a Blender sun of strength S equals a Godot DirectionalLight3D of energy S / pi** (`e_cycles.png`
  against `e_mach.png`: same picture). Bake with lamps scaled that way or the bounce will not fit the live lamps.
- **Lamp conversion, measured** (Godot `omni_attenuation`/`spot_attenuation` = 2, range far larger than the distance; the default
  attenuation 1 does not follow real falloff): Blender point or spot of P watts = Godot energy **P / 39.5** (4 pi^2). Blender AREA lamp of
  P watts, straight on = P / 9.87 (pi^2). Example: Godot spot energy 8 -> bake it as a 316 W spot. (`try/f1.py`, `try/gp/f.gd`)

## Real small bevels instead of a bake (for repeated kit parts and big pieces)  -- WORKS

`try/m1.py`. Modifiers in this order: Bevel (`limit_method='ANGLE'`, 35 deg, `width=.004`, 1 or 2 segments, `harden_normals=True`), then
`WEIGHTED_NORMAL` (weight 100, keep_sharp), then `TRIANGULATE` (`keep_custom_normals=True`); export with `export_apply=True`.
- The GLB kept the normals: 0 of about 640 big flat faces bent. With the bevel but no weighted normals ALL 1011 big faces were bent (the smeary, melted look).
- Cost for the 90-part machine: 3 432 triangles bare, 7 880 with one segment, 13 640 with two. One segment is enough at walking distance.
- Mark UV seams and unwrap BEFORE the bevel: afterwards the angles are too soft for the 35 deg rule.
- Use this where many copies share one tiling or trim texture; use the Bevel-node bake where the part has its own skin.

## Awkward high-to-low bakes: smallest good distance per texel  -- WORKS

Bake the normal at several cage distances with `margin=0`, and per texel keep the first (smallest) result whose blue is above 0.5. At 2K, five
passes took 6.4 s. Bad texels: 0.27 % at 2 mm, 12.8 % at 20 mm, 15.5 % at 40 mm; combined 0.14 %. Then grow the edges yourself. Code: `try/m1.py`.
Only worth it when no single distance suits all parts.

## Small checks worth copying

- **Compile shaders headless**: `load("x.gdshader").get_shader_uniform_list()` forces the compile and prints `SHADER ERROR`; `load()` alone says nothing (tested in 4.8).
- `LightmapGI.bake` cannot be called from a script in Godot 4.8 (tested: no such method): baking bounce in Cycles, as in (d), avoids that.
- A new Godot `Environment` uses the Linear tonemapper, and `ssao_light_affect` is 0, so SSAO darkens only ambient light.
- Judge flat faces with a sharp, shiny reflection moving across them: smears show there, not under soft light.
- Bevel widths in metres from the skills' cited artists: 3 mm on a small machine body, 1 mm on small parts, 5 to 10 mm furniture size, 15 to 30 mm on
  building-size edges. Every step, wall or groove must be wider than twice the bevel, or Blender shrinks every bevel on the object.
- Texel targets quoted: first-person world 1024 px/m, held item 2048. Neighbouring pieces may differ by 10 to 20 % unseen.
- Trim sheets: tile only along U, leave about 6 empty pixel rows between strips, U = metres along the edge / sheet width in metres; take U from the WORLD
  coordinate for mouldings so they run on across neighbouring modules. Keep marks that can be recognised (a dent, a stain) OUT of tiling
  textures and put them on decals, or every bay shows the same dent.
- Age in layers, oldest first: original finish, neglect (dirt at the foot, runs below fixings), later repairs as separate cleaner parts with their own material.

## Older halls: dressing them, and light in the air

Tried and measured on 28 December 2026 on the main hall (40 x 96 x 32 m, 618 standing pieces, 46 lamps' switches).

A hall made before there were skins has pieces painted by `kit/plate.gdshader`, which guesses where a thing would be worn, and a `VoxelGI`. It can
have what the wheel room has without being modelled again:

1. `dev/tell.gd` builds the hall in the game and writes down where every piece stands and what light hangs on which switch.
2. `tools/blender/dress.py` takes the hall's `.glb`, drops every face that cannot be seen from anywhere one can be (`heads` in
   `halls/dress.json`; about a quarter of them), lays the rest out on pages, finer near than far, and `bake.py` writes the marks. One minute, and
   half a minute a page. `Hall.dress(Fitted.new(name, folder))` puts them in place of the old ones by name. `as` in `dress.json` says which skin
   each old paint has become.
3. `tools/blender/place.py` puts the hall together again out of the game's own models, gives each lamp the game's own rule for how it falls off
   (checked at eight points for an omni and a spot: the same to three places), and for each switch by itself works out what comes off everything
   at points a metre apart, six ways each. All of the main hall takes 75 seconds and 46 MB.
4. `halls/air.gd` adds up the switches that are on, in one short compute shader, into one 3D texture, only when one changes or dims. Skins with
   `by_air`, and everything painted by `plate.gdshader`, read it. The `VoxelGI` goes.

Side by side in the wheel room, light from pages and light from the air at 0.6 m could not be told apart at a glance.

What went wrong on the way:
- With the unseen backs gone, sun came through the hull in stripes. Dressed pieces cast shadows from both sides.
- Pale grey on Metal046B under warm lamps is concrete to the eye. Painted frames are on Paint004.
- Paint004 with `bump` over 0.6 looks like brushed clay.

### The same for the crew's side: more than one hall, more than one air

- **Its own table.** `places[<set>].as` in `dress.json` overrides `as` for that set alone, so the commons can be cream and wool where the main
  hall is grey steel. `null` keeps the old paint: glass, screens, leaves, water and anything whose material is changed in play.
- **Strips that light by themselves.** A long lit strip is not lamps. Models named in `glow` are baked with their own emission, direct and
  bounced. Their real colour and strength must be in the model's material, or in what `tell.gd` writes down.
- **A lamp that is no hall's** (the bunk, the hob, the galley hood) has `set_meta("throws", [switch, full strength])`. A strength of 0 marks a
  stand-in light, which is only there for when nothing has been baked.
- **A moving sun** (the homes, which turn) is `suns: 24`: one switch for each 15 degrees, and the game mixes the nearest two.
- **Two airs at once.** `Air.settle(eye)` picks the nearest two places each frame, so a doorway does not go dark on one side. Nothing may point
  at a light volume that has been freed, so an empty slot holds a texture one dot across.
- **A strip close to a wall is a lamp too.** Points a metre apart cannot tell a shelf 0.3 m deep from the wall round it: with the strips only
  baked, the shelves under them were black. Each such strip has one small real lamp (`Commons._under`, the shelves, the lock, the watch).
- **`Air.rest`** is the little plain light a skin keeps with every switch off. Skins that read the air no longer see the ambient light of the
  world, and without this an unlit room is truly black. 0.018 in the commons; 0.05 there made everything flat.
- `OLD=1` shows the crew's side as it was before, for comparing.

What went wrong:
- **Dark bars along joints.** Blender's bake margin is written for each object in turn, over whatever is beside it. With islands two dots apart
  and a margin of eight, each piece ran over its neighbours. `bake.py` now bakes with no margin and spreads into empty page itself.
- The import must come between the skins and the light, or the light is worked out from the last skins but one.
- Fabric048 is a basket weave: on a padded desk it looks like little stones. Pads are on fabric_leather_02.

### A thing that has an inside and an outside: the tender

- **`OUTSIDE`** in a room's script names the pages that are out of doors. They are drawn with `kit/skin_outside.gdshader`: the planet's glow
  instead of a room's air, and no dust on ledges.
- **`SUN`** (which way, how strong, its colour) makes the second light the sun's, bounced only. The game's own sun falls in through the hatch
  and the window with its own edge; the air holds what comes off the floor it lands on.
- **`ob["aside"]`** is where a door stands while the light is worked out. Shut, no sun gets in at all.
- **What is felt is not what is seen.** `tender.py` keeps a plain hull and hold for collision, `dray.py` draws the rest. Leave the raised frame
  round a doorway in the plain one: small droids get hold of it.
- **Long pieces need cutting on all three axes** (`lay_out(..., cell=1.7, ways="xyz")`). Cut on one, a page was 11 to 40 % used.
- **Every build lays the pages out a little differently.** After any new build, bake all the marks again, or they land on the wrong piece.
- Each lit strip lamp costs about 0.6 ms at middling quality on an RTX 2080 Ti. Five was enough.
- fabric_leather_02 on a big pale quilt reads as peeling tile. Cloth linings are on Fabric063.

### A place with no light of its own: the Kettle

- **`s["dark"] = 1`** in a room's script: nothing burns in it, so only the marks are baked. No lamps, no stair, no grid of air. All its light is the lamp somebody
  brings, and what little the game burns there itself.
- **A lamp alone makes caves.** One spotlight in a real room lights the rest of it off the wall it falls on. `MillGame._echoes` puts one weak lamp without a shadow
  half way to where the beam lands. Put it on the wall itself and it burns a white ball there. It is on only in the Kettle and in the tender when she is dead.
- **`frost`** in `kit/skin.gdshader` is hoar on whatever a script says takes it (`MillAftRoom.TAKES`). Old frost, that never changes, is a mark (`rime1` to `rime4`).
- **A thing whose shape was right and only its skin was not** can be drawn by its old script with new paints: `kept()` in `aft.py`.

### Four ways a model goes wrong without an error

- **`parts.skin` always closes its rings.** An open outline handed to it (a deck edge, a turned-up sheet) gets one more face, straight from its last point
  back to its first. On the hall's deck that was a sheet at 45 degrees over the foot of every frame. Draw an open sheet with `track.along(p, mat, rows, up, smooth)`.
- **`loft` puts a lid on both ends** unless told `ends=False`. A window's rubber seal with lids is a black window, and `seen.only_seen` then throws away
  what stood behind it, because nobody could see it.
- **`dev/tell.gd` goes by name.** A piece in one hall whose name also stands in the great hall's set is left out of the air bake without a word. Give it a
  name of its own.
- **Dark binding on a pale quilt reads as tile grout.** `fit.quilt(..., tape=None)` sews the seams in the quilt's own cloth.

- **Trap: a set that was built again has every page laid out anew**, also the pages none of whose pieces changed. Baking only the page with the change
  puts the dirt of all the others in the wrong places (seen on `sides`, 31 December 2026). Bake every page of the set, then run `python tools/stale.py assets/models/<set>`.
