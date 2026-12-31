# The droids and the shy creature

Survey and design. Nothing was modelled and no game file was changed.
Pictures are in `C:/Users/LukeB/AppData/Local/Temp/claude/s/298758251354/scratchpad/droids/shots/`. Each was taken in the running game, in its own place and light, through the droid's eye.

## 1. The three worst, first

1. **M-1's make.** This is you, the second player, Tuck and K-2. 8 of 20. The head is a cream helmet over a slit with three white round eyes and an orange lip. From 1.6 m it is a cartoon face (`tuck-c-face`). The player's own hands are the same make, and they are on screen all the time (`own-e-lit-down`).
2. **H-4.** 9 of 20. The face is the front of a 1960s car: bonnet, twin round lamps, bumper (`h4-g-face`). The arms are sausages in orange and cream bands with a drum between them (`h4-j-hand`). The bed and wheels are good.
3. **The creature.** 9 of 20. You asked for heavy, not wiry. At 3 m in the garden it is four long thin arms round a small body, with skin as smooth as a shop dummy (`vg-looks`). From 14 m it already works: a low dark heap and two pale green points (`cr-b-hall-dark`). Keep that.

S-6 and the Sitter are much better. They show the same hands can do this well.

## 2. The survey

Ten lines, 0 to 2 each: outline, scale, light, large detail, middle detail, small detail, materials, wear, sameness, people were here. A pass is 15 with no zero.

| Who | Pictures | The ten lines | Score | Verdict | Why |
|---|---|---|---|---|---|
| M-1, second player | `m1-a` to `m1-f` | 1 1 1 1 1 1 1 0 0 1 | 8 | RETHINK head and hands, REDRESS the rest | "It looks like a toy robot dog from the year 2005." The body plan is sound |
| Your own arms | `own-a` to `own-i` | 1 1 1 1 1 1 1 0 1 1 | 9 | RETHINK hands, REDRESS forearm | Fingers are pale tubes between black balls. The forearm with its screwed plate is the best part (`own-g-holds`) |
| Tuck | `tuck-a` to `tuck-d` | 1 1 1 1 1 1 1 0 0 1 | 8 | REDRESS on the new M-1 | Nothing on it says house droid but the sheets it holds |
| K-2 | `k2-a` to `k2-e` | 1 1 1 1 1 1 1 0 0 1 | 8 | REDRESS on the new M-1 | A century of scraping ice, and its hands are clean |
| H-4 | `h4-a` to `h4-o` | 1 1 1 1 1 1 1 0 1 1 | 9 | RETHINK head and arms, REDRESS body, KEEP bed and wheels | "It looks like a toy lorry from the year 1965." The last review gave 10 |
| S-6, climber | `s6-a` to `s6-e`, `own-j` to `own-l` | 2 2 1 2 1 1 1 1 1 1 | 13 | REDRESS | It reads as a built machine: lenses of different sizes, a cable drum, spread feet |
| Dead climber | `husk-a` to `husk-c` | 1 2 1 1 1 1 1 0 1 1 | 10 | REDRESS | Dead a hundred years, with the cleanest white legs in the hall |
| The Sitter, S-1 | `s1-a` to `s1-h` | 2 2 1 2 1 1 1 1 1 2 | 14 | KEEP, one small repair | Its bend over the bed is the best acting in the game. Its face burns white in your lamp (`s1-e-stands-face`) |
| The creature | `cr-a` to `cr-c`, `vg-*` | 1 1 1 1 1 0 1 1 1 1 | 9 | RETHINK its mass and skin, KEEP its mind | Wiry limbs, no folds that show at 3 m |

The Forty are people, not droids, and were left out.

**Who draws it, who moves it, when it is met**

