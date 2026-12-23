# The power economy

Status: first version is in the rules (`game/mill/mill_power.gd`) and tested. Nothing is drawn yet;
the last section says what the view should show.

## The loop

Find a source. Get its power to something that is dead, by a line or by hand. See how the ship
takes it: what dims, what labours, what runs hot. Choose what stays on. Then make the line good, so
that the section feeds itself and has something to give the next one.

The ship is a tired body, not a fuse box. It leans before it falls, and where it leans tells you
what is wrong.

## Four ideas that work on each other

**1. It sags before it lets go.** Ask for more than there is and nothing trips: lamps dim and
machines slow by just that much. So 13 kW on a 12 kW burner is a choice, not a mistake. Past one
and a half times the supply the ship groans for four seconds, then drops one thing: the last that
came on. Not the lot, and never the mill that feeds everything. *The decision:* what to turn off.
One canister will start Mill 1, slowly, if you put the hall back in the dark to do it.

**2. A line has a width.** A cable carries 12 kW without warming. Above that it glows, and what is
beyond it goes dim. It never burns through. *The decision:* everything down one long chain, or a
second cable beside the first, or a shorter way round.

**3. A flywheel is power you can carry.** A caged wheel, the mills' ring drive made small. It fits
any socket. It fills only on what is spare (45 seconds at the burner, three minutes at the cell),
gives only what is short, and in the hand it turns for ever, so there is no race to the far end.
Stood in the grinder it carries the peaks. Stood in the blast door it opens it before any mill has
turned. *The decision:* run a line, or walk. One lies far down the hall, still singing after a
hundred years: you hear it before you see it.

**4. The ship has one ache at a time, and it moves.** Two kinds, told apart by where it is dim:
- *A tired line* is good for only 3 kW, and runs hot above it. Only what is **beyond** it is dim.
  Lay another beside it, use it for something small, or wind it up, grind it and print a new one.
- *A sticking machine* asks for 3 kW more than it should. **Everything** sharing its supply is dim
  and one machine is labouring. Turn it off and on again.

They meet: a sag you could live with becomes a nuisance when a machine sticks; a wheel stood at the
right place buys time; a second cable cures both a wide load and a tired line.

## Read by eye and ear

| What is so | What you see | What you hear |
|---|---|---|
| Sagging | lamps lower and warmer, machines slower | everything drops in pitch together |
| About to let go | lamps flutter | a groan in the frames, rising |
| Let go | one lever falls | one heavy clunk, from that machine |
| Hot line | that cable glows dull red, dim lamps beyond it | ticking, as metal does |
| Sticking machine | it judders | it labours, lower than the rest |
| Flywheel | the wheel turns, fast or slow | a note: high is full, silent is empty |

## The mill hall now

Up to the lighting of the hall nothing has changed. After that, four quiet minutes, then the first
ache. Between waking the hall and starting the mill, power is scarce: 12 kW a canister, 6 from a
spent one, against 28 kW of machines. The wheel lies on the way to the drive. Once Mill 1 turns it
gives 40 kW and scarcity here is over, as a reward should be.

## Later sections

- **Sources with characters.** The cell: tiny, patient, for ever. A burner: strong while fed.
  A mill: huge, slow to start, and heavy enough to ride through a peak. Sails and arrays near the
  hull: plenty, but only as the ship turns to the star. Reactor: last, and it needs all the rest.
- **The great lines like the cold.** Sections are hundreds of metres apart, joined by trunk lines
  that carry well only while they are cold. Every hall you wake makes heat. So a waking ship slowly
  loses the lines that woke it, until you route coolant or leave a hall asleep on purpose. It
  settles at a level that depends on what is on. It never creeps towards ruin.
- **A board with pegs**, in the engine rooms, sets what is let go first once there are too many
  things for "the last one on" to be right.
- **Droids are loads.** H-4 drinks at any live socket, and picks the one with most to spare. Where
  you leave power is where you find your droids.
- Mills 2 and 3 are the ship's great flywheels: worth starting for their weight as for their power.

## How it has trouble without hurrying anyone

No trouble before the hall is lit, or while the mill is running up. One at a time; at least ten
minutes of quiet after each is mended, and none counted while one stands. Each grows over a minute
from nothing, then stops growing. It can dim and slow but never switches anything off, trips
anything or breaks anything. At most two lines are ever tired. The tests leave the hall alone for
twelve hours from five different states and then finish it with only what is lying about.

## Considered and dropped

- *A battery bar, or power as a number to watch.* Bars, and not this ship.
- *Lines that burn out, fires, spreading faults.* They hurry the player.
- *A flywheel that runs down while carried.* A timer in disguise.
- *A distribution board in the mill hall.* Eight machines do not need one; "last on" needs no screen.
- *Hot lines that waste power.* Dimming only what lies beyond says where to look; waste does not.
- *Cold machines that are hard to start.* Good, but it belongs with the trunk lines.
- *Scrapping parts for charge, swapping packs between machines.* Too near to other games.

## For the view

Ask these of `MillSim` each frame:

| Query | Show | Where |
|---|---|---|
| `sag(id)` 0..1 | lamp energy times `1 - sag`, and warmer | every lamp group of panel `id`; screens; loops pitched down |
| `pace(id)` 0..1 | speed of anything that moves | rollers, print head, blast leaves, pump. **`mill_game._hop_in` must multiply its eating speed by `pace("grinder")`** |
| `strain(id)` 0..1 | flutter, groan rising | lamps on that supply |
| `heat(cable)` 0..1 | cable skin to dull red, brightest near its plugs; ticking from about 0.2 | that rope |
| `stuck(id)` 0..1 | judder; sparks on the grinder, needle shake on the pump; loop rough and low | `grinder`, `coolant` |
| `docked(id, port)` item or -1 | the wheel standing in that socket. `dock(item, id, port)` puts it in, `take(item)` pulls it out. An item's `where` is then `dock:<machine>:<port>` | any power socket |
| `items[n].fuel` of a `Gyre` | wheel speed and pitch of its note, 0 to 1 | the wheel, lying, held or docked |

Events, besides the old ones (`trip` is now rare, and says the breaker had nothing left to drop):

| Event | Sound and sight |
|---|---|
| `groan {machine}` | frame groan; `machine` is what will be dropped |
| `shed {machine, asked, had}` | heavy clunk at the machine; its lever falls |
| `ail {machine}` or `ail {cable}` | a small wrong noise there: a slipped tooth, or the first tick |
| `hot {cable}` | crackle, a wisp of smoke at a plug |
| `eased {machine}` or `eased {cable}` | a settling sigh; the ache is gone |
| `dock`, `undock` `{machine, item}` | the plug sound, heavier, and the wheel's note taking up the load |
| `full {item}`, `still {item}` | a clear high ring; a run down to nothing |

**New piece needed: `Gyre`.** A wheel in an open cage with two carrying bars and one plug on its
back, about 0.45 m across and 0.30 m deep, 22 kg, origin at its middle, plug towards -z. The wheel
itself as a second piece, `GyreWheel`, so that it can turn, with a `seam` ring to glow. Held while
turning it should lag behind the hands a little, as a gyroscope does.

Then set `GYRE_READY` in `mill_map.gd` to true. Until that is done there is no wheel in the game,
because a kind without a piece stops the hall from loading. The printer learns the wheel once one
is in the game, which gives its list a seventh line; the on-screen "1-6" needs to say so.
