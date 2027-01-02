# The look

**A real working ship, photographed by an old machine.** Every rule here comes from comparing 50 photographs with our own pictures on 27 December 2026. Sizes marked * and all roughness figures are our estimates. The rest is measured or sourced. Where a spec disagrees, the spec wins.

**What the photographs have and ours lack**

| Measured, middle value of each set | 18 real interiors | 6 of ours |
|---|---|---|
| Middle tone, 0 to 255 | 86 | 24 |
| Picture too dark to see into (under 6) | 0.6% | 17% |
| Bright divided by middle, as real light | 6.5 | 17 |
| Contrast of the smallest detail | 5.5% | 3.4% |
| Lit squares with nothing in them | 2% | 18% |

Our large shapes have as much contrast as real ones. Small things and fill light are what is missing.

## Shape
- Every big thing is one plain mass with thin things on it: rail, ladder, cable, lamp bracket. Real rooms put 10 mm beside 1,000 mm; all parts middling reads as toy.
- Edges are tight: cut plate 1 to 3 mm*, castings 10 to 30 mm*.
- The *Harrow*'s outline: three unequal masses, no more than 60 m* at one height, and a tangle only where work was done. Her black shape alone must be enough to know her.
- Repeat only what a yard repeats (doors, clamps, frames). Each copy has its own number and wear; one in five* is mended, open or missing.
- The specs ban dials, rivets and lorry grilles from our own century. Copy the photographs' habits, not their gadgets.

## Where detail goes
- **On:** seams, edges, corners, joints, feet of machines, rims of openings, and where hands and boots go.
- **Not on:** the middle of a plate. About two thirds of a wall stays plain paint. Never scatter vents or bolts to fill space.
- For each 3 m of working wall: one loaded seam, one run of pipe or cable held every 0.5 to 1 m*, one thing to hold or open, one thing to read, one repair.

## Three sizes of detail
| Size | What | Real sizes |
|---|---|---|
| **Large**, 1 to 12 m, seen from 30 m | Plates, frames, decks, tanks | Plate 3 to 4 m wide, 12 m or longer; frames every 0.75 m; plate bowed 4 to 8 mm between frames |
| **Middle**, 30 mm to 1 m, seen from 5 m | Hatches, clamps, pipes, rails, trays, signs | Rail 1.0 to 1.1 m high, gaps under 380 mm; door 2.2 m; hull figures 100 mm high, every 200 mm |
| **Small**, 1 to 30 mm, seen from 1 m | Weld beads, screws, chips, runs, print, scratches | Bead 5 to 12 mm wide*; bolt head 24 to 36 mm*; print 3 to 6 mm* |

At 1080p and our 72 degree view, one pixel covers 1.4 mm at 1 m and 14 mm at 10 m. So: 500 texture pixels a metre on anything within reach, 250 above head height. Large is mesh, middle is mesh or a baked normal map, small is always texture. Letters meant to be read are 1% of the distance high: 10 mm at 1 m, 100 mm at 10 m. Smaller print is only there to be seen.

## Materials (linear base colour, 0 to 1)
| Material | Base colour | Metal | Roughness | Note |
|---|---|---|---|---|
| Painted steel, pale | 0.40 to 0.60 | 0 | 0.35 to 0.6 | Light grey RAL 7035 reflects 58% [1] |
| Painted steel, working grey / dark | 0.20 to 0.35 / 0.04 to 0.10 | 0 | 0.4 to 0.7 | Dark grey RAL 7016 works out at 0.05 |
| Bare steel | 0.56, 0.57, 0.58 [2] | 1 | 0.25 handled, 0.6 dull | Only where rubbed or cut |
| Galvanised | 0.81, 0.84, 0.87 new [3]; 0.4 to 0.6 aged | 1 | 0.45 to 0.65 | Sheet measured at 0.38 to 0.61 [4] |
| Rust | 0.04 to 0.18* | **0** [5] | 0.8 to 0.95 | Old rust is brown; orange is new and wet |
| Copper | 0.93, 0.62, 0.52 clean [3]; 0.08 to 0.20* brown | 1 clean, 0 brown | 0.25 / 0.6 | A hundred years old is brown, bright only where rubbed |
| Rubber | 0.02 to 0.04 [3] | 0 | 0.7 to 0.9 | Grey dust in the creases |
| Deck floor, dry / oily | 0.05 to 0.15 / 0.03 to 0.06* | 0 | 0.75 / 0.1 to 0.3 | Oil shows as a mirror, not as a stain |
| Fibre: lagging cloth / black composite | 0.5 to 0.7* / 0.03 to 0.05* | 0 | 0.95 / 0.4 | Cloth sags, tears and yellows |
| Ceramic: white / black hull tile | 0.75 [3] / 0.05 to 0.15 [6] | 0 | 0.15 / 0.8 | Each tile a little different |