| Who | Drawn by (`game/tools/blender/`) | Moved by (`game/`) | First met, how near, how long |
|---|---|---|---|
| Own arms | `droids.py`, `arm()` line 170 | `mill/mill_arms.gd` | First second of the game, 0.3 to 0.9 m, always |
| Second player | `droids.py`, `repair()` line 40 | `mill/mill_mate.gd`, `halls/droid_model.gd` | Any time two play, 1 m and up, always |
| Tuck | the same | `mill/mill_homes.gd` line 162 | The homes at Long Tom, about 1.5 m, short visits |
| K-2 | the same | `mill/mill_fellow_body.gd`, `mill/mill_fellow.gd` | In the Kettle's ice. Later in the garden, for good |
| H-4 | `droids.py`, `hauler()` line 287 | `mill/mill_hauler.gd`, `halls/droid_model.gd` | Under the wreck in Mill Hall 4, early. Then works beside you all game |
| S-6 | `climber.py` | `mill/mill_climb.gd`, `mill/climber_model.gd` | After the ship learns it. Then it is you, so only its claws and feet are seen, or it is the second player |
| Dead climber | `climber.py`, `Husk` | a loose thing | Beside H-4's wreck. It is carried, so 0.5 m |
| The Sitter | `sitter.py`, `halls/sitter.json` | `mill/mill_nurse_body.gd`, `halls/sitter_model.gd` | Last bed of the ward. Later at the welded door |
| The creature | `stalker.py`, `kit/hide.gdshader` | `mill/mill_dread.gd`, `mill/mill_vigil.gd`, `mill/stalker_model.gd` | Glimpses at 10 to 24 m once the hall has been lit. In the garden it comes to 3.1 m |

## 3. What they share

Two boards set real machines beside ours: `droids/beside_heads.jpg` and `droids/beside_arms.jpg`.

### Fault 1: every head is one face
M-1, H-4 and the Sitter all have a rounded cap, a lying-down slit and round white lenses in a row. Two or three white discs in a slit are eyes, whatever they are called.
A real mast head has no face. In NASA's photograph one large window sits off to one side, two square openings differ in size, and four small cameras sit out on the ends. Each is a different shape because it does a different job.
**Cure.**
- Say what each opening is for. No two on one head the same size and shape, apart from a pair that measures distance.
- Glass is dark: colour 0.02 to 0.04, gloss high. It sits 12 to 25 mm back in its hood. No white lens unless a lamp is behind it.
- Nothing is centred. No jaw, no lip, no brow that curves down at both ends.
- Feeling comes from tilt, stoop, delay, and which way the lamp goes first.

### Fault 2: everything is a sausage
Arms, legs and fingers are rounded tubes of equal thickness with fat rolled ends. The covers are 7 to 34 mm thick with soft edges.
**Cure.**
- A limb is a bone, a motor, and a cover on one side only. The bone shows on the other side.
- Thick by thin: the motor drum is 1.6 to 2.2 times as wide as the link beside it.
- Sheet covers 2 to 4 mm, edges 1 to 3 mm. Castings may have 10 to 30 mm corners, with ribs and pockets.
- No cover goes round more than 200 degrees.

### Fault 3: joints are plain drums
A drum turns, but nothing shows how.
**Cure.** Each joint has five things: a flange with 8 to 12 bolts, a dark gap of 2 to 4 mm that turns, a rubber lip seal, an end stop, and a cable that crosses it. The cable is clamped before and after the joint, leaves its plug straight for at least three times its own thickness, and has enough slack for the full bend.

### Fault 4: rust and grey clouds in the middle of plates
Orange veins and pale blotches lie anywhere (`h4-j-hand`, `m1-f-leg`). They come from one world-wide painted shader. The droids have no pages of their own.
**Cure.** Give them baked pages, as the Sitter has. Wear goes only where something rubs:
- knuckles, fingertips, palm heel: bare and polished
- knees and elbows: paint through to primer on the outer 30 mm
- feet: scuffed to 60 mm up
- under cable clamps: a clean shadow where the clamp once sat
- dust on top faces, oil below seals. No rust on a flat plate, ever.

### Fault 5: door-knob screws
One domed stud, 9 to 26 mm across, is used on everything.
**Cure.** Flat hexagon or socket heads. M6 is 10 mm across, M8 13, M10 17, M12 19. M-1 is drawn small and then made 1.3 times bigger, so draw an M6 head 7.7 mm wide.

### Fault 6: lamps are flat white discs
H-4's lamps are two white balls (`h4-g-face`).
**Cure.** Put the glass 20 mm or more behind a rim. Behind it draw a grid of small cells with dark between. The rim must still be seen when the lamp is on. Under 0.1% of the picture burnt white at 4 m.

### Fault 7: four characters, one body
**Cure.** One make, but each has lived another life. See Tuck and K-2 below.

## 4. Cards: RETHINK

