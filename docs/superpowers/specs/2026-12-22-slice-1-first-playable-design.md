# Asteroids and Droids — game vision and Slice 1 design

Date: 2026-12-22
Status: approved by Luke on 2026-12-22. Built; see "As built" at the end.

This document has two parts. Part 1 is the whole-game vision, kept short, so
that Slice 1 is built pointing in the right direction. Part 2 is the design
for Slice 1, the first playable, which is the only thing to be planned and
built from this document.

Throughout, **Decided** marks what Luke (the owner) said or approved.
**Call** marks a choice made while writing this up that Luke has not
explicitly weighed in on; those are open to correction.

---

## Part 1 — Vision

### What it is

A first-person game played through the eyes of a droid on a dead mining ship.
The crew are dead and the droid does not know why. The player brings the ship
back under control, repairs other droids and puts them to work, then mines
asteroid belts and planetary rings, refines ore, fabricates parts, upgrades
the ship and sells surplus. The cause of the crew's death is learned
gradually.

### Why

Luke is making this for himself first. If the first playable shows there is
something there, it may later be released commercially. So the priority is to
find out cheaply whether it is fun, without making choices that block a
release.

Luke does not plan to be involved in building it. His part is approving
designs and playing builds to judge whether they are fun.

### Decided

- The player is a droid. Everything is seen in first person, through droid
  eyes, in-world computer terminals, CCTV and other droids' cameras.
- The ship starts in an emergency state and must be repaired. Taking the
  bridge gives ship-wide control: resources, status, decks.
- The ship has decks such as engineering, mining and forges, launch bay,
  science and medical.
- Broken droids can be repaired, brought under control, and help on the ship.
- It is a mining ship. The player scans asteroid belts and planetary rings
  for minerals.
- The core loop Luke cares about most: droids on a mining ship, with the
  ability to upgrade, mine, sell and fabricate. It should work as a sandbox.
- The player is never hurried.
- Danger is opt-in. Entering an "engagement area" locks the player in until
  they succeed or fail. On failure they return to a working droid in a safe
  place, keeping partial progress.
- It should be challenging in the sense of thinking problems through, and
  casual in other parts.
- No landing on planets. No space battles.
- Not Unreal. Something simple, with a good art style.

### Proposed, not yet decided

Luke said he is "seriously open to ideas" on these. They shape later slices
and must not be built into Slice 1 as facts.

- The ship itself acts as the tech tree: each sealed deck needs better parts
  to reopen, and each reclaimed deck unlocks a capability.
- The player is the mind, not the body. Failing an engagement loses that
  chassis and its tools where it fell; the player wakes in another body at
  home and can go back for it.
- Sealed decks of the home ship are the first engagement areas. Later, the
  player boards wrecks along a trail to find new technology.
- Whatever killed the crew came out of the rock they were mining. Whether
  that is alien, organism or contaminant is open.
- Selling is to automated depots and standing contracts with no deadlines.
- Droid behaviour can be scripted by the player.

### Slice order

**Decided** (Luke approved this order):

1. First playable: touch every part of the game once, thinly.
2. Mining and making, deeper: more ores, recipes, upgrades, selling.
3. Engagement areas: sealed decks, losing a body, loadouts, hazards.
4. Droid crew: more droids, roles, scripting.
5. Wrecks and the trail: travel between belts, boarding, new tech.
6. Mystery and ending.

Each slice gets its own design document and its own approval.

### Anti-goals for the whole game

These would make it a failure even if it technically works.

- Any clock, countdown or drain that pressures the player at home.
- Failure that costs the player their time rather than something they made.
- Combat as the answer to a problem.
- Menus or screens that break the sense of being a droid looking at a ship.

---

## Part 2 — Slice 1: first playable

### Intent

Answer one question as cheaply as possible: is there something here? The fun
is expected to come from how the parts connect (explore, restore, mine, make,
unlock), so the slice cuts thinly through all of them rather than finishing
any one.