Metal needs something to reflect. Without a reflection of the room it goes black.

## Wear, and what caused it
| Where | What | Cause |
|---|---|---|
| Rails, levers, hatch rims | Paint gone, steel bright | Hands |
| Middle of a walkway | Tread polished, paint worn in two lanes | Boots |
| Below a hole, bolt or ledge | Rust that starts at the edge and runs down, narrowing | Damp, air, gravity |
| Machine feet, corners | Dark cake, thinning upward | Ore dust and oil |
| Above lamps and vents | Soot, brown paint | Heat |
| **Outside the hull** | Yellowed cloth, faded paint, pits, scorch, dust, peeled coats | Sun, grit, engines |

**Outside there is no air and nothing drips. No rust and no runs out there.** Red-brown primer may show. Copy sea ships for plates, seams and numbers, not for streaks.

## Light
- **A working room:** fittings you can point at, 3,800 to 4,300 K*. Bright to middle 4:1 to 8:1. Rules for real engine rooms ask for 200 lux, 300 at switchboards, and nowhere under a third of the average [7].
- **Where people lived:** 2,700 to 3,000 K. **Failing or emergency:** about 2,050 K, the colour of sodium lamps [8]. Two colours in a room at most; one wins.
- **Sun outside:** hard-edged, near-white, one direction. Shade beside a bright neighbour is only 2:1 darker (measured on the space station); alone, up to about 20:1*. The planet and the ship's own pale plates are the fill.
- **How dark is dark:** in a lit room the far wall can still be read. Tones under 6 only inside openings and behind machines, 11% of the picture at most. Lamps and sunlit metal must reach white; in our interiors almost nothing does.
- **Dread is one dark doorway in a room you can see,** not a dark room. Before the power is on, the droid's own lamp must obey the same numbers inside its beam.

### What touches what

- Nothing here stands on the floor until the floor is dark under it. The lamps draw little of that: each loose thing carries a dark patch under its feet and a wide faint one about it, and each cable a dark line along where it lies (`mill/mill_item.gd`, `kit/cable_shade.gdshader`).
- A wide frosted lamp throws no thin shadows, only a soft shade under its own foot.
- Sunlit stone lights its own hollows. Black there reads as a hole.

### What went wrong before, and why

- Fully metallic undercoat is pitch black in a dim hall: give it some paint or some dirt.
- Many small smooth squares, each its own grey, read as pixels from afar. Near to each other in tone, and rough.
- Frost, damp and dust told by angle alone grow straight teeth. Tell them by place.
- Old oil dries to a dark skin. Only the deepest of it shines.
- Lettering may wear, but no letter may turn into another.

## Signs and labels
Three kinds: **stencilled** (100 to 300 mm, B612 Mono capitals, broken strokes, overspray, a little crooked), **plates** (small print, four screws, one corner bent), **by hand** (paint stick, chalk, tape). They say only what a tired person needs to know:
`MILL HALL 4` · `FR 118 P` · `DRUM 2` · `HALL FUSE` · `COLD LINE - DO NOT CUT` · `LIFT HERE 4 t` · `KEEP CLEAR OF RING` · by hand: `sticks - lift first`, `this one leaks`, tally strokes, a date.
Never mottoes, jokes, logos or made-up alphabets, and no sign tells the player what to do.
**Three signals are taken** ([spec](../superpowers/specs/2026-12-23-things-in-the-world.md)): red is for hands, a cyan ring takes a cable, blinking amber is a missing part. So no red pipes, red copper bars or red numbers.

## Colours (paint, in screen hex)
| Use | Hex | Use | Hex |
|---|---|---|---|
| Crew cream, aged | `#C9C2B2` | Primer under paint | `#6E2B22` |
| Works grey, pale | `#8E9490` | Old rust | `#4F3A30` |
| Works grey, dark | `#4A5257` | New rust, rare | `#A8632C` |
| Deck green-black | `#2F3A35` | Brown copper | `#5A4632` |
| Rubber, soot | `#2A2E31` | Edge and lifting ochre | `#C79A2E` |
| Lettering | `#D8D2C4` | **Hands only** red | `#A33A2C` |

By area*: 70% greys, 20% cream or dark, 8% ochre, copper and rust, 2% red or cyan.