### 4.1 M-1's head
```
NAME            Sight head. M-1.
WHAT IT DOES    Finds a crack at arm's length, and a droid at sixty metres.
REAL TRADE      Pipe inspection heads; the camera mast of a planet rover.
HOW             A small cast box hung in a fork. It nods in the fork; the fork turns on the neck.
WHY SO          A repair droid needs three kinds of sight, so it has three openings, and they do not match.
WHO MINDED IT   Whoever was on shift wiped it. One eye came from other stores and has its own bracket.
A HUNDRED YEARS LATER   Bright scratches on the hood's front lip. A clean ring round the glass where a thumb went.
SEEN FROM 20 M  A small dark box, taller on one side, on a thin neck. One lamp to its left.
SEEN FROM 1 M   Dark glass set deep. A coil of cable at the pivot. Six bolts, one not like the rest.
SOUND           A short geared whirr when it nods. Nothing else.
LEAVES OUT      Slit, cap, orange lip, white eyes, anything in the middle.
```
- **Parts, as drawn (the game makes them 1.3 times bigger).** Box 0.24 wide, 0.13 high, 0.20 deep, 4 mm walls. Corners cut flat, not rolled.
  - Left: long sight, a tube 60 mm across, its glass 46 mm, 18 mm deep in a hood.
  - Right: wide sight, a flat pane 90 by 34 mm, set 12 mm further back and 20 mm lower.
  - Below the pane: a range port 14 mm across.
  - Left cheek: the work lamp stays where it is, (-0.176, 0.176, -0.095). It becomes a square lamp with a finned back.
  - The amber "window" light becomes a 6 by 30 mm strip on the neck collar. It means "awake". It is not in the face.
- **Aerial.** Its own piece, `M1_Mast`, without the red ball. A bare whip in a spring foot.
- **FIXED.** Pivot at the origin, hung at (0, 0.18, -0.42). Stay inside 0.373 by 0.486 by 0.251. Material names `lens`, `window`, `beam`, `lamp`.
- **MOVES.** As now. The head must look right 0.5 rad up and down, so leave the fork open that far.
- **TRIANGLES.** 12,000 at most. It has 12,022.

### 4.2 M-1's hands, which are yours
```
NAME            Work hand, left and right.
WHAT IT DOES    Holds a fuse without crushing it and hangs a droid's weight from a rail.
REAL TRADE      NASA's robot hand: every motor sits in the forearm and pulls the fingers by cords.
HOW             Steel links with pins through them. Cords run along the sides. Pads bolt on.
WHY SO          Motors in the forearm make fingers thin. Pads wear, so they change with two screws.
WHO MINDED IT   Pads were changed every season. The last ones were cut from something else.
A HUNDRED YEARS LATER   Knuckle pins bright. First two pads worn flat. Black in every seam.
SEEN FROM 20 M  Dark hands on pale forearms.
SEEN FROM 1 M   Side plates, pins, cord, pad edge, a stamped "R".
SOUND           Cord creak. A dry tick as pads meet.
LEAVES OUT      White tubes. Black balls. A glove.
```
- **Finger link.** Now 27 mm wide with a white shell. Make it two side plates 4 mm thick, 20 mm over all, dark steel, open between. A 2.5 mm cord on each side.
- **Joint.** A pin with a 7 mm flat head, not a drum. Now the drums are the widest thing on the hand.
- **Pad.** Dark rubber, 24 mm wide and 6 mm thick, with a visible edge and two screws. Finger ends are blunt, not round.
- **Back of the hand.** A lid 70 by 60 mm with four M4 screws. Pale paint, worn off the edge next to the knuckles.
- **Forearm.** Keep the length, the ram and the screwed-on plate. Open the cover underneath so the cord drums show. Pale only on this one cover, colour 0.33 at most.
- **FIXED.** Finger roots, 31 mm apart. Link 0.052, tip 0.050. The pad's face must be 0.0125 below the bone, because the game shuts each finger by that number. Palm rest at (0, -0.031, -0.074). Ram stages 0.30.
- **TRIANGLES.** All of both arms 50,000 at most. They have 50,774.

