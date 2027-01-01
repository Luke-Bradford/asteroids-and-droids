# The sides of Mill Hall 4

The landing (`2026-12-28-the-landing.md`) set how this ship is built. This carries it down the hall: `game/tools/blender/sides.py`.

## What it is

Hull plate, pulled in a little between bulb flats 620 mm apart, seams at 2.72 and 5.82 and, above the walk, 13.4 and 16.3. Frames every
two metres with holes to save weight, a ring frame every eight. What mills hot rock needs along both walls: coolant, air drawn off, cables.
Where a hauler could hit it or grit is thrown at it, flat sheets are screwed on over the stiffeners; where it was cold behind, a quilt.
Lower is darker: a grey band to 1.24 m, where a century of wet grit was hosed at.

## What serves each bay (all of it stood here before, in the same places)

| Wall | Stands in | Serves | What is its own |
|---|---|---|---|
| 0 | port 1, 8 | three settling tanks: a clad one, a bare one, a jacketed one, filled from the main overhead, emptied down through the deck | sheets behind; the quilt over the tanks has let go at one corner |
| 1 | port 2; starboard 4 | coolant for the mills: risers off the main, straight | bare plate, for nobody could get a sheet behind the pipes |
| 2 | port 12; starboard 2, 10 | air drawn off the hall: a fan, and its trunk straight up and out | sheets close round the mouth, where grit was thrown |
| 3 | starboard 5, 12 | the tanks again, other way about; the short one lost its cladding | a sheet is off, and the stiffeners show |
| 4 | port 7; starboard 1, 7 | the manifold, other way about, lagged | a doubler welded over a crack |
| 5 | port 3, 9 | the fan, other way about | quilts beside it, for the pilot stands across the way |
| 6 | starboard 8 | nothing: cleared for a mill that never came. Blanked stubs, holding-down bolts, bare plate | its stencil says so |
| 7 | port 11 | header 2, open for repair: a pump on blocks, ends blanked, a tower of tube to reach it by | a tarpaulin nobody came back for |
| 8 | starboard 11 | the store: pallet racking with valves, flanges, drums, a hose reel | what has been taken is seen by the gaps |
| door | port 6; starboard 9 | the way through: switchgear one side, purge gas the other | |

Three pipes run straight down the whole hall, through the ring frames on brackets, and every bay takes from them: the clad main (840 across,
12.2 m up) and two smaller. They turn only to leave: at the landing to port the main stops at a blind flange, to starboard it comes down from
the roof. Above the walk 0 and 3 hold a receiver of compressed air, 4 keeps clear for the upper door and the flue, and in 6 a length of the main is out and
hangs on its chains. Two small pipes run the length at shin height and dive under the door.

At the foot of the landing (`mills.py`, EndStore) are linings for the mills in racks, a spare length of the ring drive on its cradle under a
hoist rail, and the fitters' bench. Along the bulkhead behind them: a sheet door to the pipe tunnel, the cable way at 5 m with its drops, a hole welded shut,
a ladder of flats and rungs on stand-off stays to the cable way, and what has run down from the walk above.

## The mills' ring drive

A drive wrapped round the shell, as on large ore mills since the 1980s: 48 poles, stands still while the drum turns. Eight lengths of folded sheet
bolted flange to flange, one lifting eye each, louvres on the three that breathe, water in and out on the rim. The cabinet is folded sheet on
a plinth; its cables come in through glands. The lit slits, X1 to X3 and where a part goes in are where they were.

## The throat's feet

The throat's ring rests on the deck: under its lowest clamp a box foot two thirds of a metre wide, web plates either side and a bolted sole, and a
smaller one 2.7 m to each side. A droid that walks at the ring finds steel there, not a gap to crawl into; none has a step to climb by.

## Its light

- The sun is a level lower inside than out (`MillHall.SUN_DARK`, `SUN_LIT`), its bounce counted up (`SUN_BOUNCE`): a patch on the deck keeps its
  grain and the walls can be made out by what comes off it.
