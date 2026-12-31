# The hall, looked at again

A fresh reader walked the whole game on 31 December and scored 15 places from where a player really stands. The rooms done last score 15 and 16.
The first hall, where a player spends the first hour, scores 12, and six of the ten worst things in the game stand in it. They were drawn first,
before this project knew how. This is their second drawing, and that of two hulls that are seen on every trip out.

What the reader saw, in one line: big soft shapes with one colour and nothing on them that says how they are made, held, reached or worn.

## 1. For every job here

- Say first how it is MADE (folded, rolled, cast, welded, bolted), then what HOLDS it to the ship, then what TOUCHES it, then what was MENDED. Draw those
  four. Nothing else needs adding.
- Machines grow out of the hull (settled). So a foot is a welded seat with brackets that run into the deck, not a block stood on the floor.
- A corner radius bigger than 15 mm on sheet steel makes a toy. Folded sheet turns at two or three times its own thickness. Only castings and mouldings are fat and round, and they are small.
- Two thirds of a surface stays plain. Detail sits on seams, edges, fixings and where hands or wheels go.
- When a thing stands in the game several times, what is mended or scratched belongs to its place, not to the thing. Where one copy must differ, draw a second.
- Shut cracks: 4 to 8 mm wide, 15 mm deep or more, dark. Door gaps have hinges on one side and a latch on the other.
- Rust starts at edges and only inside the ship. Red is only for what hands use. No light without a fitting. No pipe or bar ending in nothing.
- FIXED means the game counts on it: find out what does before the first line (grep the piece's name in `game/`, and its material names). Origins, names, solids (`MillSolid`) and every number the game puts things at stay.
- Budget: each job has at most two pages of 4096, or as many smaller ones, and may not add more than 60,000 triangles to what is in sight at once. Say what it came to.

## 2. Job A: the printer's front and the grinder's cheeks

Now: `give()`, `give_ring()`, `maw()`, `shoulder()` in `tools/blender/maw.py`. Pictures: `tour/hall/mill-work-14printer.png`, `-13grinder.png`. New set: `fronts`.

```
NAME          The Give. FB-3 on its plate.
WHAT IT DOES  Lays a part down out of metal, layer on layer, and hands it to you.
REAL TRADE    Metal printing by feeding wire or powder into a hot spot: feed, melt, lay, keep the air off it, cool, cut loose, hand over. The ring that holds
              the melt in the air without touching it is the invented part. The rest is not: a hot part throws spatter and soot, wants gas round it, and must be lifted out.
HOW           Metal comes down from the four glass stores. The ring rides up two rails, one each side of the bed, and draws the part up under it. Gas comes in
              along the sill and is drawn off at the top. The shutter behind opens to the tool room.
WHY SO        The first ones had an arm. The arm got in the way of anything bigger than a bucket.
WHO MINDED IT One printer hand a shift. Wiped the bed, scraped spatter off the sill, leaned on the shelf's edge to look in, and signed each hundredth part.
A HUNDRED YEARS LATER   Soot up the back and over the lintel. The shelf's front edge is bright in the middle, where every part came out over it, and painted at
              its ends. One stand-off of the ring was replaced by one off something else.
THE PLAYER    Stands at the shelf, plugs in, presses, watches the ring climb, lifts the part out.
SEEN FROM 20 M  A lit mouth with a bright line across it, between four tall lit glasses.
SEEN FROM 1 M   Rails with a rack cut in them and the grease gone black. A cable chain to the ring. Spatter beads on the sill. Dents in the shelf's lip.
SOUND         As now.
LEAVES OUT    A robot arm. A nozzle on a gantry. Moulded beige plastic. Blank raised squares that open nothing.
```

- The front is folded sheet, 3 mm, on a frame that shows at the joints. It comes apart: doors with hinges and a quarter-turn at each corner under the stores (that is where the feed is changed), a lift-off apron
  under the shelf on two hooks, the panel left of the mouth a narrow door with its handle worn.
- The mouth is a separate heavy frame, 40 mm plate, bolted on through the sheet: it takes the heat. Paint is burnt off round its top corners.
- The ring needs its two rails, two carriages and one cable chain that folds as it climbs. The ring stays `GiveRing`, lifted and turned by the game: so what slides with it and does not turn is a piece of its own
  (`GiveCarriage`), and the caller moves it. Write down exactly how it must be moved.
- The shelf is a plate with a turned-down edge on two gussets, not a cushion. Its lip is a bar that can be changed: four bolts.
- Colour stays sand, a third darker than now, chalked by age; it is this machine's own colour.
- The grinder's cheeks (left and right of the bore): the same story the other way about. Things are swung and dragged in. So: wear plates 20 mm thick, bolted, each with its own dents and drag marks running INTO the
  mouth, bright at the near edge, one newer and another colour; a sill plate worn hollow in the middle with a weld laid along it since; no white kiosk. The desk stays where it is, cut in behind a kerb that has been hit.
- Keep: the bore, the rings, the glasses and their fills, the desks drawn this week (`Maw`'s and `Give`'s screens, sockets, red buttons).

## 3. Job B: the deck and what lies on it

Now: `deck()`, `rock()`, `ore()` in `tools/blender/mill_hall.py`. Pictures: `-24floor`, `-12back`, `-17far`, `-15mill`, `-23sidefar`. New set: `decks`.

```
NAME          Four deck.
WHAT IT DOES  Carries the mills, the hauler and everything ever dropped on it.
REAL TRADE    A ship's working deck: plates butted and welded over frames, a thick coat with grit in it, rails or lanes for wheels, sockets to lash things to, gutters to a drain.
HOW           Plates 2.4 by 8 m lie along the ship. They have dished a few millimetres between the frames, as thin plate does, so light pools along the frames. The seams were ground where
              wheels cross and left proud where they do not.
WHY SO        Loose plates rattled, and lifted when the heating failed. So everything is welded and only the lids over the gutter lift.
WHO MINDED IT Hosed every shift towards the gutter. Painted by whoever was being punished.
A HUNDRED YEARS LATER   Two wheel lanes polished to steel down the hall, curving in to each mill, the printer and the grinder. Black packed along the foot of everything. Paint left only where nothing went.
SEEN FROM 20 M  Two dull bright lanes and the gutter, running away from you.
SEEN FROM 1 M   A weld bead with a stop and a start in it. Grit stuck in the paint. A lashing socket with a pebble in it. A burnt square where a table was cut off the deck.
LEAVES OUT    White lines for joints. Coloured squares dropped about. Tread plate everywhere. Shiny.
```

- Tread plate only where a foot could slip: along the gutter, at the foot of stairs. The rest is flat plate with worn grit coat.
- Few colours: one dark grey-green coat, primer where it is gone, steel where wheels went. The yellow line down the middle stays, worn through at the crossings.
- The sun's patch falls here and is the brightest thing in the hall: judge it lit, dark, and in the sun.
- **What was spilt.** Crushed rock stands at 35 to 38 degrees. The coarse lumps roll to the foot, the fine stays high. A heap under a pipe is a cone cut off by what it leans on; one that has been walked through has a
  path in it; round it lies single rubble and then dust that thins to nothing over a metre, with no edge to be seen. Sizes from fist to flour, broken faces, two or three kinds of stone. No smooth clay with stones stuck in.
- **Broken now, cure here:** white shards of deck stand through the spills down the starboard side (`-23sidefar`); one plate of the bridge near (-3, 43) is almost black beside bright ones (`-22bridge`, baked light: find out why first).
- What sinks into or stands on the deck (solids, sockets, gutter, drag lanes, things in `mill_map.gd`) is counted on by the game to the centimetre: the walking surface does not move. Dishing is in the normals, 3 mm at most in the shape.

## 4. Job C: what the mills stand in

Now: the seats in `mill()`, `feed()` and `plinth()` in `mill_hall.py`; the ends and pads of the drum in `tools/blender/mills.py`. Pictures: `-28drums`, `-15mill`, `-12back`. New set: `seats`. Redraw what must change of `mills` there too.

```
NAME          The cradle.
WHAT IT DOES  Holds four hundred tonnes of turning drum so that it floats.
REAL TRADE    Big ore mills ride on pads. Oil is pumped in under the shell and the drum floats on a film thinner than paper. Lose the oil and it welds itself fast, so every pad has its own pipe, and a gauge for its heat.
HOW           Four pads under the shell, two each end, each on a ball so that it lies true. Under them a box girder, ribbed, welded through the deck to the frame below. A tray under each pad catches the oil and sends it back.
WHY SO        On trunnions the ends cracked. Pads can be changed one at a time with the drum jacked up a hand's breadth.
WHO MINDED IT The oiler, twice a shift: hand on the pipe, hand on the pad, a mark on the wall.
A HUNDRED YEARS LATER   Trays full, a skin on the oil, dust stuck to every place that was ever wet. Mill 2's near pad was changed last and never painted. Mill 3 has jacks still under it.
SEEN FROM 20 M  A drum on four dark feet, each with its ribs, daylight under the belly.
SEEN FROM 1 M   Shims of three thicknesses under a pad. A bolt as thick as a wrist with paint across its nut, so that you see if it has turned. A pipe the size of a thumb, bright where the hand went.
LEAVES OUT    Concrete. A slab with bent-box feet. Cream squares. Studs on black pads.
```

- Do the sum for the drum's weight and what the ribs must be, once, and write it in the file.
- The three mills differ in what was mended: 1 plain; 2 the new pad and a rib welded over a crack; 3 the jacks and a missing tray. Draw those as pieces apart.
- The drum's end: its studs carry the lining, so they go in rings, all the same thread, each with a cup washer; a few are gone and plugged. The rubber pads become what they are, or go. The brown bar that ends bluntly goes, or is held at both ends.
- FIXED: the drum's axis, its turning (`hall.drums`), the ring drive, X1 to X3, where parts go in, the feed pipe's end, every solid the player climbs.

## 5. Job D: two hulls seen from the boat

**The wall under the garden's windows.** `garden()` in `tools/blender/harrow.py`; `tour/boat/garden.png`. About 20 metres of flat wall with thin lines. The wall next to it is good: go by that. A pressure hull this old has sagged a little between its frames; plates lap; there
are frames that show, access covers with their numbers, two families of pipe that come out of it, run along it and go in again, a handrail with stand-offs from hatch to hatch, a burnt patch where something was once welded to it, a line of blanked holes. Shade under each
ledge. Sun-yellowed cloth where the garden's heat pipes come through, for that room was kept warm.

**The weigh house.** `clad()`, `house_corner()`, `porch()` in `tools/blender/ring.py`, and the far one, `house()` in `ring_far.py`, which must match; `tour/gate/g07house.png`, `g05porch.png`, `g08whole.png`. It is a cube with a word on it. It is a guard post hung on a ring that turns:
so its frame is outside, corner posts half a metre deep with the ring's hangers landing on them; between those, quilt that has let go at two corners and sags; on its roof what keeps people alive (tanks, a cold plate on edge, the lock's gas, an aerial cut off short); the porch a grating on
three braces with a real edge, 180 mm deep, and a kerb; the awning a shutter that came down and jammed. The word WEIGH stays, painted over the joints. What is inside stays (13 to 16 already).