### 4.3 H-4's head
```
NAME            Load sight. H-4.
WHAT IT DOES    Measures how far off a load is, and how wide, before the hands close on it.
REAL TRADE      The sights on dock cranes and undersea arms.
HOW             Two small ports far apart measure distance. Between them a bar of light slides to and fro behind dark glass and draws a line on the load.
WHY SO          The wider apart the ports, the better it judges. So the head is wide and low.
WHO MINDED IT   Drivers knocked its corner on the same door for years. Somebody bolted a steel shoe over it.
A HUNDRED YEARS LATER   The shoe is bright. The glass is cleaned in one arc, because there is a wiper.
SEEN FROM 20 M  A wide flat bar carried low, with a square lamp at each end.
SEEN FROM 1 M   Dark glass, the slow amber line, two small ports, a wiper, a cable loop each side.
SOUND           A low motor. The wiper, once, when it wakes.
LEAVES OUT      Bonnet, bumper, round headlamps, a grille.
```
- **Parts, as drawn (made 1.18 times bigger).** A folded and welded box 0.50 wide, 0.17 high, 0.30 deep, of 5 mm plate. Flat top. Ends cut back 30 degrees.
  - Ranging ports 22 mm across, 0.42 apart, each in a square steel block.
  - Window 0.26 by 0.045, 15 mm deep, under a flat 40 mm visor.
  - `H4_Eye` becomes the light bar, 70 by 12 mm. The game already slides it 0.085 each way and shuts it. Shutting is now a shutter dropping, and it still reads as a blink.
  - `H4_Ear` and `H4_EarL` become work lamps: cast boxes 150 by 110 by 90 mm, six fins behind, glass 25 mm deep, twelve cells. They still tip on their stalks.
- **FIXED.** Pivot (0, 1.36, -0.92). Eye (0, 0.283, -0.294). Ears (0.292 each side, 0.285, -0.08). The light the game throws leaves from (0, 0.30, -0.36). Inside 0.61 by 0.434 by 0.479.
- **MOVES.** As now: 1.15 rad each way, 0.55 down, 0.45 up. The stoop, the tilt and the ear tips are its whole expression, and they are already good.
- **TRIANGLES.** Head 13,000, each lamp 1,500.

### 4.4 H-4's arms
```
NAME            Lifting arm, one each side.
WHAT IT DOES    Picks a girder off the deck and puts it over its own shoulder.
REAL TRADE      An undersea work arm. A real one reaches 1.92 m and lifts 122 kg at full stretch and 454 kg close in.
HOW             Two side plates with a gap between them. A ram sits in the gap. Hoses follow the plates.
WHY SO          A plate on edge is stiff and light. A ram beats a motor for weight.
WHO MINDED IT   Grease at every pin, once a week. The nipples are there, and so is the old grease.
A HUNDRED YEARS LATER   Rods bright where they slide. Orange paint gone from the inside of the elbow. One hose newer than the rest.
SEEN FROM 20 M  Thick shoulder, thin wrist, light through the holes in the plates.
SEEN FROM 1 M   Ribs, weld beads, pins with keepers, hoses in clamps.
SOUND           The ram's groan under load. Pins knock when it lets go.
LEAVES OUT      Orange and cream bands. Drums as big as its head.
```
- **Upper arm, 0.72 long.** Two plates 12 mm thick, 0.20 apart outside. 0.28 deep at the shoulder and 0.17 at the elbow. Three pockets each, with 8 mm ribs. All orange.
- **Shoulder.** A cast housing 0.34 across with a ring of twelve M10 heads. A drip lip of dark rubber.
- **Elbow.** A slot-shaped cover each side, 0.24 by 0.16, eight M8. A stop block.
- **Ram.** Make `H4_Cyl` and `H4_Rod` for it. Now it borrows M-1's small ones blown up 2.7 times.
- **Forearm, 0.605 long.** One casting, 0.18 to 0.13 deep, dark grey. A bolted lid 0.26 by 0.09 on the outer face. A stencil: "KEEP CLEAR" and "SWL 400".
- **Hoses.** Two each side, 22 mm thick, clamped 60 mm before and after each joint. The loop at the elbow is a new one.
- **Hand.** Keep the wrist's place, three claws, and all lengths. Each claw is a pocketed steel link. Each tip has a toothed pad held by two pins. Pads are bright on the teeth. No white.
- **FIXED.** Shoulder (0.98, 1.08, -1.04), 0.72, 0.605, 0.30. Ram ends (0, -0.175, -0.23) and (0, -0.150, -0.23). Claw roots (0, 0.098, -0.118), at 120 degrees.
- **TRIANGLES.** Upper 3,300, fore 3,300, hand 2,000, claw 750, tip 800. As now.

**Read back.** *The wreck shifts and a bar of amber light slides along under it, slow, stops on you, and shuts. When it opens again it is on the girder. You cut. It waits. The last length rolls off and two arms unfold from beside the wheels, plate and ram and hose, dragging dust. One hand finds the deck and leans. Something in the elbow knocks. It stands lower than you thought, wide, the bed behind it full of a hundred years of ceiling. The square lamps come on, left first. It does not look at you. It looks at the girder, measures it, and picks it up.*