## What the old eye does to a picture
Bright things swell and smear a little sideways. Colour slips a pixel or two at hard edges, more at the rim. Blacks lift to dark grey with fine noise. The corners dim, and a speck or scratch sits on the glass. Sudden light takes half a second* to settle. **Keep it slight:** shapes read at once, 10 mm letters read at 1 m. It never mends a bare room, so judge the room with it off first.

## Reject on sight
1. Two identical wall pieces side by side with the same marks.
2. A large thing with nothing on it whose size you know.
3. Fat even bevels, or parts all the same thickness.
4. Rust in patches in the middle of a plate, or any outside.
5. A pipe, cable or bracket that ends in nothing.
6. A machine sitting on the floor with no bolts, plinth, dirt or shadow at its foot.
7. Cloudy smears in place of a floor. Floors have plates, screws, tread, lanes and spills.
8. A hull of boxes, or squares of another grey dropped on it at random.
9. Black where there should be a wall.
10. Glowing trim, or light with no fitting.

## Sources
[1] [RAL 7035](https://www.ralcolorchart.com/ral-classic/ral-7035-light-grey) · [2] [Epic, measured values](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine) · [3] [physicallybased.info](https://physicallybased.info/) · [4] [metal roofing](https://www.daviddarling.info/encyclopedia/R/AE_roofing_metal.html) · [5] [Adobe PBR guide](https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2) · [6] black shuttle tile absorbs about 85% of sunlight, [NASA](https://www3.nasa.gov/centers/kennedy/pdf/167473main_TPS-08.pdf) · [7] [Canadian ship regulations](https://laws-lois.justice.gc.ca/eng/regulations/SOR-2010-120/section-155-20100603.html), read through a search summary, not the page itself · [8] [lamp colours](https://www.engineeringtoolbox.com/color-temperature-d_1776.html)
Sizes: plate bow, [IACS Rec. 47](https://iacs.s3.af-south-1.amazonaws.com/wp-content/uploads/2022/05/20095943/rec-47-rev10-sep-2021-ul.pdf) table 6.10; plate size, [Metinvest](https://metinvestholding.com/products/plates/shipbuilding-plate); frames, [a US cargo ship](https://www.maritime.dot.gov/sites/marad.dot.gov/files/docs/national-defense/office-ship-operations/rrf/2641/midship-section.pdf); rails, [ISO 5480](https://cdn.standards.iteh.ai/samples/11522/d91da70b8e9a4bbfbdb94118329f51db/ISO-5480-1979.pdf); hull figures, [UK P&I Club](https://www.ukpandi.com/fileadmin/uploads/ukpandi/Documents/uk-p-i-club/carefully-to-carry/2023/UKPI_Carefully_to_Carry_2023_16.pdf).

## The photographs
Links only. None of these may enter the repo or the game. Copy how things are built, never a real firm's name or badge.

**Engine halls**: [plain plates, loaded seams](https://commons.wikimedia.org/wiki/File:ALICE_%2827094884500%29.jpg) (kees torn, CC BY-SA 2.0); [a dim hall that can still be read](https://commons.wikimedia.org/wiki/File:Argel_HPP_01.JPG) (Сайга20К, CC BY-SA 4.0); [clutter where a job was being done](https://commons.wikimedia.org/wiki/File:Boundary_Dam_machine_hall_under_construction,_1967_%2851330331466%29.jpg) (Seattle Municipal Archives from Seattle, WA, CC BY 2.0); [leads in families](https://commons.wikimedia.org/wiki/File:ALICE_%2826762832494%29.jpg) (kees torn, CC BY-SA 2.0); [what time does to a hall](https://commons.wikimedia.org/wiki/File:TURBINE_HALL,_UNIT_2_-_Delaware_County_Electric_Company,_Chester_Station,_Delaware_River_at_South_end_of_Ward_Street,_Chester,_Delaware_County,_PA_HAER_PA,23-CHES,2-71.tif) (Jack Boucher, Public domain); [density in a ship](https://commons.wikimedia.org/wiki/File:Aboard_Oil_tanker_Tiiskeri_1970_%28JOKABBL3B_A52-25%29.tif) (Finnish Heritage Agency, CC BY 4.0); [a row of the same machine](https://commons.wikimedia.org/wiki/File:2006-08-17_-_Road_Trip_-_Day_25_-_United_States_-_Nevada_-_Hoover_Dam_-_Electricity_-_Generator_-_Am_4888903845.jpg) (CGP Grey, CC BY 2.0).
**Submarines**: [how pipes run](https://commons.wikimedia.org/wiki/File:Allveelaev_Lembit_2006-7.jpg) (Larsz, CC BY-SA 2.0); [close-up standard](https://commons.wikimedia.org/wiki/File:Gosport_HMS_Alliance_dieselmotor_18-10-2011_13-05-32.png) (Paul Hermans, CC BY-SA 3.0); [a post where someone worked](https://commons.wikimedia.org/wiki/File:Fairbanks_Morse_%26_Co._38_8-1-8_diesel_engine_on_the_USS_Silversides_2.jpg) (Aaron Headly, CC BY-SA 4.0); [worn tread](https://commons.wikimedia.org/wiki/File:Becuna_63.JPG) (User:Piotrus, CC BY 3.0).
**Offshore**: [big made from small](https://commons.wikimedia.org/wiki/File:2017_05_29_sechs_el_Zahnstangenantriebe_f_Hubbein_Bohrinsel_1_IMG_4721_%282%29.JPG) (Dr. Karl-Heinz Hochhaus, CC BY 3.0); [working ship, whole outline](https://commons.wikimedia.org/wiki/File:20070616-EN-FPSO_Firenze-016.JPG) (Copyright © 2007 K. Krallis - SV1XV (talk), CC BY-SA 3.0); [the same against the light](https://commons.wikimedia.org/wiki/File:FPSO_Capixaba_%28ship,_1974%29_under_scrapping_in_Frederikshavn.jpg) (Thomas Dahlstrøm Nielsen, CC BY 4.0); [weight](https://images.nasa.gov/details/KSC-06pd0061) (KSC, public domain); [yellow only on lifting gear](https://commons.wikimedia.org/wiki/File:BSEE_10_Years_After_Deepwater_Horizon_Promoting_Safety,_Performance_and_Environmental_Stewardship_%2849745742923%29.jpg) (Bureau of Safety and Environmental Enforcement BSEE, Public domain); [lamps in the dark](https://commons.wikimedia.org/wiki/File:Drydocks_World_Dubai_at_Night.jpg) (Markus Harting, CC BY-SA 4.0).
**Hulls**: [a ship from far off](https://commons.wikimedia.org/wiki/File:Karakumneft_anchored_in_Nakhodka_Bay_Nakhodka_circa_May_1997.jpg) (Bull, CC BY 4.0); [paint at 1 m](https://commons.wikimedia.org/wiki/File:Close_up_on_the_Rio_Tagus_%28ship,_1979%29,_S%C3%A8te_cf02.jpg) (Christian Ferrer, CC BY-SA 4.0); [a repair, weld and pitting](https://commons.wikimedia.org/wiki/File:2012_%27Tag_der_offenen_Werft%27_-_ZSG_Werft_Wollishofen_-_Dampfschiff_Stadt_Z%C3%BCrich_%28Renovation%29_2012-03-24_14-18-48.JPG) (Roland zh, CC BY-SA 3.0); [how faint a seam is](https://commons.wikimedia.org/wiki/File:2012_%27Tag_der_offenen_Werft%27_-_ZSG_Werft_Wollishofen_-_Dampfschiff_Stadt_Z%C3%BCrich_%28Renovation%29_2012-03-24_14-19-10.JPG) (Roland zh, CC BY-SA 3.0); [where rust starts and runs](https://commons.wikimedia.org/wiki/File:RMS_Duisburg_%28ship,_1999%29_-_Parkkade_-_Hawsehole.jpg) (AgainErick, CC BY-SA 4.0); [rust on a clean ship, hull figures](https://commons.wikimedia.org/wiki/File:Flintereems_%28ship,_1999%29_-_IMO_9180865_-_Parkkade_-_Rotterdam_-_moored_-_hawsehole_-_starboard_side.jpg) (AgainErick, CC BY-SA 4.0); [bare plate, close](https://commons.wikimedia.org/wiki/File:Justin_Sch%C3%BCler_2017_%28Unsplash%29.jpg) (Justin Schüler blacktakeover, CC0); [numbers by hand](https://commons.wikimedia.org/wiki/File:Schweissnaht_zwischen_Pipeline_Rohren_DN1000.jpg) (Gomera-b, CC BY 3.0).
**Dry docks and cut hulls**: [plate lines and markings](https://commons.wikimedia.org/wiki/File:Berlin_A_1411_-_Bug_%288729330354%29.jpg) (flightlog, CC BY 2.0); [dents over frames](https://commons.wikimedia.org/wiki/File:2017-03-21_CONMAR_GULF_07_in_Port_of_Kokkola_%28Finland%29.jpg) (Eduard47, CC BY-SA 4.0); [coats of paint worn through](https://commons.wikimedia.org/wiki/File:2017-03-24_CONMAR_GULF_im_AWT_in_Port_of_Kokkola_%281669%29.jpg) (Eduard47, CC BY-SA 4.0); [what is inside a hull](https://commons.wikimedia.org/wiki/File:BALTIC_ACE_%2821187070665%29.jpg) (kees torn, CC BY-SA 2.0).
**Empty industry**: [dread with the wall still visible](https://commons.wikimedia.org/wiki/File:Abandoned_Chocolate_Factory.jpg) (Jan Bommes from Kiel, Germany, CC BY 2.0); [torn lagging](https://commons.wikimedia.org/wiki/File:Barracks-hannover-10_hg.jpg) (Hannes Grobe, CC BY-SA 4.0); [scale from two people](https://images.nasa.gov/details/GRC-1961-C-57748) (GRC, public domain); [a hall seen from above](https://images.nasa.gov/details/ARC-2005-ACD05-0022-001) (ARC, public domain).
**Space station**: [hull in raw sunlight](https://images.nasa.gov/details/s118e07019) (JSC, public domain); [cables and handrails outside](https://images.nasa.gov/details/iss032e021054) (JSC, public domain); [a hull from on it](https://images.nasa.gov/details/iss032e020594) (JSC, public domain); [glare in a small space](https://images.nasa.gov/details/s132e008823) (JSC, public domain).
**Shuttle and Mir**: [up to ten years of sun](https://images.nasa.gov/details/s79e5065) (JSC, public domain); [broken outline](https://images.nasa.gov/details/sts086-720-007) (JSC, public domain); [damage](https://images.nasa.gov/details/s89e5190) (JSC, public domain); [crowded and lived in](https://images.nasa.gov/details/sts084-305-018) (JSC, public domain); [white tiles, small marks](https://images.nasa.gov/details/sts076-370-020) (JSC, public domain); [the view through old glass](https://images.nasa.gov/details/s131e007070) (JSC, public domain); [one pattern, no two alike](https://images.nasa.gov/details/iss015e21386) (JSC, public domain); [a black surface done well](https://images.nasa.gov/details/KSC-07pd2303) (KSC, public domain).
**Clear ice**: [breaks show as faces, not as lines](https://commons.wikimedia.org/wiki/File:Fracture_planes_in_clear_ice.jpg) (Lusilier, CC BY-SA 4.0); [milky where it is broken, dark and clear between](https://commons.wikimedia.org/wiki/File:Expedition_Bergans_Baikal_2010,_cracks_in_the_ice.jpg) (Pavelblazek, CC BY-SA 3.0); [bubbles one above another](https://commons.wikimedia.org/wiki/File:Abraham_Lake_-_bubbles.jpg) (Jakub Fryš, CC BY-SA 4.0); [a cut block, white above and clear below, and its bright edges](https://commons.wikimedia.org/wiki/File:White_vs_clear_ice.jpg) (Lusilier, CC BY-SA 4.0); [what ran from a pipe and froze: beads as clear as glass, dark inside, bright round the rim](https://www.flickr.com/photos/24204505@N00/4236137523) (mrwalker, CC BY-NC-ND 2.0, to look at only)
**Old cameras**: [colour slip and smear](https://images.nasa.gov/details/S71-41511) (JSC, public domain); [lifted blacks, lines](https://images.nasa.gov/details/S71-41501) (JSC, public domain); [swollen highlights](https://images.nasa.gov/details/S69-39563) (JSC, public domain); [an inspection camera with its own lamp](https://commons.wikimedia.org/wiki/File:USMC-090624-M-0855M-036.jpg) (Cpl. Joseph Marianelli, Public domain); [one lamp in the dark](https://commons.wikimedia.org/wiki/File:Amakasu_Maru_No.1.jpg) (NOAA Ocean Explorer, CC BY-SA 2.0).

## At every setting

Judge a picture at Low and Medium as well as High (`AAD_QUALITY=0|1|2`). Until 1 January 2027 the two lower settings drew
the hall smaller and scaled it up with a sharpener that put a dark and a light line round every edge: rails looked twisted,
steel looked crusted, and all of it looked drawn. Every picture had been judged at High, so nobody saw it, though any
machine that steps itself down did. All three now build the picture up over several frames (FSR 2, no sharpening).