### What the player does

**Decided** (Luke approved this sequence). About 20 to 30 minutes.

1. **Wake.** One droid, a dark corridor, emergency lighting.
2. **Power.** Find the breaker room. There is not enough power for
   everything, so choose what gets it.
3. **Bridge.** Plug into the bridge console: ship map, power, stores, camera
   feeds.
4. **Second droid.** Spot a broken droid on a feed, carry a part to it,
   repair it, jump into its eyes.
5. **Mine.** Scan one asteroid from the bridge, send a droid out, bring ore
   back.
6. **Make.** Ore becomes plate, plate becomes a door part.
7. **Door.** The part opens the first sealed door. The slice ends there.

### Goals

- Every step above is playable from start to finish in one sitting.
- A first-time player can finish without outside instructions.
- Management happens through in-world screens. The player never leaves first
  person.
- The game can be stopped at any moment and resumed later.
- The look is good enough for Luke to judge the art direction.

### Non-goals for this slice

Selling. Droid scripting. Wrecks. Travel between belts. Failure and lost
bodies. More than two droids. More than one deck. Generated layouts. Story
beyond a few crew logs. Controller, touch or mobile support. Multiplayer.
Steam packaging.

### Approaches considered

| | A. Browser 3D, TypeScript and Three.js | B. Godot 4 | C. Screens only |
| --- | --- | --- | --- |
| Player sees | First-person lo-fi 3D with live feeds on in-world monitors | Same | No 3D world: schematic, terminals, feeds |
| World building | Grid kit of pieces described in data | Hand-placed in a visual editor | Maps as data |
| Release later | Wrap as a desktop app | Simplest export to Steam | Wrap as a desktop app |
| Main cost | No editor; saves, audio and tooling are hand-built | Slow start; each round needs a person to open the editor and report back | Loses the droid's-eye view; lands close to existing games |

**Decided:** A. It is the fastest way to a playable test, it is in a language
Luke's machine is already set up for, and the builder can run the game in a
browser and check its own work, which matters because Luke is not building.

**Decided:** whether to stay on A or port to Godot is parked until after
Slice 1 has been played. Nothing in Slice 1 should be done for the sake of a
future port beyond the two rules under Constraints that keep one cheap.

### Constraints

- **No hurry.** Nothing in this slice drains, counts down or expires. The
  "low battery" at wake is flavour only. (Call.)
- **No dead ends.** There must be no reachable state from which the slice
  cannot be finished.
- **Rules apart from graphics.** Game rules (power, doors, inventory, droids,
  scanning, mining, recipes, objectives) live in plain TypeScript that
  imports nothing from the renderer or the browser page. Screens and the 3D
  view read state and send commands; they never change state directly.
- **Content as data.** Deck layout, power circuits, items, recipes and logs
  are data, not code. Identifiers are typed and defined once.
- **Client only.** A static site with no server, no accounts and no network
  calls at runtime. The only untrusted input is a saved game read back from
  browser storage, which is validated on load and discarded if invalid.
- **Desktop browser, keyboard and mouse.** Current Chrome or Edge on Windows.
- **Prototype workflow.** **Decided:** this is a prototype, and speed matters
  more than process. There is no pull request review and no hosted checks for
  now; Luke will revisit both once there is something to play. The builder
  runs lint, typecheck, format check and tests locally before calling
  anything done. Behaviour of libraries is checked against current
  documentation or by running it, not recalled from memory.
- **Public repository.** **Decided:** the repository is public. Nothing in it
  needs to be private.

### Design

All of this section is **Call** unless marked otherwise. Numbers are starting
points for the builder to tune.

**The deck.** One deck of the home ship, built from a small grid kit
(corridor, room, wall, door, junction and a few props). Rooms: droid bay
(start), breaker room, stores, bridge, launch bay with airlock, forge room,
and a sealed bulkhead leading off the deck. The same kit is intended to
build every later deck and wreck.