### 4.5 The creature
```
NAME            Nobody named it. Keep it so.
WHAT IT DOES    Keeps from light and noise. Takes loose things. Waters the garden. Knocks three times.
REAL TRADE      None. Read big slow animals: a bear's shoulder, a tapir's back, a seal's neck.
HOW             A low heavy body slung between four strong limbs. Loose thick hide. Ore grown out of its back.
WHY SO          It came aboard in the rock and lives on what it finds. It climbs walls, so it is strong. It hides, so it is low.
WHO MINDED IT   One person, who taught it the rounds.
A HUNDRED YEARS LATER   Hide rubbed smooth and grey at elbows and belly. One old tear, healed.
SEEN FROM 20 M  A boulder that was not there before. Then a point of light, thrown back at you.
SEEN FROM 3 M   Folds. Weight on the near limb, and the hide sliding over it. Small careful hands.
SOUND           Breath through something wide. Pads, not claws.
LEAVES OUT      Teeth. A face. Thin legs. Anything that wants to hurt you.
```
- **Body.** Now 0.38 wide and 0.31 high at the thickest. Make it 0.55 and 0.45. By my sum its volume goes from 76 to 169 litres. New `GIRTH` table, as (along, half width, half height):
  (0, .075, .070) (.07, .115, .100) (.18, .165, .140) (.32, .225, .185) (.45, .275, .225) (.60, .265, .215) (.76, .245, .195) (.90, .250, .200) (1.02, .230, .185) (1.17, .180, .150) (1.32, .125, .105) (1.50, .075, .065) (1.66, .035, .030).
- **Limbs.** 1.45 times as thick, with the first bone sunk in the shoulder. Move their roots out to x 0.19 and 0.17. Joints must not show as knobs: hide 15 to 25 mm thick hangs over each.
- **If it is still a spider, shorten the limbs** from 2.04 m to about 1.70. The game measures the bones for itself. Check that every foot still reaches, on floor, wall and edge.
- **Feet.** One pad 0.16 wide with three short blunt toes. Not three long fingers.
- **Skin.** The folds now are 1.6 mm deep, are only painted light, and hardly show at 3 m. Add real folds in the mesh, 30 to 80 mm wide and 8 to 20 mm deep, across the neck, behind each limb and round the wrists. Keep the fine grain on top.
- **Colour.** Now 0.006 to 0.021, so nearly all form is lost. Raise worn places only, to 0.05 to 0.08. The rest stays black.
- **Eyes.** Keep all seven, scattered. They throw your lamp back, and only to you. That is how real animal eyes do it. Never a glow of their own.
- **Small hands, ore, torn skin.** Keep. Smaller and fewer rags on the limbs: they make it look thin.
- **FIXED.** Bone names S0 to S8, L0 to L3, A0, A1, F0 to F6. Front at the origin, body along +z. Front rides 0.36 above the ground and the back sags from there (`CARRY`), so check that belly and loose hide stay 0.05 clear all along. No body for bumping exists.
- **TRIANGLES.** 83,000 at most. It has 83,428.

## 5. Cards: REDRESS

### 5.1 M-1's body and legs
Keep the plan: low back, tray, two rails, four legs. Keep the hatch and the odd patch.
- Covers 3 mm, not 14. Show the frame between them.
- Hips: a flat flange with eight sunk bolts, and one cable loop over it in two clamps. Thigh: a flat box link 0.055 wide with a guard on the front only. Shin: a bare tube 32 mm across with a boot at the foot.
- One hose down each leg, in three clamps.
- Name on the left flank as now. Add on the tray: "60 KG".
- FIXED: legs, hips and foot as in section 6. TRIANGLES: whole droid 89,000 with arms. It has 89,831.

### 5.2 Tuck
The new M-1, plus what a house does to a droid. No aerial. Felt pads on feet and fingertips. A cloth shade over the work lamp. A folded towel on one rail. Paint chalky from being washed, not scratched. Small hand marks at 0.7 m, on the flank. One extra piece, `M1_House`, 4,000 triangles.

### 5.3 K-2
The new M-1, plus ice work. Fingertip pads on the right hand worn to steel. A scraper blade clipped to the left rail. Paint gone from shins and forearms, wet black below. Frost stays as the game does it. One extra piece, `M1_Ice`, 3,000 triangles.