**A loose sliver** floats off the hull near frames 158 and 159 (`tour/out/o03hull1m.png`): find it, fix it.

## 6. Later, in this order
E the Kettle outside and its black hold, and shadows on its plant room's walls that no object throws; F the hall's far end, roof and lift rail; G the commons' floor and panes; then the Parasol's deck, the crew's lock, the pilot's tower.

### Job E, written out: the Kettle outside, and her hold

Now: `kettle_hull.py`, `kettle_aft.py`; pictures `tour/kettle2/k03out.png` (9 of 20), `k04porch.png`, `k06hold.png`, `k07leaf.png`. Her card stands in `2026-12-27-the-cold.md` ("Her outside"); this is what the picture does not yet say of it.

```
NAME          Her outside, close to.
WHAT IT DOES  Keeps the sun's heat off ice and the crew's heat in, with nothing between but cloth and distance.
REAL TRADE    How cold stores are kept in space today: many thin sheets one behind another, each shiny, none touching; the outermost woven, to take grit. Tied on, laced at the seams, vented so
              that air can leave. Tanks hang on thin struts of poor conductor, never on a broad shoe. A long hull is rings and long bars; what lies on it is clipped to them.
HOW           Ring, bars, plate, stand-off pins, cloth. From outside you see cloth, with the rings showing through it as shallow ribs, and hardware wherever something had to come through.
WHY SO        Panels came first and rang like bells every time she turned to the sun. Then they fell off.
WHO MINDED IT Two in a sledge on the rail, with a needle as long as a hand. Every patch is sewn by somebody, and no two of them sew alike.
A HUNDRED YEARS LATER   Grit has made the sunward cloth yellow, stiff and full of holes; the far side is still white. Lacing has let go in runs. Where a sheet hangs open the next one down shines. The tanks'
              skins are pitted, one has a cold scar where it vented. White grows only at joints that leaked, and all points one way.
SEEN FROM 100 M   A white spine with four tanks under it, hung and not glued on; a dark head; a grey crate of ice; the torn flower.
SEEN FROM 1 M     Lacing hooks. A grommet torn to a slot. Sheets like the leaves of a book at the edge of a rip. A rail worn bright with a sledge stopped on it.
LEAVES OUT    White pillows in rows on the porch wall. Bands on tanks that go round nothing. A mast with no reason. Any straight box edge that no frame makes.
```

