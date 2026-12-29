# Real surfaces for the Harrow

Everything here is CC0 1.0: Poly Haven (photographs) and ambientCG (some photographs, much of it made in Substance;
the ones said to be photographed are). Fetch it all: `python game/tools/fetch_assets.py` puts each into
`game/assets/textures/<id>/` as `diff`, `nor` (OpenGL, +Y up, what Godot wants), `arm` (occlusion, roughness, metalness), and
`disp` and `alpha` where there is one. Raw downloads: `ambientcg/<id>/` and `polyhaven/<id>/` beside this file.

"metres covered" is the width of one repeat. "(source)" is the maker's own figure; "(judged)" is ours, from things of known
size in the picture (tread lugs, screw heads, a hand, tape width, paint sags): trust it to about a third either way.
Pictures: `sheet_surfaces_1.png`, `sheet_surfaces_2.png`, `sheet_imperfections.png`, `sheet_decals_1.png`, `sheet_decals_2.png`.
In them the left picture is the whole repeat (surfaces: lit by one lamp), the right one a 400-pixel piece at full size.

## Surfaces

All tile without a visible seam (measured: edge step within about 1.5 times the step between neighbouring pixels, but for the woven and quilted ones, whose seam falls on a thread or stitch).

| id | what it is | metres covered | pixels | files | mean colour (sRGB) / linear luminance | roughness | metal | use aboard |
|---|---|---|---|---|---|---|---|---|
| [concrete_floor_worn_001](https://polyhaven.com/a/concrete_floor_worn_001) | Grey floor paint, scuffed and scratched, semi-gloss | 3.0 (source) | 2048x2048 | diff, nor, arm, disp | 86,87,84 / 0.09 | 0.54 +/- 0.02 | 0.01 | TOP: worn painted decks, and the plain hull-grey coat of working walls (tint it) |
| [Plastic018B](https://ambientcg.com/a/Plastic018B) | Neutral grey coat with orange-peel skin, scuffs, dirty roughness | 0.5 (judged) | 2048x2048 | diff, nor, arm, disp | 120,120,120 / 0.19 | 0.43 +/- 0.11 | 0.01 | TOP: sprayed and powder-coated steel close up: lockers, casings, doors, droids (tint it) |
| [Paint004](https://ambientcg.com/a/Paint004) | Pale brushed enamel with sags and hairline cracks | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp | 194,227,232 / 0.72 | 0.56 +/- 0.05 | 0.00 | TOP for once-clean crew rooms, medical, galley walls (tint to cream) |
| [PaintedMetal012](https://ambientcg.com/a/PaintedMetal012) | White paint chipped to bare steel, a little rust | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp | 216,215,214 / 0.68 | 0.28 +/- 0.07 | 0.18 | TOP: chipped paint at doors, corners, hand height |
| [rusty_metal_sheet](https://polyhaven.com/a/rusty_metal_sheet) | Chalked grey-green paint with rust bleeding through; photographed | 2.0 (source) | 2048x2048 | diff, nor, arm | 120,111,86 / 0.16 | 0.82 +/- 0.05 | 0.00 | TOP: sun-chalked and faded coat, old outer hull. No disp (the source's is wrong) |
| [rusty_metal_04](https://polyhaven.com/a/rusty_metal_04) | Flaking grey paint over deep rust, hanging runs; photographed | 2.0 (source) | 2048x2048 | diff, nor, arm, disp | 92,77,67 / 0.08 | 0.70 +/- 0.10 | 0.21 | TOP: badly gone hull plate, bilges, intake |
| [rusty_metal_03](https://polyhaven.com/a/rusty_metal_03) | Yellow machine paint going to rust; photographed | 1.35 (source) | 2048x2048 | diff, nor, arm, disp | 134,88,22 / 0.12 | 0.81 +/- 0.03 | 0.00 | Old yellow plant: crane, hoists, sled, warning bands |
| [Metal055A](https://ambientcg.com/a/Metal055A) | Worn bare steel, wipe arcs and drag marks in the shine | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp | 190,191,190 / 0.52 | 0.27 +/- 0.04 | 1.00 | TOP: bare working steel: chutes, benches, rubbed rails |
| [Metal009](https://ambientcg.com/a/Metal009) | Machined or linished steel, fine straight lines | 0.5 (judged) | 2048x2048 | diff, nor, arm, disp | 146,149,152 / 0.30 | 0.47 +/- 0.04 | 1.00 | TOP: machined faces, shafts, flanges, rams. Turn the lines with the cut |
| [Metal038](https://ambientcg.com/a/Metal038) | Dull hot-rolled plate, fine pits, odd scratch | 0.8 (judged) | 2048x2048 | diff, nor, arm, disp | 96,98,98 / 0.12 | 0.37 +/- 0.01 | 1.00 | TOP: rolled plate and sections not painted |
| [Metal037](https://ambientcg.com/a/Metal037) | Galvanised steel, crystal spangle | 0.5 (judged) | 2048x2048 | diff, nor, arm, disp | 115,117,117 / 0.18 | 0.51 +/- 0.01 | 1.00 | TOP: ducts, cable trays, gratings, brackets |
| [Metal046B](https://ambientcg.com/a/Metal046B) | Blackened pitted iron | 0.5 (judged) | 2048x2048 | diff, nor, arm, disp | 64,64,64 / 0.05 | 0.35 +/- 0.03 | 0.83 | TOP: cast iron: housings, bollards, anvils, valve bodies |
| [Metal024](https://ambientcg.com/a/Metal024) | Grey steel with first rust | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp | 124,123,122 / 0.20 | 0.47 +/- 0.11 | 0.95 | Rust stage 1 |
| [rust_coarse_01](https://polyhaven.com/a/rust_coarse_01) | Whole plate evenly brown and pitted; photographed | 2.2 (source) | 2048x2048 | diff, nor, arm, disp | 101,59,33 / 0.06 | 0.78 +/- 0.06 | 0.01 | TOP: rust stage 3, dead steel |
| [Metal047B](https://ambientcg.com/a/Metal047B) | Brown tarnished copper | 0.5 (judged) | 2048x2048 | diff, nor, arm, disp | 110,82,67 / 0.10 | 0.45 +/- 0.05 | 0.87 | TOP copper aboard in dry air: bus bars, pipes, windings |
| [Metal058C](https://ambientcg.com/a/Metal058C) | Copper gone green, runs and spots | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp | 145,184,171 / 0.43 | 0.45 +/- 0.03 | 0.36 | Copper only where wet or coolant leaked. Strong green: cut its colour by half |
| [DiamondPlate009](https://ambientcg.com/a/DiamondPlate009) | Dirty tread plate; photographed | 0.75 (judged) | 2048x2048 | diff, nor, arm, disp | 112,101,88 / 0.14 | 0.56 +/- 0.09 | 0.03 | TOP: walkways and filthy working decks. Metal map near 0 because dirt covers it |
| [DiamondPlate008C](https://ambientcg.com/a/DiamondPlate008C) | Bare tread plate, lugs rubbed bright | 0.7 (judged) | 2048x2048 | diff, nor, arm, disp | 108,109,114 / 0.15 | 0.47 +/- 0.11 | 0.77 | Kept decks, lift floors, steps |
| [MetalWalkway014](https://ambientcg.com/a/MetalWalkway014) | Rusty punched plate, with alpha for the holes; photographed | 0.5 (judged) | 2048x2048 | diff, nor, arm, disp, alpha | 130,91,67 / 0.13 | 0.55 +/- 0.08 | 0.02 | Catwalks, guards, vents |
| [hangar_concrete_floor](https://polyhaven.com/a/hangar_concrete_floor) | Near-black worked-in greasy floor; photographed | 2.0 (source) | 2048x2048 | diff, nor, arm, disp | 52,48,45 / 0.03 | 0.77 +/- 0.01 | 0.01 | TOP: oily resin floor under machines. Lower its roughness to ~0.45 where oil is wet |
| [Rubber004](https://ambientcg.com/a/Rubber004) | Crumb-rubber mat | 0.75 (source) | 2048x2048 | diff, nor, arm, disp | 42,44,50 / 0.03 | 0.59 +/- 0.03 | 0.01 | TOP: rubber mats, bumpers, treads |
| [Fabric063](https://ambientcg.com/a/Fabric063) | Dark olive coarse weave | 0.40 (source) | 2048x2048 | diff, nor, arm, disp | 74,70,63 / 0.06 | 0.83 +/- 0.03 | 0.00 | TOP: webbing, straps, seats, covers |
| [Fabric048](https://ambientcg.com/a/Fabric048) | Quilted white blanket, 50 mm squares, stitched | 0.40 (source) | 2048x2048 | diff, nor, arm, disp | 244,244,244 / 0.91 | 0.53 +/- 0.07 | 0.00 | TOP: insulation blanket on pipes and tanks. Too white: multiply by 0.45-0.6 and dirty it |
| [Fabric043](https://ambientcg.com/a/Fabric043) | Recycled wool felt; photographed | 0.25 (judged) | 2048x2048 | diff, nor, arm, disp | 144,136,134 / 0.25 | 0.67 +/- 0.02 | 0.01 | TOP: lagging, gaskets, acoustic lining, torn insulation |
| [Fabric004](https://ambientcg.com/a/Fabric004) | Black fibre tow, twill weave | 0.04 (judged) | 2048x2048 | diff, nor, arm, disp | 48,47,50 / 0.03 | 0.23 +/- 0.08 | 1.00 | Wound pressure bottles, composite struts. Real scale is tiny: use as a detail normal, fade beyond ~2 m |

## Imperfections (masks)

`alpha` is how much of the mark there is; `nor` its relief. Use alpha to move roughness first (dust and dried water up by 0.1 to 0.3; grease down on a dull surface, up on a polished one), colour hardly at all. All tile. Use two at unrelated scales so no repeat shows.

| id | what it is | metres covered | pixels | files | mean colour (sRGB) / linear luminance | roughness | metal | use aboard |
|---|---|---|---|---|---|---|---|---|
| [Scratches003](https://ambientcg.com/a/Scratches003) | Fine random hairlines | 0.5 (judged) | 2048x2048 | nor, alpha | mask | - | - | TOP scratches: all bare metal, visor glass, screens |
| [Scratches004](https://ambientcg.com/a/Scratches004) | Long parallel handling scratches | 0.3 (judged) | 2048x2048 | nor, alpha | mask | - | - | Rams, slides, chutes, hatch sills |
| [Smear007](https://ambientcg.com/a/Smear007) | Dried wipe strokes of a cloth; photographed | 0.5 (judged) | 2048x2048 | nor, alpha | mask | - | - | TOP wipe marks: glass, consoles, enamel |
| [Smear002](https://ambientcg.com/a/Smear002) | Greasy finger smears, crossed; photographed | 0.25 (judged) | 2048x1521 | nor, alpha (alpha made by us) | mask | - | - | TOP grease: control panels, tool handles, door edges |
| [Fingerprints007](https://ambientcg.com/a/Fingerprints007) | Dense smudged prints | 0.50 (source) | 2048x2048 | nor, alpha | mask | - | - | TOP finger marks at arm's length: doors, switch plates |
| [Fingerprints009](https://ambientcg.com/a/Fingerprints009) | Clear prints with ridges | 0.15 (source) | 2048x2048 | nor, alpha | mask | - | - | Close-ups only: buttons, screens, glass |
| [SurfaceImperfections001](https://ambientcg.com/a/SurfaceImperfections001) | Dried water spots and blotches | 0.4 (judged) | 2048x2048 | nor, alpha | mask | - | - | TOP water stains: ceilings, tanks, glass |
| [SurfaceImperfections003](https://ambientcg.com/a/SurfaceImperfections003) | Upright streaky grime | 1.0 (judged) | 2048x2048 | nor, alpha | mask | - | - | TOP for big walls: breaks up shine without showing a pattern |
| [SurfaceImperfections008](https://ambientcg.com/a/SurfaceImperfections008) | Broad dull and shiny clouds | 1.0 (judged) | 2048x2048 | nor, alpha | mask | - | - | Floors and large plates |
| [SurfaceImperfections012](https://ambientcg.com/a/SurfaceImperfections012) | Splashes and droplets dried on | 0.5 (judged) | 2048x2048 | nor, alpha | mask | - | - | Round pumps, wash points, galley |
| [SurfaceImperfections014](https://ambientcg.com/a/SurfaceImperfections014) | Settled dust with lint and rubbed gaps | 0.65 (source) | 2048x2048 | nor, alpha | mask | - | - | TOP dust: every upward face |
| [PaintedMetal002](https://ambientcg.com/a/PaintedMetal002) | Paint scraped to metal: chips and scratches | 0.5 (judged) | 2048x2048 | nor, alpha | mask | - | - | TOP paint wear mask: show Metal055A through any painted surface |
| [PaintedMetal004](https://ambientcg.com/a/PaintedMetal004) | Hard knocks and gouges to metal | 0.5 (judged) | 2048x2048 | nor, alpha | mask | - | - | Second wear mask: corners, kick plates, cargo doors |

## Decals

Colour, roughness and metal are means of the solid part only. Those that repeat have no clear margin: fade their edges in the shader, or crop to one mark.

| id | what it is | metres covered | pixels | files | mean colour (sRGB) / linear luminance | roughness | metal | use aboard |
|---|---|---|---|---|---|---|---|---|
| [Leaking004](https://ambientcg.com/a/Leaking004) | Curtain of black grime | 2.0 x 1.0 (judged) | 2048x1024 | diff, nor, arm, disp, alpha | 45,45,32 / 0.03 | 0.75 +/- 0.10 | 0.00 | TOP: under ledges, seams, hatch sills. Top edge goes on the ledge; repeats sideways |
| [Leaking006](https://ambientcg.com/a/Leaking006) | Mineral fan below an outlet; photographed | 0.5 x 2.0 (judged) | 512x2048 | diff, nor, arm, disp, alpha | 136,121,85 / 0.20 | 0.25 +/- 0.02 | 0.00 | Below drains and overflow pipes |
| [Leaking010B](https://ambientcg.com/a/Leaking010B) | One brown run from a weep hole | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp, alpha | 62,51,32 / 0.03 | 0.35 +/- 0.03 | 0.00 | TOP single leak: bolts, drain holes. A black hole is drawn at the top |
| [Leaking010C](https://ambientcg.com/a/Leaking010C) | The same, heavy, with a wet halo | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp, alpha | 75,63,40 / 0.05 | 0.28 +/- 0.06 | 0.00 | Failed joints |
| [Leaking011C](https://ambientcg.com/a/Leaking011C) | Long narrow dark run | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp, alpha | 62,59,34 / 0.04 | 0.25 +/- 0.06 | 0.00 | Oil from bearings and rams |
| [SurfaceImperfections010](https://ambientcg.com/a/SurfaceImperfections010) | Thick drips from an edge (white) | 0.5 (judged) | 2048x2048 | diff, nor, alpha | 211,211,211 / 0.65 | - | - | Paint and sealant runs; tint. Not for tiling upward, fade the bottom |
| [Metal053B](https://ambientcg.com/a/Metal053B) | Rust speckle with runs | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp, alpha (alpha made by us) | 155,115,91 / 0.20 | 0.67 +/- 0.15 | 0.21 | TOP rust run. Repeats |
| [Metal055B](https://ambientcg.com/a/Metal055B) | A few separate rust patches with tails | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp, alpha (alpha made by us) | 151,110,85 / 0.18 | 0.75 +/- 0.10 | 0.09 | TOP single rust spots: crop to one patch |
| [Metal041B](https://ambientcg.com/a/Metal041B) | Broad streaky rust | 1.5 (judged) | 2048x2048 | diff, nor, arm, disp, alpha (alpha made by us) | 130,98,81 / 0.14 | 0.66 +/- 0.13 | 0.27 | Below long seams, tank sides |
| [Metal056B](https://ambientcg.com/a/Metal056B) | Rusted scrape patch with scratches | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp, alpha (alpha made by us) | 160,124,100 / 0.23 | 0.60 +/- 0.16 | 0.24 | Where something dragged along the plate |
| [Rust001](https://ambientcg.com/a/Rust001) | Rust climbing from the bottom edge | 2.0 x 0.5 (judged) | 2048x512 | diff, nor, arm, disp, alpha | 110,72,64 / 0.08 | 0.84 +/- 0.07 | 0.00 | Wall foot, coaming. Blocky if nearer than ~1 m |
| [PaintedMetal010](https://ambientcg.com/a/PaintedMetal010) | Paint chips rusted through | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp, alpha (alpha made by us) | 112,67,48 / 0.08 | 0.85 +/- 0.18 | 0.01 | TOP rusted chips on any paint colour |
| [cracked_concrete](https://polyhaven.com/a/cracked_concrete) | Net of cracks with dirt in them; photographed | 2.0 (source) | 2048x2048 | diff, nor, arm, disp, alpha (alpha made by us) | 94,82,68 / 0.09 | 0.88 +/- 0.05 | 0.00 | TOP cracks: resin floors, filler, fireproof coat. Never on bare steel |
| [AsphaltDamageSet001](https://ambientcg.com/a/AsphaltDamageSet001) | Four strips of broken topping; photographed | 1.5 (judged) | 2048x2048 | diff, nor, arm, disp, alpha | 139,137,138 / 0.25 | 0.50 +/- 0.02 | 0.01 | Floor coat lifted to the grit |
| [Fingerprints004](https://ambientcg.com/a/Fingerprints004) | One whole human hand print | 0.20 (judged) | 2048x2048 | diff, nor, alpha | 174,180,171 / 0.45 | - | - | TOP crew trace. Use once or twice in the ship; the droids have no hands like it |
| [SurfaceImperfections004](https://ambientcg.com/a/SurfaceImperfections004) | Six cup rings | 0.40 (judged) | 2048x2048 | diff, nor, alpha | 121,126,119 / 0.20 | - | - | Mess table, chart desk, console tops: crop to one |
| [Smear001](https://ambientcg.com/a/Smear001) | One wide wipe of grease | 0.30 (judged) | 2048x1882 | diff, nor, arm, alpha (alpha made by us) | 58,58,58 / 0.04 | 0.60 +/- 0.29 | 0.00 | Lubrication points, rag marks |
| [Smear005](https://ambientcg.com/a/Smear005) | Finger drags | 0.40 (judged) | 2048x2048 | diff, nor, alpha | 177,181,177 / 0.46 | - | - | Door edges, glass |
| [Tape001](https://ambientcg.com/a/Tape001) | Yellow and black tape, crumpled, repeats lengthwise | 0.07 x 0.56 (judged) | 256x2048 | diff, nor, arm, disp, alpha | 184,149,4 / 0.32 | 0.53 +/- 0.12 | 0.00 | TOP hazard tape. Clean and bright: dull it by 0.6 and lay a wear mask over |
| [Tape006](https://ambientcg.com/a/Tape006) | Torn strips of grey cloth tape; photographed | 0.28 (judged) | 2048x2048 | diff, nor, arm, disp, alpha | 161,161,169 / 0.36 | 0.52 +/- 0.04 | 0.00 | TOP repairs: ducts, cables, notes. Crop to one strip |
| [RoadLines004](https://ambientcg.com/a/RoadLines004) | Worn painted band, one edge gone; photographed | 0.25 x 1.0 (judged) | 512x2048 | diff, nor, arm, disp, alpha | 218,219,218 / 0.71 | 0.50 +/- 0.03 | 0.00 | TOP painted deck lines; tint |
| [RoadLines022C](https://ambientcg.com/a/RoadLines022C) | Yellow diagonal hazard stripes, mostly gone | 1.5 (judged) | 2048x2048 | diff, nor, arm, disp, alpha | 155,118,12 / 0.20 | 0.59 +/- 0.05 | 0.01 | TOP hazard paint remains round hatches and bays |
| [RoadLines029C](https://ambientcg.com/a/RoadLines029C) | Worn yellow arrow | 1.0 (judged) | 2048x2048 | diff, nor, arm, disp, alpha | 171,131,9 / 0.25 | 0.57 +/- 0.02 | 0.01 | Traffic arrow on hall decks |
| [ScrewSet001](https://ambientcg.com/a/ScrewSet001) | Twenty screw heads, new to stripped | 0.05 (judged) | 2048x2048 | diff, nor, arm, disp, alpha | 160,161,162 / 0.36 | 0.25 +/- 0.04 | 1.00 | Panel fastenings close up (crop to one of 4 x 5) |

## What was looked at and left out

About 200 sets were downloaded and looked at, out of nearly 700 seen as previews (`_sheets/`).

- Brand names or other wording in the picture: Sticker001, ManholeCover002, ManholeCover006, RoadLines019 (road words).
- Pattern shows at once when repeated: MetalPlates 001-017, Rust005, rusty_metal_grid, worn_tile_floor, PaintedMetal008.
- Broken or soft: Rust009 (blotched normal), Scratches005 (dashed lines), Porcelain002 and Metal030-036 (almost no detail),
  Leaking012-019 (flat), rusty_metal_05 (soft at full size), Foil001/002 (would sparkle in motion).
- Green algae, wrong for a cold dead ship: Leaking001, 003, 005, 007-009.
- Saturated toy colours: PaintedMetal001-009, DiamondPlate005-007, Paint001/002/003/006. Tint a grey set instead.

## Gaps

- No good dented sheet: dents have to be in the mesh, or a broad low normal of our own.
- No good glazed ceramic: use a plain pale material (roughness 0.15 to 0.3) with Fingerprints007 and SurfaceImperfections001.
- No good photographed smooth industrial coat: Plastic018B is computed, but it is the only one with true orange peel.