### 5.4 H-4's body
KEEP the bed, gate, rams, wheels, tyres and bedroll. Their shapes are right (`h4-l-wheel`). They need only the new skins.
- Shoulder cover: folded plate with one straight crease each side and a bolted hatch, in place of the smooth bonnet. No grille.
- Breast plate: 25 mm steel, scraped bright along the bottom 80 mm. Two rubber blocks 60 mm thick with bolt heads sunk in them.
- The two front strip lamps go 20 mm deep behind a lip.
- TRIANGLES: whole droid 99,000. It has 99,117.

### 5.5 S-6
KEEP the shape. Own baked page. Cream shins to grey, so the yellow body reads as one machine. Knees worn on the outside. Pads of the feet scuffed. Cable drum: real cable, 5 mm, with an end that goes somewhere. "S-6" a third bigger.

### 5.6 The dead climber
It should look dead before it looks broken. Thick dust on what faces up, clean below. One leg off at the hip with cable ends showing. Lens dark. Another maker: grey-green, not S-6's yellow, and its own plate, "C-2". Keep size, middle and 21 kg.

### 5.7 The Sitter
KEEP. Two repairs. Its cap and the blanket burn white in the sun and your lamp together: bring the cap's colour down to 0.33. Its face is the third slit in the family, so make its lenses dark and one of them clearly smaller. Do not touch joints, poses or blanket.

## 6. FIXED numbers

Metres. x right, y up, front towards -z. All paths from `game/`.

| What | Number | Where |
|---|---|---|
| M-1 body, head, name | y 0.615; head (0, 0.18, -0.42); name (-0.2235, 0.075, 0.10) | `halls/droid_model.gd:62` |
| M-1 hips, thigh, shin | hips (0.17, -0.03, 0.40) each way; piece +0.05; thigh joint x 0.20; thigh 0.30 | `halls/droid_model.gd:65-67` |
| M-1 foot | bottom 0.396 below the knee | `tools/blender/droids.py`, `M1_Shin` |
| M-1 arms on the body | (0.155, 0.03, -0.52), scale 0.86 | `halls/droid_model.gd:71` |
| Collar and wrist | -0.318 and -0.328 along the forearm | `halls/droid_model.gd:72` |
| Size, upper, fore, stage, grip | 1.3; 0.27; 0.38; 0.27; (0, -0.031, -0.074) | `mill/mill_arms.gd:8-15` |
| Your shoulders | (0.30, -0.31, 0.02) | `mill/mill_arms.gd:94` |
| Finger pad | 0.0125 below the bone | `mill/mill_arms.gd:228` |
| Finger roots and link | 0.031 apart, -0.098; link 0.052 | `mill/mill_arms.gd:406-411` |
| Walking shape | round 0.27, high 1.3, middle 0.67 | `mill/mill_mate.gd:52`, `mill/mill_homes.gd:163` |
| Coat leaves bare | names with Finger, Tip, Cutter, Head, Hose, Lens | `halls/droid_model.gd:40` |
| K-2 lamp, hands, stride | (0, 1.02, -0.38); (0, 0.80, -0.92); 0.62 | `mill/mill_fellow_body.gd:8-11` |
| H-4 shoulder, arm, forearm, hand, hub | (0.98, 1.08, -1.04); 0.72; 0.605; 0.30; 0.42 | `halls/droid_model.gd:81-85` |
| H-4 bed hinge, gate | (0, 0.90, 1.50); (0, 0.885, 1.585) | `halls/droid_model.gd:96-97` |
| H-4 head, pulse, ears, name | as in 4.3; pulse (0, 1.205, -1.345); name (0.682, 1.035, 0.60) | `halls/droid_model.gd:104-105` |
| H-4 wheels | x 0.80; z -0.72, 0.36, 1.18 | `halls/droid_model.gd:106-108` |
| H-4 rams, claws | see 4.4 | `halls/droid_model.gd:125, 134-137` |
| H-4 bed floor and room | 0.965; z -0.10 to 1.44; 1.16 wide; 4 things | `mill/mill_hauler.gd:65-68` |
| H-4 solid | 1.8 by 1.3 by 1.0 at (0, 0.85, -0.85); 1.8 by 0.75 by 1.95 at (0, 0.575, 0.62) | `mill/mill_hauler.gd:89` |
| H-4 head light, head range, hands at rest | (0, 0.30, -0.36); 1.15, -0.55 to 0.45; (0.72, 0.46, -1.78) | `mill/mill_hauler.gd:91, 350, 417` |
| S-6 lengths, hips, stance | hip 0.075, thigh 0.30, shin 0.36, sole 0.064, high 0.30 | `mill/climber_model.gd:7-24` |
| S-6 solid and eye | ball 0.15, high 0.23, eye (0, 0.50, -0.20) | `mill/mill_climb.gd:10-12` |
| The Sitter's joints and poses | all of the file | `halls/sitter.json` |
| The Sitter's solid | 0.26, 1.6 | `mill/mill_nurse_body.gd:64` |
| Creature ride, stance, back | 0.36; (0.30, 1.06), (0.52, 0.62); nine rises | `mill/stalker_model.gd:9-15` |
| Creature's look | comes to 3.1, shies at 2.3 | `mill/mill_vigil.gd:27-28` |
| Where H-4 and the dead climber lie | (-11.4, 0, 54.0); (-14.0, 0.2, 51.6) | `mill/mill_map.gd:211, 215` |

