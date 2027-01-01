# Asteroids and Droids

You are a small repair droid on a dead mining ship nine hundred metres long, built mostly
for machines. Bring it back a section at a time: lay power by hand, light one hall after
another, cut up or grind down whatever is in the way, print the parts that are missing, and
wake other droids to do what yours cannot.

She was a mining ship and she still can be. She drifts among asteroids. Her lance cuts
one from a hundred metres off, she draws the ore home along the beam, a throat of magnets parts it
from the waste, and what is left feeds the mill. Then she moves on to the next.

The current build opens in Mill Hall 4, a hundred metres of ore works with one lamp left
burning, and goes on behind its far door: the crew's garden, three great wheels under it, and the
fire that moves the ship. Light that and she can leave.

There is one star system and no way out of it, or so everybody thought. Each great place in it holds
something that the way to the next one needs. First come the Yards, where the refinery that used to buy
her metal still turns, end over end, on four ropes. Then a ship full of ice, in the cold, and somebody
frozen into it. Then a hospital behind a sunshade, close to the star, where one has to carry light by
hand. The last is a ring that was never finished. Forty people are asleep behind a door that they welded
shut themselves, and they would like to go home.

Nothing hurries you, and nothing you do wrong costs more than the walk back.

## Play the demo

Download the zip from [Releases](https://github.com/Luke-Bradford/asteroids-and-droids/releases),
unzip it, and run `AsteroidsAndDroids.exe`. It needs 64-bit Windows 10 or 11 and a graphics
card that supports Vulkan. Controls are in the menu.

Two can play one ship. In the menu, "Two droids" opens yours and shows a word and an address: whoever comes aboard needs both.
Within one house that is all. From another house your router has to let them in, and "Ask the router" does that for as long
as the ship is open. Some routers refuse, and the menu then says which port to open by hand.

## Work on it

The game is a [Godot 4.8](https://godotengine.org) project in `game/`.

```
python game/tools/fetch_assets.py       # models and textures (not stored here)
bash game/tools/build_models.sh         # halls and droids, needs Blender 5.3 (not stored here)
bash game/tools/build_skins.sh          # rooms with a skin of their own, and their light; wants a good graphics card
bash game/tools/build_dressed.sh        # the same for the pieces of the older halls, and the light in their air; import once more after it
godot --headless --path game --import   # first time only
godot --path game -s dev/bake_light.gd  # bounce light: again after any change to the halls
godot --path game                       # run it
```

- `game/mill` is the mill hall: `mill_sim.gd` is every rule with no graphics, `mill_map.gd`
  the place as data, `mill_rope.gd` the cables, and the rest draws and plays it. `game/halls`
  dresses the rooms; their models are Python scripts in `game/tools/blender`, with the
  ship's shared details in `parts.py`.
- `game/sim/field.gd` is a field of drifting asteroids with no graphics, and `game/space` draws it;
  the mill hall does not use them. `voxel_rock.gd` is one rock that can be cut, `game/mill/mill_ground.gd`
  what each asteroid is made of, and `mill_belt.gd` where they lie. `game/play` is the menu, settings and keys.
- `godot --headless --path game -s tests/space.gd` tests the field and the cutting (`PART=1` to `3`, side by side).
- `godot --headless --path game -s tests/mill.gd` tests the rules of the mill hall, and
  `tests/rope.gd` the cables and `tests/steel.gd` what holds what. `AAD_SANDBOX=1 PART=climb godot --path game -s
  tests/rescue_play.gd` plays freeing H-4, each way (`climb`, `cut`, `hoist`, `cold`, `fix`, `dread`, `shape`, `haul`). `AAD_SANDBOX=1 PART=1 godot --path game -s tests/mill_play.gd` plays the rest of the hall with real
  keys and clicks, in five parts that can run side by side.
- `godot --headless --path game -s tests/rock.gd` tests the asteroids and how the ship moves among them, and
  `AAD_SANDBOX=1 PART=port godot --path game -s tests/rock_play.gd` plays the ways out of the ship (`port`, `over`),
  the ship feeding itself (`eat`, `jam`), going to another asteroid (`away`), what slides into the grinder (`lean`), and `feed` and `lost`. `tests/intake.gd` tests the rules of the feeding.
- `godot --headless --path game -s tests/lock.gd` tests the crew's lock, and `AAD_SANDBOX=1 PART=out godot --path game -s
  tests/porch_play.gd` plays the way round to it (`out`, `lock`, `leave`, `crawl`, `great`, `shut`). `dev/porch_stills.gd` takes its pictures.
- `godot --headless --path game -s tests/tender.gd` tests the rules of the tender on her line, and `AAD_SANDBOX=1 PART=over godot --path
  game -s tests/dray_play.gd` plays going aboard her (`over`, `load`, `home`, `six`, `switch`, `lost`). `dev/dray_stills.gd` takes her pictures.
- `godot --headless --path game -s tests/reel.gd` tests the rules of the line that is carried, and `AAD_SANDBOX=1 PART=across godot --path
  game -s tests/reel_play.gd` plays going to an asteroid on it (`across`, `miss`, `small`). `dev/reel_stills.gd` takes its pictures.
- `godot --headless --path game -s tests/jets.gd` tests getting about outside, where nothing falls, and `AAD_SANDBOX=1 PART=deck godot
  --path game -s tests/out_play.gd` plays it (`deck`, `gas`, `line`, `beam`, `six`). `dev/ground_stills.gd` takes pictures of the
  asteroids close to, and `dev/wind_stills.gd` of hands on a wheel.
- `godot --headless --path game -s tests/pick.gd` tests the small boats left on the asteroids, and `AAD_SANDBOX=1 AAD_DEALS=3 PART=visit godot
  --path game -s tests/pick_play.gd` plays going to one (`visit`, `loose`, `bore`, `stay`). `AAD_DEALS` says which boats a sandbox game has.
  `dev/pick_stills.gd` takes their pictures.
- `godot --headless --path game -s tests/sleep.gd` tests days going by, and `AAD_SANDBOX=1 PART=lit godot --path game -s tests/sleep_play.gd`
  plays lying down (`lit`, `dark`, `woken`). Two droids do it in part 9 of `tests/net_play.gd`.
- `godot --headless --path game -s tests/wheels.gd` tests the three great wheels under the garden, and `AAD_SANDBOX=1 PART=down godot --path
  game -s tests/deep_play.gd` plays going down to them and filling them (`down`, `fill`). Two droids do it in part 10 of
  `tests/net_play.gd`. `dev/deep_stills.gd` takes their pictures.
- `godot --headless --path game -s tests/fire.gd` tests the ship's great plant beyond them, and `AAD_SANDBOX=1 PART=mend godot --path game
  -s tests/fire_play.gd` plays lighting it (`mend`, or `round` with no parts at all). Two droids do it in part 11 of `tests/net_play.gd`.
  `dev/fire_stills.gd` takes its pictures.
- `godot --headless --path game -s tests/ice.gd` tests how ice walks from warm to cold, and `tests/kettle.gd` the first passage of the place it is
  for. `AAD_SANDBOX=1 PART=door godot --path game -s tests/kettle_play.gd` plays that by hand (`look`, `door`, `chip`, `cold`,
  `coat`), and part 15 of `tests/net_play.gd` with two droids. `tests/chill.gd` tests how a droid cools, and `tests/floe.gd` the ice in the long way (play it with `long` or `hew`).
  `tests/aft.gd` tests her after half: the plant, the leaves, the sleep that clears her, and the droid in the ice (play them with `aft`, `leaves`, `night` or `mate`, and by two in part 16).
  `tests/far.gd` tests the year's journey there and `tests/side.gd` her outside and the way across (play them with `side` or `round`).
  `tests/garden.gd` tests what is won there: the seed, the water, and the bed they are for. `AAD_SANDBOX=1 PART=bed godot --path game
  -s tests/garden_play.gd` plays it (`found`, `bed`, `green` or `haul`), and part 17 of `tests/net_play.gd` does so with two droids.
- `godot --headless --path game -s tests/glare.gd` tests the light at the Bright: the shaft, mirrors, and what heat does to a droid.
  `AAD_SANDBOX=1 PART=door godot --path game -s tests/parasol_play.gd` plays carrying it (`look`, `door`, `shade`). `tests/sitter.gd`
  tests waking the droid at the last bed.
- `godot --headless --path game -s tests/gate.gd` tests the weigh house at the Gate, `tests/ring.gd` the ring outside it, `tests/sleeve.gd` the
  hoops that carry power through a wall, `tests/forty.gd` the people behind the welded door and how they go, and `tests/story.gd` that every
  step of the story leads to the next. `AAD_SANDBOX=1 PART=stone godot --path game -s tests/sleeve_play.gd` plays the Gate (`stone`, `walk`,
  `lift`, `fall`, `house`, `ring`), and `tests/forty_play.gd` the ending (`door`, `sits`, `table`, `feeds`, `boards`, `goes`). Two droids do
  it in parts 21 and 22 of `tests/net_play.gd`.
- `godot --headless --path game -s tests/whole.gd` takes one game from the first waking to the last goodbye by nothing but what the ship asks for,
  and saves and loads it between each; `SAY=1` prints what it asks for (about two minutes), and `WANDER=1` (or any number) goes astray in between.
  `tests/restless.gd` is somebody who tries everything on everything at random, a dozen games of it (`SEED=3` plays one). `tests/restless_play.gd` does the same with the keys in the
  real game, from any point of the story, and `tests/restless_pair.gd` does it by two: how to start them is at the top of each.
- None of the plays needs a window: with `--headless` they run a dozen side by side and leave the graphics card alone. Leave out `SHOTS`, for there is
  nothing to take a picture of. `dev/step_cost.gd` measures one stride of the rules.
- The great places are built while the ship is on her way to them, a little in each picture (`game/mill/mill_ahead.gd`), so that nobody stands still on
  arriving. `AAD_SANDBOX=1 godot --headless --path game -s dev/first_sight.gd` measures the longest picture on the way and on arriving, and `SOON=1` with
  no time given to build. `dev/memory.gd` says what the game holds in memory.
  What is climbed is made solid on another thread from when the hall stands (`game/mill/mill_footing.gd`). `AAD_SANDBOX=1 godot --path game -s
  dev/hitches.gd` goes through the first hours and tells the longest picture of each thing done for the first time: it needs a window.
  `dev/unseen_walls.gd` walks through each room and tells where one is stopped by nothing that is drawn (`PLACE=hall|landing|lock|commons|wheel|plant`).
- `godot --headless --path game -s tests/voyage.gd` tests the journey, `tests/turn.gd` the refinery that turns, `tests/pot.gd` its furnace,
  `tests/over.gd` flying across, `tests/home.gd` the homes at its other end, and `tests/heart.gd` the furnace at work aboard. `AAD_SANDBOX=1
  PART=sail godot --path game -s tests/voyage_play.gd` plays going there (`sail`, `cross`, `fall`), and `tests/yards_play.gd` the place
  itself (`look`, `down`, `hall`, `heart`, `up`, `homes`, `over`, `tuck`, `given`, `board`, `cast`). Two droids do it in parts 12 to 14.
- `AAD_SANDBOX=1 PART=lens godot --path game -s tests/eye_play.gd` tests the camera a droid sees through: that it touches no word on the screen
  and is gone at nothing (`lens`), how far its iris closes (`iris`), and another droid's eye on the watch's glass (`pane`). The dust on its front
  glass is drawn by `game/tools/eye_glass.py`.
- `tests/net_play.gd` plays two droids in one ship: start it twice, `ROLE=host` and `ROLE=guest`, with the same `PART` (`1` to `24`) and the
  same empty folder in `NET`.
- Nothing that changes how the game looks goes in before three checks. `AAD_SANDBOX=1 OUT=<folder> godot --disable-vsync --path game
  -s dev/flicker.gd`, then `python game/tools/flicker.py <folder>`, finds surfaces that share a place and fails above a set number
  (`ONLY=tank AAD_DEALS=3` looks round a boat instead, `ONLY=deep` round the wheel room, `ONLY=fire` round the great plant,
  `ONLY=kettle` round the ship at the Cold, and `ONLY=garden` round the bed). `AAD_SANDBOX=1 AAD_QUALITY=2 godot --disable-vsync --path game
  -s dev/speed.gd` says how long a picture takes in each place.
  `AAD_SANDBOX=1 SHOTS=<folder> godot --path game -s dev/motion_stills.gd` takes sparks and cables six frames in a row, `dev/motion_places.gd` does so for whole rooms walked through and turned in, and
  `dev/mill_stills.gd` every part of the hall. Then somebody who did not make it looks at the pictures and lists what is wrong.
- `godot --headless --path game -s dev/check.gd` compiles every script, and refuses a one-line `if` that would
  steal the `else` below it.
- `godot --headless --path game --export-release Windows` builds the program: an `.exe` and a `.pck` that belong side by side, for a Windows
  program may not be larger than 4 GB. Run `python tools/pack_list.py` from `game/` first: it keeps raw scans the game never uses out of the build.
- `godot --headless --path game --export-pack Proof <file.pck>` packs the same with the tests in it, and
  `godot --headless --main-pack <file.pck> -s res://tests/sleeve_play.gd`, from an empty folder, plays a scene out of the pack itself. That finds
  what is missing from a build and there on the machine it was built on.

Models and textures are CC0 from [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com); the worn paint of the ship's own
outside is mixed from three of the latter's scans (PaintedMetal002, PaintedMetal012, Paint004). The font is B612 Mono (SIL Open Font License).
What is painted and stuck on the ship is drawn by `game/tools/marks.py` with Saira Stencil One, Barlow Condensed and Reenie Beanie (SIL Open
Font License) and Permanent Marker (Apache License 2.0); `game/tools/age.py` packs its scratches and stains. How it is all meant to look, and
how pictures are judged, is in [docs/art/the-look.md](docs/art/the-look.md). Sounds are generated by `game/tools/make_sounds.py`.