- Lamps under the side walks hang on the hall's board, not on its fuse. With a cable in and no fuse they are what burns.
- One door stands in the dark: starboard, bay 9. Its way lamp is dead.

- With the hall's lamps off the sun's bounce is a quarter of that (`SUN_BOUNCE_DARK`), or the far end stands brighter than what is an arm's length off.
  The droid's own lamp is strong close by and falls off with distance (`MillGame.LAMP`, `LAMP_FALLS`). It is turned down to
  climb and to carry anything big, which would otherwise burn white (`LAMP_CLIMBS`, `LAMP_CARRIES`).
- The watch desk's screen lights the landing, not the floor under it.

## Paint and plates

Each machine the crew stood at has a colour of its own, flat, gone only at its edges: pilot olive, printer sand, reclaim heat silver, cold windows blue,
mill drive petrol. The rest is plain grey over dark iron. A maker's plate is riveted to each (`MillMap.PLATES`, drawn in `mills.py`).
`Painted(name, coat)` in `parts.py` says what one machine is painted with; the names are skins in `halls/skins.json`.

The reclaim's collar and the poles in its bore are lined with tiles 22 mm thick, two screws in each, burnt darker toward the fire. One has split and
two have been changed.

## Pipes

A bend is a true part of a circle. A pipe that meets a machine meets a boss and a bolted joint; where the machine turns, the boss is on the rim that
stands still. Every drawing logs where its pipes end with nothing at them, and `dev/loose_ends.gd` puts those ends into the hall and looks for what is
within 3 cm. It has to say 0.

## Checked against

- Bulb flats at 600 to 800 mm and frames at 2 to 3 m are ordinary for a ship of this breadth.
- A tank head is half as deep as it is wide across the radius (2:1 ellipse); a skirt has a hole to reach the drain by.
- An axial fan 3.1 m across the blade tips, 9 blades, 400 turns a minute: 65 m a second at the tip, and at 7 m a second through it 48 cubic
  metres a second. The hall holds about 107,000. The five of them change its air every seven or eight minutes, as a dusty mill would want.
- Valves are moved by a sealed drive with its own cable. Where a hand can do it instead there is a red tee, and only there.

## Budget

What counts is the card's time down the length of the hall: no more than before. By itself no wall was to cost more than the one it replaced (lower
40 to 46 thousand triangles, upper 21 to 23). Some do: lower 4 with its lagging at 74, upper 6 with its chains at 39, the other uppers at 27 to 30.

## The crew side passage (1 January 2027)

Two strangers were drawn to the pane in the crew's door by the hall panel, saw a person there, went up, and found a flat cut-out in an empty box.

```
NAME          the crew side.
WHAT IT DOES  It is how people came to the hall from where they lived, without walking through the hall.
REAL TRADE    Every plant has a clean side and a dirty side, and hooks at the line between them. Nothing of it is invented.
HOW           A passage two thirds of a metre wide along the inside of the hull. Shut at both ends, and at the hall. Air goes in at a louvre.
WHY SO        Doors straight from a cabin to a mill let the dust and the noise in.
WHO MINDED IT Whoever came off shift hung up their hat and coat here, and went on in their shirt.
A HUNDRED YEARS LATER   One lamp is on yet, on the cell that keeps the door's own. Nobody has been through, so there is no dust worn off anything.
THE PLAYER    sees somebody stand there, from across the hall. At the pane it is a hard hat on a hook, over a coat.
SEEN FROM 20 M   a small warm pane in a pale door, and a dark round thing in it
SEEN FROM 1 M    the lamp on the hat is dead, its lead over the crown; the coat hangs open; the hooks beside it are empty
SOUND         none.
LEAVES OUT    a body. A way in.
```

`tools/blender/through.py`; the coat is cut, hung and let fall as those by the crew's hall are. Only the door by the hall panel has the coat and the hat.