Sides are mirrored. Lamp surfaces must keep their names (`beam`, `lamp`, `window`, `lens`), or the droid cannot be woken.

## 7. The work

**The caller goes first, alone,** and touches the shared files once.
- `halls/droid_model.gd`: load `droids.glb`, then let the new sets `repair` and `hauler` replace pieces of the same name. Let `piece()`, `coat()` and `lamp()` work with the new skins. Lines 104 and 110: `H4_Cyl` and `H4_Rod` in place of M-1's, at their own size. New optional pieces `M1_Mast`, `M1_House`, `M1_Ice`.
- `mill/climber_model.gd`: the same for a set `climb`.
- `halls/skins.json`, `tools/marks.py`, the room list in `tools/build_skins.sh`, the names left out in `tools/build_models.sh`, `dev/loose_ends.gd`.
- **Do not delete `droids.py` or `climber.py`.** Sixteen other scripts take `KEEP` and `lean` from the first. `sitter.py` takes `limb` and `pressed` from the second.

### What the caller has done

The shared files are ready. Nothing looks different until a set is baked.

- `DroidModel.SETS` names `repair` and `hauler`, and `ClimberModel.SET` names `climb`. Each piece in `assets/models/<set>/` takes the place of the old one of its name. What a set leaves out stays as it was, so one arm can be shown before the rest is drawn.
- **Extra pieces.** A piece called `<old name>_<life>` is put on over the old one, on the same joint. The lives are `Mast` (M-1 and K-2), `House` (Tuck) and `Ice` (K-2). So the aerial is `M1_Head_Mast`, the lamp's shade `M1_Head_House`, felt on a foot `M1_Shin_House`, the towel `M1_Body_House`, the scraper `M1_Body_Ice`. These names replace `M1_Mast`, `M1_House` and `M1_Ice` in the cards. A left-hand piece has its own: `M1_ThighL_House`.
- **Paint by life.** Where `halls/skins.json` has `m1_pale_house` or `m1_pale_ice`, Tuck or K-2 wears that in place of `m1_pale`. It works for every paint.
- **H-4's ram.** `H4_Cyl` and `H4_Rod` are used at their own size once they exist. Both start at the origin and run along -z.
- **Paints** begin with `droid_`, `m1_`, `h4_`, `s6_` and `c2_`. Each job may change the numbers of its own, and of no other. `droid_lens` is dark glass. A name that ends in "glass" would be a window pane.
- **Lamps** keep the hall's names (`lens`, `window`, `lamp`, `beam`), and any surface so named glows when the droid wakes. The lamp of `H4_Pulse` must stay its LAST surface.
- **Coat.** The bright film goes over every piece but those with Finger, Tip, Cutter, Head, Hose or Lens in the name, and over every paint but those with "rubber" or "glass" in it.
- **Words** are in `tools/marks.py`: `repair()`, `hauler()` and `climb()`, a sheet each.
- `tests/droid_skins.gd` holds all this.

| Job | New file, only its own | May also edit | Never touches | Pages |
|---|---|---|---|---|
| A. H-4 | `tools/blender/hauler.py` | nothing | any other job's file | `front` (head, arms, breast) and `bed`, 2048 each |
| B. M-1, Tuck, K-2 | `tools/blender/repair.py` | nothing | the same | `hands` and `body`, 2048 each |
| C. Creature | none | `tools/blender/stalker.py`, `kit/hide.gdshader` | the same | none |
| D. S-6 and the dead one | `tools/blender/climb.py` | nothing | `climber.py` | one, 2048 |
| E. The Sitter | none | `tools/blender/sitter.py` | `sitter.json` | its own, again |