- The porch wall beside the hatch: rows of fat pads become what a hatch wall holds: two lockers with doors, a cloth panel laced over the rest, handholds in reach of the hatch, the two lamps on brackets with their leads.
- Tanks: domed ends welded on, struts in threes, a filler and a vent each with its pipe running home along the spine, a number, a gauge strip.
- The long way: ring frames every 2 to 3 metres that you can count, cloth between them, the rail on stand-offs, a run of cable and one of pipe, two hatches for hands.
- **The hold.** It is right that it is dark; it is not right that it is nothing. A droid's lamp at one end should find the far end as a pale wall. It is full of white cloth and frost, and those hand light on. Weigh what
  the lamp's first patch throws back, and let sun that comes past an open leaf through its port count for the whole room (as the garden's floor now does, `Commons.SUN_BOUNCE`). With all eight open it should be the brightest cold place in the game.
- The plant room's walls have dark shapes on them that no object throws. Four stale pages were found and baked again on 31 December: look whether anything is left.
- FIXED: the hatch, the leaves and their turning, the wheels, ports, rails, every place in `mill_kettle*.gd` and what stands on her outside in the plays. Her rooms inside (15 to 17) stay.

### Job G, written out: the commons' floor, its windows and its seats

Now: `floor()`, `skin()`, `sill()`, `seat()`, `furniture()` in `tools/blender/commons.py`; pictures `tour/crew/c01in.png`, `c04garden.png`, `c05back.png`, `c07floor.png`, `c08window.png` (13 of 20).
The floor is a third of every picture and is speckled grey with a joint now and then. The glass is dark with black brush strokes on it. The seats are white trays with slots.

```
NAME          The commons' deck.
WHAT IT DOES  Forty people walked on it in socks.
REAL TRADE    Ships cover a steel deck where people live with something poured or laid that is warm, quiet and does not burn: a mineral mix trowelled on, or thick sheet stuck down and welded at its seams.
HOW           Trowelled on in bays between bronze strips, ground flat, sealed. Under it steel, that works; so it has cracked along the frames and been filled.
WHY SO        Carpet held the damp. The first garden leaked.
WHO MINDED IT A rota on the galley door. Whoever lost at cards.
A HUNDRED YEARS LATER   The seal is worn through where people went: door to galley, galley to the long table, round the tree, to the best window. There it is pale and dull; along the walls it is dark and still has a
              shine under its dust. The sun has bleached the shape of each window into it, and the shape of a rug that is gone. Water stood by the garden's rim and left rings.
SEEN FROM 20 M  Paths. You can see where they lived without one of them in the room.
SEEN FROM 1 M   Filled cracks in a slightly wrong colour. A bronze strip bright on its high side. Four dents from a table's feet. Chair scrapes.
LEAVES OUT    Speckle like a hospital corridor. Tiles in odd colours. A mirror.
```

```
NAME          The windows.
WHAT IT DOES  Hold air in, and let forty people see out.
REAL TRADE    A ship's window for vacuum is several panes with gaps: one to hold the air, one to spare, one outside to take the grit, one inside to take the hands. Each has its own faint reflection.
HOW           From inside you see: the hand pane, scratched and wiped; the room's lamps in it twice, a finger apart; the frame going back a hand's depth in steps with its gaskets; outermost the grit pane, pitted. In sun each pit is a spark.
A HUNDRED YEARS LATER   Dust lies on the ledges and in the lower corners and thins upward; nothing streaks, for nothing ran, but for one pane where water came down inside. Foreheads and hands at the height of a head, on the best one. One hand pane gone, taken out with care, its clips still there.
LEAVES OUT    Black smears. Rain. Frost flowers (it was kept warm).
```