**The droid.** Walk, look, one interact key. Carries one item in hand. A thin
heads-up display styled as droid vision shows a reticle, an interact prompt,
the carried item, and one directive line saying what the droid is currently
trying to do (for example "Restore power to bridge"). The directive line is
the only guidance; there are no tutorial pop-ups.

**Power.** The reactor is in emergency mode and supplies 3 units. A second
coupling can be repaired with a fuse found in stores, raising supply to 5.

| Circuit | Cost |
| --- | --- |
| Deck lighting | 1 |
| Door servos | 1 |
| Camera and droid network | 1 |
| Bridge console | 2 |
| Launch bay and airlock | 2 |
| Smelter | 2 |
| Fabricator | 2 |

Breakers are toggled on a panel in the breaker room. Doors need the door
circuit to open, and once opened stay open for the rest of the slice, so
power can be moved elsewhere after a route is cleared. The route from the
droid bay to the breaker room needs no power. Without deck lighting the droid
has a headlamp. These three rules together are what guarantee no dead ends.

**Terminals.** Interacting with a terminal turns the view to its screen and
gives the player a cursor on it. It must read as looking at a screen in the
ship, not as a game menu. Terminals in this slice: breaker panel, bridge
console, smelter, fabricator, and two or three that hold crew logs.

**Bridge console.** Four screens: ship map (rooms, door state, powered
circuits, droid positions), stores (items in containers the droid has seen),
feeds (up to four live at once from fixed CCTV cameras and droid cameras),
and scan.

**Second droid.** The starting droid is a maintenance unit and cannot go
outside. The second is a mining unit, found broken in the launch bay and
visible on a camera feed. It needs a power cell from stores. Once repaired,
the player can transfer into either droid from any powered terminal while
the network circuit is on. The body left behind stands idle where it was.

**What each droid can do.** The two bodies are deliberately not
interchangeable, so that moving between them stays part of play after the
repair. Capabilities are data per droid type, so this is cheap to change
after Luke has played it.

| | Maintenance droid | Mining droid |
| --- | --- | --- |
| Use any terminal, including transfer | Yes | Yes |
| Carry an item by hand, fit parts, repair | Yes | No |
| Go outside | No | Yes |
| Cut deposits, carry ore in hopper | No | Yes |

The mining droid empties its hopper into an intake hatch on the smelter.
Plates and the servo are hand items, so the maintenance droid moves them.

**Scan.** The ship is holding station beside one small asteroid. The scan
screen shows five deposits, each with a simple spectral readout. Three are
iron-rich; two are worthless silicate. A reference card on the screen lets
the player tell them apart. Tagged deposits appear as markers in the mining
droid's view. Untagged deposits can still be cut; a silicate one yields slag.

**Mining.** The mining droid walks from the airlock across a gantry onto the
asteroid. Movement is the same as on the ship; no zero-gravity handling.
Holding the cutting tool on a deposit yields ore into the droid's hopper,
which holds three.

**Making.** The smelter turns ore into plate, one for one. The fabricator
turns three plates into a bulkhead servo. Each is worked from its own
terminal and takes a few seconds. Both need power, which sends the player
back to the breaker panel.

**Ending.** Fitting the servo opens the sealed bulkhead onto a dark space
beyond. The directive line reports the end of the slice. The player can keep
walking around afterwards.

**Crew logs.** Four short entries that set tone. They must not commit to any
cause of death.

**Saving.** One automatic save in browser storage, written whenever
something meaningful changes, loaded on start, with a way to start over.

**Camera feeds.** Each live feed is a second render of the scene. Feeds
render at low resolution and low frame rate, only while shown on a screen
the player can see, and never more than four at once.

**Look.** Provisional direction: lo-fi, low-poly, flat-shaded, a small
palette, low internal resolution scaled up sharply, screens styled as old
monitors. Kit pieces are built in code from simple shapes; no modelling tool
is needed. Sound is minimal and either generated or made for the project; no
third-party assets with unclear licences.