**Order.** Caller, then A, B and C side by side. D after B, so S-6 can take B's joints and seals as a pattern. E last. Inside B: hands, head, legs, body, Tuck, K-2. Inside A: arms, head, breast, skins of the rest. Only one may use the graphics card at a time.
Start A with one arm and B with one hand. Show those at 15 of 20 before the rest is drawn.

**Limits, from what is there now**

| | Triangles now | At most | Sharpness wanted |
|---|---|---|---|
| Your arms | 50,774 | 50,000 | 1,000 px a metre |
| M-1, whole | 89,831 | 89,000 | 500 |
| H-4 | 99,117 | 99,000 | 600 in front, 350 on the bed |
| S-6 | 79,623 | 79,000 | 700 |
| Dead climber | 14,645 | 14,500 | 700 |
| The Sitter | 99,671 with both blankets | no more | as now |
| Creature | 83,428 | 83,000 | no pages |

The Sitter uses two pictures of 2048 by 2048, marks and folds. The others need marks only. My sums say these pages reach the sharpness above if hidden faces are left out. H-4 has 56 square metres of surface now, much of it inside where nobody looks.

**Tests that must pass** (`game/tests/`)
- All: `mill`, `mill_play` PART 1 to 5, `dev/check.gd`, `dev/loose_ends.gd` at 0, `dev/flicker.gd`.
- A: `rescue_play` (all parts), `restless`, `restless_play`, `steel`.
- B: `restless_hands`, `restless_pair`, `net`, `net_play`, `sleeve`, `sleeve_play`, `lock`, `pick_play`, `out_play`, `kettle_play`, `yards_play`, `home`.
- C: `rescue_play` PART dread, `story`, `story_play`, `garden_play`, `sleep_play`.
- D: `rescue_play` PART climb and shape, `net_play`, and the joint check in `dev/climber_stills.gd`.
- E: `sitter`, `nurse`, `ward_blanket`, `parasol_play`.
- New pictures from the same places: `droids/run_stills.gd`, PART own, h4, mate, tuck, k2, sitter, dread, vigil. 15 of 20, no zero.

## 8. What I could not tell

- **How it moves.** I judged stills. I did not watch a walk, a blink or a lift through.
- **H-4's paint when wet, cold or in the far halls.** I saw it in Mill Hall 4 only.
- **K-2 as it is found.** My script cleared the ice to see it. I did not see it frozen in, or with its crust.
- **The creature on a wall, or carrying something.** It did not happen in my pictures. In `vg-comes`, `vg-fills`, `vg-knocks` and `vg-rears` I could not make it out.
- **Whether shorter limbs reach everywhere.** That needs trying.
- **Whether a wider creature brushes walls or furniture.** It has no solid body, so nothing will stop it. Look.
- **The card's memory** with five more pages. Measure one window before and after.
- **How tests stand today.** I ran none.
- **Elephant and bear hide sizes.** The pages I tried would not open. The fold sizes in 4.5 are my judgement.
- **The sizes inside each card** are design choices, unless a source is named.

Whole-picture measures ran from 4 to 9 of 9 on the eleven pictures I tried. They measure the room more than the droid: H-4's hand passed all nine and still looks like a toy.

## 9. Pages opened

1. Undersea arm: reach, lift, jaw, hoses, build. https://www.technipfmc.com/media/hpkjrigr/titan-4-datasheet.pdf
2. A walking inspection robot, for how motors, thin shins and sight heads are really built. Principles only; its look must not be copied. https://www.anybotics.com/anymal-technical-specifications.pdf
3. Rover mast, arm and wheels. https://science.nasa.gov/mission/mars-2020-perseverance/rover-components/
4. Rover mast head, photograph. https://images-assets.nasa.gov/image/PIA15106/PIA15106~orig.jpg
5. Station robot arms, photograph. https://images-assets.nasa.gov/image/iss073e0422335/iss073e0422335~large.jpg
6. Robot hands in fabric gloves, photograph. https://images-assets.nasa.gov/image/iss030e075419/iss030e075419~large.jpg
7. Robot hand with its motors in the forearm. https://technology.nasa.gov/patent/MSC-TOPS-102
8. Cables across robot joints. https://roboticscableassembly.com/blog/robot-dress-pack-cable-routing-guide
9. Legs, seals and foot pads. https://dev.to/richard_minsoogo/legged-robot-mechanics-and-dynamics-ch08-mechanical-design-en-3mij
10. Why eyes shine back. https://en.wikipedia.org/wiki/Tapetum_lucidum