- **Seats and tables** near the windows and the garden: how made, held, touched, mended (part 1). Bent tube or folded sheet with a real edge, cloth that has a seam and a sag, worn where people sat, bolted to the deck by feet that can be let go. Not white trays with a slot.
- Paths, bleaching and stains belong to the room and not to the tile: they come from one plan of the whole floor (as the hall's deck now has, `tools/deck_plan.py` on branch `hall-decks`: read it, write your own).
- The sun's patch is the brightest thing here, and the floor throws it back over the whole room (`Commons.SUN_BOUNCE` 12): a floor that is paler or darker as a whole changes the room. Keep its mean colour within a tenth, or weigh the bounce again and show both.
- FIXED: walking height, the way down to the wheel room (`way`), the weld, the wreck, the garden's rim, creepers, where seats stand (people sit on them at the end: `folk_*`, `mill_forty*`), everything the creature's visit counts on, solids.

### Job F, written out: what hangs over the hall, and its far end

Now: `crown()`, `highbay()`, `crane()`, `belt()`, `bridge()`, `shoulder_solid()`, `shoulder_window()`, `frame()` and the blast door with its wall (`leaves`, `EndWallOpen`) in `mill_hall.py`; pictures `-16up`, `-17far`, `-29crane`, `-10length`, `dark-02over`.
A new set, `over`. What is above a player is seen in almost every picture of the hall and is flat grey boxes with one oval pressed in it, over and over.

```
NAME          The lift rail (in the files: Belt).
WHAT IT DOES  Lifts the cold plates out of the drums and carries them to the bench, without touching them.
REAL TRADE    An overhead travelling hoist: a runway hung from the frames, something that travels, something that grips, stops at both ends, a feed for its power, a walkway or a hatch to
              get at it. Only the grip, which is a magnet, is invented.
HOW           Two plate girders with stiffeners, flanges you can see the thickness of, spliced every eight metres with a plate and forty bolts. Between them the magnets, a pale row in potting, each with two leads to a bar that runs the
              length. It hangs on rods with a turnbuckle, two at each frame, with a sway brace to the wall every third.
WHY SO        The crane was always wanted elsewhere.
WHO MINDED IT A fitter on their back on a plank laid across the flanges. The plank is still there.
A HUNDRED YEARS LATER   Three magnets have let go of their potting and hang by their leads. Dust lies on every flange that faces up. One splice has half its bolts and a clamp.
SEEN FROM 20 M  Two straight dark lines down the length of the hall, cut into lengths, with pale teeth between.
SEEN FROM 1 M (from the bridge)   Bolt heads with a chalk tick on each. A load written on the web, and the date it was tried.
LEAVES OUT    Ovals pressed in plate. A belt. A box with no way in.
```

- **The roof.** It is the inside of a hull: ring frames, long bars through notches in them, plate, and hung under these the thick grey cloth that kept the noise and the heat in, pinned on washers in rows, gone in places so the plate shows with its
  frost-pale welds. One bay repaired in new plate. Pipes run along it on hangers in a family of three. The high lamps hang on two chains each, with a cable; some out, one down to one chain.
- **The crane** stays orange, a third darker and chalked: plate girders and not cushions, a footway with a rail along one, its number and its load, wheels in boxes with a wiper, festoon cable on a wire along the runway.
- **The windows in the shoulder**: panes in deep steel frames with a drip groove and clips, outer shutters that can be seen half down behind two of them.
- **The far end.** The great door is right in colour and size (4 in white, orange): what is missing is how it moves and seals: rails above and below, rollers in boxes, dogs all round with one bent, a seal as thick as an arm, a small door in the big one with a sill to trip on. The wall
  beside it gets the hall's own frames and plate, a hose reel, a board with names and hours, pipes that go through it in sleeves. Rubbing marks at the height of the hauler's bed.
- FIXED: sizes and places of everything that is walked on, stood under or bumped into; the ore pipe; `leaves` and how they slide; the crane's hook and where the rubble's chain hangs; the lamps' places and switches; the two lamps under the rail (from job B); all solids.
- Little of this is ever nearer than five metres: spend the page on edges, splices, letters and dirt, not on fine grain. Three or four drawings of a bay, not one.

### Job H, written out: the Parasol's deck and her linen room

Now: `parasol_deck.py`, `parasol_left.py`; pictures `tour/ward/p01arrive.png` to `p07racks.png`. What each thing on it is stands in `2026-12-27-the-bright.md` and holds. This is what the pictures do not yet say.
It is one pale plate as big as a field under a black sky, with small things a long way apart, and nothing tells you that people were carried over it, or that a light has gone round it for a hundred years.

```
NAME          The top deck. The nurses said "upstairs".
WHAT IT DOES  Lets people walk from the lock to the ward and the stem in the open, in the shade.
REAL TRADE    The outside of a station today: cloth-covered shields in panels a person can lift off, handrails on short posts in two rows along every way that is used, sockets to stand in, lines clipped along the rails, and numbers on
              everything, because from up close every panel is like the next. Only walking on it with feet that hold to steel is invented.
HOW           A steel road, 1.6 m wide, goes from the lock to the stem, from the stem to the rail, and along the rail to the ward door. Beside the road it is not steel: it is quilted cloth over a grit shield, laced panel to panel, a
              hand's depth higher than the road, with frames showing through it as low ridges every 2.4 m. Hatches, vents and standpipes come up through collars.
WHY SO        Steel all over was twice the weight and rang in every ward.
WHO MINDED IT Whoever had the watch at the stem, once a watch, along the line, with a hand on it.
A HUNDRED YEARS LATER   Between 20 and 50 m from the stem the light has gone over it 10 million times: the cloth there is brown, stiff and split, and under every split the next sheet shines. Inside 20 m it is as white as it was made. The edge
              between the two is an arc, as sharp as if drawn with a compass, and it runs over road, rail, trolley and wall alike. Where something stood in the light all that time its shadow is still white behind it, and where a thing has
              been moved since, its shape is left.
              The road is worn bright by feet down its middle. Twenty-four beds went over it in one day: two thin lines beside the bright one, and scuffs where they turned at the rail.
THE PLAYER    Finds the way by hand and by lamp. Reads the arc, and knows before the light comes round where it will be.
SEEN FROM 20 M   White ground in low quilted fields with a dull steel path through it, posts and a line along it, and a brown country beyond a curved edge.
SEEN FROM 1 M    Lacing. A torn grommet. A panel's number, sewn on. A boot's scuff in brown dust that has never been blown away.
LEAVES OUT    One flat plate. Speckle. Paint in stripes. Anything dropped and just lying there: nothing falls here, so what is loose is tied or gone.
```

- **The wall of the ward and the stem's screen** get what such walls are made of: cloth laced over frames, or folded plate with a seam you can follow, hand holds, vents, the shutters' grips in a row with the line that nurses followed. PARASOL stays, larger than a person, worn from
  the brown side in.
- **The linen room** is black from end to end in `p07racks`. A lamp in it must find pale cloth: forty slots, five sheets in sleeves, blankets folded square, names, and the bleached stripe under the seam in the roof. Draw the rack as a rack (uprights, runners worn by sleeves, a stop at the
  back), not as a grid.
- **The dark deck**: a droid's lamp and the shade's faint glow are all there is within 20 m, and it should still read as white ground. Say how it is lit (`parasol_deck` layer, `MillParasol*`), and weigh it as the hall's dark now is: black below 11 %.
- **The far view stays right**: `Copy` stands for this deck from afar and is put away when somebody is on it; its colours must meet the new ones, arc and all.
- FIXED: every place in the table "Measured", all in `mill_parasol*.gd`, `mill_glare*`, what a hand holds and what casts the shaft's shadow (walls, alcoves, rail, trolley), solids and walking height on the road; the quilt may be higher than the deck only where nobody is asked to walk, and
  a foot that steps on it must not catch. The plays `q:*` and rules `glare`, `ward_*` say whether it holds.
- Not more than 120,000 triangles more on the whole deck; cloth panels come in four drawings and are told apart by where they lie.

### Job I, written out: the Pour

Now: `melt.py`, `mill_pour.gd`; pictures `other1/y04pour.png` to `y07wall.png`. What is in it, the wagon, the four troughs, the door, the long window and the winch are settled in `2026-12-26-the-yards.md` ("The Pour from within") and hold. This is what the pictures do not yet say.
It is a box with one good machine in the middle. Six bays of wall are one bay six times, the floor is one plate many times, and nothing in the room knows that iron has been open in it for a hundred years.

**The sums, before the cards.** The open melt is 1.7 m² at about 1,600 °C. Iron at that heat gives off 5 to 8 Pa of its own vapour, and in a vacuum nothing holds it back: 14 to 22 kg an hour for every square metre, so **some 25 to 35 kg of every heat boils off and lands in this room**. It goes in straight lines, as light
does. On a side wall that is 3 to 4 thousandths of a millimetre a heat, most of it between 4 and 9 m up, where the wall can look down into the pot; hardly any below 1.5 m; three times as much on whatever hangs straight above. In a thousand heats it is over 3 mm thick and begins to come away in leaves, and leaves that fall in the pot spoil the metal.
*Real:* furnaces that melt in a vacuum have the same crust and must be scraped of it, and machines that lay metal on glass in a vacuum are lined with loose shields, taken out when the crust begins to flake. An old lamp bulb goes brown and then grey for the same reason. *Stretched:* only the size of the room.
*Checked and thrown out:* a wall burnt by the melt's heat. At 10.7 m it gets 360 W a square metre, a quarter of what sunlight gives. Paint does not burn at that. The brown on the walls is iron, not scorch. **Scorch is real only on the hearth, on the pit's lip and on the flue over the pot.**

```
NAME          The Pour. The shields in it are "slips": you slip one off, you slip one on.
WHAT IT DOES  Melts, pours downward into four troughs, lets four bars set, lifts them out, stacks them.
REAL TRADE    Two trades in one room. The casting bay of a steelworks: a pit, a dry floor nobody is allowed to wet, moulds standing in a rank to cool and to be looked at, sand to catch what is spilt, a walk along the wall above the heat. And the vacuum coater's
              chamber: loose sheets over everything the metal can see. Invented: no air, so no smoke, no rust, no roar.
HOW           The walls are frames with the services behind and plain steel plate in front up to a person's reach. From there to the roof the lining is slips, one metre by 2.75, each on two hooks along its top edge, in tiers that overlap like slates. A heat is
              74 minutes. When a slip sheds leaves it is unhooked from the walk, handed down, beaten flat and clean outside, and hung again wherever there is a gap. So their numbers are out of order.
WHY SO        Scraping a wall takes a crew a week with the pot cold. Changing a slip takes two people one heat.
WHO WORKED IT Four: at the coil's board, at the skimmer, at the wagon, at the long window. And the shield hand, who went round after them, one bay a week.
A HUNDRED YEARS LATER   The bloom. Pale green-grey at a person's height, straw at three metres, brown at four, dull grey iron above that, and it lies only where the pot can be seen. Every pipe, frame and bracket has kept its own shadow, clean and sharp-edged, on the wall
              behind it, and all the shadows point away from the pot. Where a thing was taken away its shadow stays. New slips are pale among brown ones. Some have curled off their lower hook. Three are gone.
THE PLAYER    Sees which way every shadow points and finds the pot by it. The slip that is clean says somebody was here late.
SEEN FROM 20 M   A room dark brown-grey above and pale green below, as if filled from the top; one torn flue of black sheets over the pot; a walk along one side.
SEEN FROM 1 M    Chalk marks of heats. A slip's number, struck out and painted again. A leaf of grey iron, thin as paper, curling off an edge.
LEAVES OUT    Soot, rust, drips, glow. Ladles: metal here falls straight from the pot, nobody carries it. Chains hung about for effect. A crane. Scorched wall paint.
```

- **The flue.** Over the pot the roof is a round hole into the turning arm. What went straight up was to go up there, and not on the lamps and the rail: so three rings of slips, rolled, hang under the hole, 4 m across, down to 7 m over the floor. They got three times what the walls got and the heat besides, and nobody could reach them with the pot full.
  Black, curled, two hanging by one corner, half the lowest ring gone, a gap where the works' rope goes through. The rail for the bars passes 0.25 m outside it. **This is the room's outline.**
- **The walk.** On the side of the troughs a gallery runs 5 m up from the third bay to the window wall and down its ladder. From here slips and lamps are changed and the shield hand looked into the pot. The wall under it is clean: it stands in the walk's shadow.
- **The rank.** Under the walk six spare troughs stand on end against the wall, 3 m tall, strapped back. A trough lasts about a hundred heats before its face crazes; then it goes back in the pot as metal. One place empty. One cracked from top to bottom, with a chalk cross.
- **Six bays on each side, six different days' work.** Toward the bars' stack: rubbed bright by bars at knee height. Skimmer: plate taking splashes, tools under it. Rank. Window: the watch's hooks. By the winch: the board. By the bins: dented where the basket swung. One bay open: frames, and two pipes lagged and strapped, and the ship's own number on the frame.
- **The floor.** Long plates laid along the hall, not chequer: tread only at the pit's lip, the lever and the wagon's crew. Around the pit a shallow tray of dry grit, held by a curb, to catch spills: metal on bare plate sticks to it and takes the plate with it. It has the last rake marks in it. No wind. Spatter lies in it as flat grey tears, largest nearest the
  pot. Three lanes are worn down to steel: pit to stack, bins to pot, window to lever.
- **What two readings added.** A cooling bed by the stack: old rails on edge, four bars on them, one crooked, so that iron touches iron along a line and no more (a real cooling bank is just that). A slip on two timbers where slips were beaten, its crust half off, and the leaves that came off it lying about and along the feet of the walls.
  The pot is as dirty as the walls are: iron that boiled off the melt sits on its wraps, posts, jaws and rim, brown thinning to nothing at the pit's edge, a broken crust on the lip and ten runs that froze on their way down. It is condensed metal, not soot: nothing burnt there. Each bar shows where it was pulled, and is rusty where it was cut.
  Each lead goes into the bank through a flange with six bolts, and there are seven different labels on the cans instead of one.
- **The pot itself, drawn again after the third look.** It read as a barrel: four fat bands and eight pale boards. *Real (coreless induction furnaces; HAER's drawing of one at Southern Ductile, patents US 5197081, 5247539, 5987054):* the coil is one length of heavy copper tube wound as a screw, with water in it, taped and varnished, its turns held a finger apart by boards with a stud through to each;
  outside stand upright yokes, packs of thin steel sheet clamped between two plates with bolts through, pressed on the coil by screws, or it hums itself loose; the ring on top is in two halves with a board between, or it would be one more turn and melt. So here: thirteen turns of 86 x 74 mm at 98 mm, amber to black toward the lip, bare copper in seven places where the tape burnt off; eight yokes, each
  with a bar behind it and three screws; six stubs with a clip and what was left of a hose. *Ours:* the copper fingers inside instead of a rammed lining, as a cold hearth for titanium has them. No hoops: hoops make a barrel. What is on it is reckoned from the pot's own middle and not the hall's, for it is lifted and thrown.
- **The star it sits in** was brought in through the window in halves: a bolted joint in every arm, welds as thick as a finger, iron dust on all of it but a foot's breadth down each arm.
- **The wall with the window** is not lined all over: dado at both ends, plate where somebody wanted it, seven slips before what the pot could see, one place holed and a plate welded on. The window's throat is matt black, for whoever aimed by it had the sun in it.
- **The floor's dust** lies thin over all of it, and in it the last tracks: whose foot, from the bins round to the stack, and what was dragged.
- **The three pipes overhead** go through the roof in one bolted plate with a sleeve to each, and hang on two bars: a stranger took their ends for ends.
- **Heat goes out** through the roof and the flue to the sky and into the arm's iron; the floor under the grit keeps a slab of iron blocks. Bars on the stack stand on edge with a hand between them, because they shine their heat at each other.
- **The light.** Lamps hang under the walk and at the ribs, pointing where hands were: pit, stack, rank, lever. One is dead. What is between them is dark and can still be read. The bloom takes light: the top half of the room is darker than the lower, and that is right.

FIXED: `MillPour`, `MillTurn` constants, `pour.py`'s solids; the pot, spout, dogs, cans, baskets, winch, windlass, wagon, door, window, trench, leads and everything the plays touch; walking height; the works' rope and the rail with its hoist; the good things already there: the banks over the pot, the winch, the frozen bent bar, the heat book.
MEASURES: frames every 5.533 m from x -13.80; wall face 10.73 m from the middle; roof beams 11.70; slips 1.00 × 2.75; walk 5.0 up, 1.20 deep (0.65 clear of the ribs), rail 1.08; troughs 3.04 long, 0.34 wide; flue 2.0 from the middle, 12.0 down to about 7.3; tray's curb 0.034, so that a foot slides over. Not more than 200,000 triangles more, two pages of 4096 more, no shared planes.

### Job J, written out: the weigh house inside

Now: `weigh_house.py`; pictures `tour/gate/g01door.png` to `g05porch.png`. The house's story stands in `2026-12-29-the-weigh-house.md` and holds. This is what the pictures do not yet say.
It is one drawing of a wall set down thirty-one times: a frame and a flat every metre from floor to roof, a blank panel under them that burns white in one's own lamp, a floor with clouds on it, and across the middle fourteen metres of blank girder. Nothing in it says that crates came through here
for ninety years, that people slept behind those bars, or who was cheated.

**What came in.** The Harrow cannot cut a bearing, spin cloth or grow a lemon. The ring's other side could. Whatever came through the ring was put down here first: crates with their straps on, drums, bales, a bed, once a piano. It was let in as far as the pen and no further, because a kilo that
comes in has to be matched by a kilo that goes out, or the ring will not hold. So everything in the pen was "not yet paid for" until as much slag, or ore, or scrap, had gone the other way. The goods waited in there, and whoever had sent for them waited with them: two days as a rule, for a big
lot three weeks. They kept count on the wall.

```
NAME          The weigh house. The keepers said "the floor", the boats said "the turnstile".
WHAT IT DOES  Finds out whether what came in has been paid for with as much going out.
REAL TRADE    A balance compares two weights and needs no number of its own; it only needs something that pulls, and here the floor pulls (invented, as before). A cargo hold for the rest: a floor of plates with rows of holes to hook a strap
              into, rails along the walls at the height of a crate's middle, battens so that a load that swings strikes something that gives.
              Where nothing pulls, one cannot weigh, one can only shake. On Skylab they sat in a chair on springs and it was timed how fast it swung: 0.2 % out. On the station two springs pull a man by a known force and his start is measured,
              good to 0.2 kg in 100. A stone cannot be proved on the balance it is meant to judge, so each was proved that second way.
HOW           The stones were proved on the shaker, in the wall between the rack and the bars. Two cradles hang side by side on leaf springs as long as an arm, one for the keepers' own stone and one for the new one. Both are pulled back to
              the stop and let go together. If they still swing as one after a hundred swings, the stone is good and gets its lead. 60 kg on springs of 9.5 kN/m swings twice in a second, so that takes fifty seconds, and to be a quarter of a
              swing apart by the end one of them has to be half a per cent heavier: 300 g, which is as much as a hand can file off one and hope.
WHY SO        Nobody at either side of the ring trusted a number that came out of the other side's machine. Two things swinging side by side, anybody can see.
WHO MINDED IT Six keepers, two at a time: one at the rack, who put up the stones, one in the chair on the gallery with the slate, who saw the ring through the glass and the reed in a mirror on the rail. The one who had sent for the goods stood at the bars. The bolt is inside
              the pen, on the far wall, because the goods' own minder had to agree to have it drawn.
HELD          In the hall by straps, from holes in the floor to rails in the wall. A load came through the ring moving, and what came through crooked went into the wall at the height of a man's hip: that is why there are battens, and why
              only on the walls it could reach.
A HUNDRED YEARS LATER   Ninety years of trade, then the last month. The floor is bright from the door to the first pan and from the pan to the gate, and dark beside the walls. The battens by the door are chewed, three have been
              renewed in a different stuff, one is gone. The board on the gallery has boats in rows, OUT and BACK, and they agree all the way down, until the last three, with nothing at all under BACK. They were let through on nobody's word.
              In the pen lie the straps of the last lot, and its claim labels are still wired to the bars.
THE PLAYER    Reads the room by going round it: here they came in, here it was put down, here it was proved, here it waited. Sees the board before the gate.
SEEN FROM 20 M   A tall dim box of grey frames with worn low walls, a deep girder across it that carries a white-ruled black board, a cage under it, light standing on one pan of the floor and on the rack.
SEEN FROM 1 M    A batten with its edge rounded by crates and one bolt newer than the rest. Holes in a rail, bright on the side that was pulled. A claim label, folded. Five scratches and a stroke through them, eleven times.
SOUND         As it is.
LEAVES OUT    Dial, screen, ladder, crane, chains, hooks on strings. A second desk. Anything lying on the floor of the hall: people crossed here with sixty kilos in their arms.
```

**Bay by bay**, coming in, so that no two walls are one drawing. A bay is 2 m. Two thirds of each stays plain sheet.

| where | what was done there | so it has |
|---|---|---|
| left hand as one comes in (x 7), z -7 (by the door) | loads swung in at the door and struck here | battens, chewed; strap rail above, a strap hung up on it |
| left, -5 and -3 | the rack: stones put up and taken | worn plate at the height of stones; the sum; "hang" |
| left, -1 | stones proved | the shaker, let into the wall; its hundred-swing tally |
| left, 1 | the sender stood and waited | plain, greasy at the shoulder; rail |
| right (x -7), -7, -5, -3 | the big lots, stacked and strapped | battens; -5 plain for the writing PAID; rails |
| right, -1 | the wall was opened for the lamps' wires | wadding in its bags, as now |
| right, 1 | nobody came here | plain |
| door wall | in and out | plate, a rail to hold on by, PULL |
| pen, sides | goods to the roof | battens in the far corners |
| pen, far wall | people sat against it | plain, polished at a back's height, days in fives |

Above the low walls (2.6 m) every frame stays, because it holds the air in, but the flats between are no longer every 1.15 m: there are strap rails at 2.7 and 3.9 m where a stack could reach, thin stringers above that, and nothing but plate, pinned quilts and one mended bay above seven. Cables come down in one
run, in one bay. Every bay has its number, as high as a hand, 1 to 8 on the one side and 9 to 16 on the other, because the slips said where a thing stood.

- **The girder.** The long balcony is a plate girder two metres deep, 14 m from wall to wall, and the window wall hangs from it. So: a web set back between two flanges, a stiffener every metre with its corners cut so that weld and water can pass, an end plate with bolts and a knee at either wall, a splice where two lengths
  were joined. On it: the reed's white (fixed), NOT YET PAID FOR over the gate (fixed), and the boats' board, black, 3.4 m by 1.2 m, over the bars on the right. Along the bottom flange runs the lamps' cable in a tray. Its top edge is worn where they leaned over it to call down.
- **The floor.** Plates as now, two rows of flush rail with holes along the hall (x = -4 and 4) and one in the pen, dark in the holes. Its wear is drawn as one picture of the whole floor from where people and loads went, not as marks set on a plate. The pan has a lip worn through its paint, four lifting holes, a border not to be stood on.
- **The pen.** Bars in panels two metres wide, bolted together at a post, each bar through a pierced flat and welded there. The middle flat lies at 1.02 m, below the eye. The gate is a frame of flat bar with one brace, wheels under a hood, a hasp plate where the bolt goes in, a wear stripe where it slides against its keeper; ochre gone
  dull, and bare where hands took it. Left inside: labels wired on, two straps still hooked in the floor, a net on the wall, the days in fives, and a bunk folded up on the far wall, for some lots took three weeks.
- **The desk.** A sill under the glass as wide as a forearm, from the slate to the chair: a cup, a tin of lead seals, a grease pencil on its string, the cloth they wiped the slate with.
- **The roof.** Two portal frames as deep as an arm is long carry it (z = -4 and 0), growing out of the wall from 6 m up; between them light ribs, plate, a few blankets left of many, and one of those come down at a corner; the lamps on rods; a cloth air sock along it, long since limp, on rings.
- **Light.** Everything has its lamp: one over the first pan, because the reed was no good if the pan could not be seen; one on the wall over the rack; one at the door; two in the pen of three; one at the window for the slate. Of the roof's three only one burns. Nothing glows that is not a lamp.
- **After the first reading** (31 December: 11 of 20 three times, "a school gym with a police cell in it"). Full-height battens read as wall bars: now five, no higher than a load strikes (0.3 to 1.5 m), at gaps made by eye, one split, one hanging by one end, one gone. Closed white circles read as a court: now
  broken arcs worn to the metal. Floor rails lie 5 mm below the plates. One torn blanket had been set down five times: now there is one.
  Not followed, and why: the gallery keeps its single rail, because its solid is one bar and droids go under it, so a second would be walked through; the bars stay round and as far apart as they are, for goods and not people were kept behind them; the names under PAID stay crossed out, being fixed writing.
- **After the second reading** (31 December: 12, 12 and 9 of 20, wide, near and gallery; both readings are used up, so what follows was not scored). Pale squiggles lay on every surface: they are in the scan Plastic018B itself, in its shine and its relief. Floors and
  sheets now take next to nothing of either from it (`STILL` in `kit/skin.gdshaderinc`) and have the skin of rolled paint and thin straight scratches of their own. The cloth pipe ended in the air: it now goes out through the wall over the window. Behind the battens one saw
  black: the frame there had been taken for hidden and thrown away. The plate bows a third as much, so that it no longer hangs like cloth under the stringers. Rims were let down on the pans and nowhere else. The deck's joints and its screws, every 0.3 m, are drawn by its shader and are no shapes: as shapes they shimmered. The rail's paint is darker.
  Still open: the shelf is out of reach of the chair (both fixed); saw-teeth in the shadow under the strap rails; no worn lane one would name from the door; the roof and upper walls plain; no dust on what looks up; the net's two points; straps flat; panes that mirror lamps and nothing else.
- **The second round** (31 December). A hundred years of dust, and what it has edges against. `tools/weigh_plan.py` writes a fourth channel, how thick it lies on the floors: most along the walls and under the bench, little where people went on walking after the sweeping stopped, none where lots, drums and
  stones stood until the very end (`STOOD`). On everything else it lies by which way a face looks (`FALLEN` in `kit/skin.gdshaderinc`, `"with": {"fallen": ..}` per paint); on the bench there is a clean print under every stone and one with no stone on it. Dust also ended the two bright blobs on the floor by the gate: they were the pen's lamp at
  (4.0, 2.85, 5.0), `gate_low`, mirrored in trodden deck paint of roughness 0.40. The lane is bare steel, dark between its glints, on pale dust.
  The shelf is gone. The chair's own post carries an arm with a board, folded back beside the seat; the switch of the slate's lamp is on the frame before the chair, its pipe comes up through the sill; two hooks and one coat on the next frame but one; the sill is rubbed bare where they leaned.
  The panes have a shader of their own (`kit/pane_weigh.gdshader`): dirt lit from the side, wiped by a sleeve before the chair only, and the room mirrored by following the ray back into the box. The lamp turned to the roof was left by whoever took the blankets down; the drawn lamps all shine down, so `mill_gate_room.gd` turns that one.
  The strap rails are a piece of their own that throws no shadow (`HouseRails`). The fallen blankets are cloth on both sides, not foil.
- **After the third reading** (31 December: 15 wide, 15 near, 13 gallery, of 20, no zero; what follows was not scored). Dust and lanes no longer lie in clouds, which looked damp; bare steel is metal now and shines; the plates' joints have a lit edge; the lamps over the pan, the rack and the slate give more. The wall under the glass is
  jointed, but not where DO NOT LEAN A HOOP ON THE GLASS stands. On the post before the chair hangs a box to speak into, on the lamp's own pipe. Welds on the bench and the arm; the pans' eyes are sunk; the lead of the lamp turned to the roof ends in a box. Not done, and why: the slate stays in front of the ring, for it was set where whoever
  sat there saw it against the ring; the row of stones stays in order, for their places are what hands use; no tray along the wall over the glass.
- FIXED: every `MillGate` constant, all solids and walking height, reed and its white, rings, sleeves and stones, gate, bolt and lever, chair, slate; all that is written (NOT YET PAID FOR, PAID, the sum, pull, hang, bolt, reed, glass, pan 1 and 2); the opened wall; nothing deeper than a hand out of the solid wall below 6 m, or a
  hoop clamped there would hang in the air.
- Not more than 200,000 triangles and two 4096 pages more than now.
- What is real and what is stretched: the two ways of finding a mass are real, with their figures ([Skylab's chair](https://www.researchgate.net/publication/338029982_Evaluation_of_the_Dr_William_Thornton's_Skylab_BMMD), [the station's](https://www.nasa.gov/wp-content/uploads/2018/09/roi_iss_facilities_april2021.pdf)); rails with holes and
  fittings are what aircraft holds have ([one holds 1.8 t upward](https://www.cargosystems.com/product/40340-21/)). The sums for the shaker are ours: k = 4 pi^2 f^2 m, and a quarter swing in a hundred is 0.25 % of time, so 0.5 % of mass. The pull of the floor is invented.

## 7. When is it done
15 of 20 by a reader who has not seen it before, no zero, measured on every picture; pictures from the reader's own places (`tour/`), plus one from a metre away and one from the far end. Then the hall's light is baked again with everything in it, and the usual checks.