**Look test.** The first build milestone is one corridor with a terminal,
shown in two or three different looks as screenshots, for Luke to choose
from. Real renders are a better basis for that choice than mock-ups.
Nothing else in the slice depends on which look is chosen, so building
carries on while Luke decides. If he likes none of them, there is one more
round based on what he says. The build he plays wears the chosen look.

**Getting things to Luke.** Nothing is hosted. Screenshots are shown to him
directly in the working session. For the playtest, the builder starts the
game on Luke's own machine and gives him a local address to open in his
browser, with the controls listed. His feedback comes back in the same
session.

**Tooling.** TypeScript in strict mode, Three.js, Vite, Vitest, ESLint,
Prettier and Playwright, with npm. Latest stable versions at build time,
pinned by lockfile.

### How we know it works

- A test drives the rules, without graphics, from a fresh start to the
  opened bulkhead using only player commands.
- A test shows that every combination of breaker settings leaves the breaker
  room reachable and the slice finishable.
- A browser test loads the game, reaches the bridge console and reports no
  errors.
- A saved game survives a reload at each of the seven steps; a corrupted
  save is rejected cleanly and the game starts fresh.
- Lint, typecheck, format check and tests pass.
- The builder plays it through in a browser and reports frame rate with four
  feeds live.
- Luke plays it. His verdict on whether there is something there is the real
  result of the slice.

### Left to the builder

Exact deck layout and room sizes. Tuning of every number above. How terminal
screens are drawn. Collision approach. File and module layout within the
"rules apart from graphics" constraint. Save format. Wording of logs and
directives. Whether there is any sound at all in this slice.

### Open items outside this slice

- Hosted checks and pull request review: revisit once Slice 1 is playable.
- Stay on A or port to Godot: decide after Slice 1 is played.
- Everything under "Proposed, not yet decided" in Part 1.

---

## As built

Slice 1 was built on 2026-12-22. Where the build departs from the design above, or
settles something the design left open, it is recorded here for whoever designs the
next slice.

**Changes to what the player meets**

- Wall-mounted fittings (terminals, lockers, machines, the coupling) only ever sit on
  walls with no room behind them. Reach is plain distance, so a fitting on a shared wall
  could be used from the next room. A content test enforces this.
- The fabricator and its tray are on the forge's south wall beside the smelter; the
  coupling is beside the breaker panel; the stores log terminal is on the stores' south
  wall.
- The bridge's four feed monitors start on four cameras, the launch bay among them.
  Opening the feeds screen is what tells the droid about the fallen mining unit.
- Q puts down what the droid is holding. Without it, taking the fuse first blocked
  taking the power cell.
- Every doorway carries a sign naming what is through it.
- The directive follows what the player has done, not a fixed order. The bridge and the
  scan can be skipped, and the directive moves on rather than waiting for them.
- The game opens on the droid's own system menu, because a browser only hands over the
  mouse after a click.
- On the console, feeds are shown large on the screen itself as well as on the wall
  monitors.

**Changes under the surface**

- Saved games are refused unless they could have come from play: known ids only, droids
  with room to stand, power within supply, machines in a possible state, and iron, the
  fuse and the power cell all accounted for. A future rule that creates or destroys an
  item must update that last check.
- Saves are filed under a fingerprint of the content, so changing the deck starts a
  fresh game instead of loading an old save into a new layout.
- Library versions are one major release behind the newest, because the newest need a
  later Node than the 22.11 installed.

**Art direction**

Three looks were built (amber, blueprint, grit); stills are in `docs/looktest`. Amber
is the default pending Luke's choice.

**Not done**

- No sound.
- Frame rate is measured only on a dedicated graphics card (60 frames a second, the
  display's limit, with four feeds live).
- Nobody has yet walked the whole route by hand with keyboard and mouse. Interactions,
  held-key walking and mouse turning are each tested in a real browser, but the feel of
  the route is for Luke's playtest.
