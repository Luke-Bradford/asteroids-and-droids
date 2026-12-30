# The last door, forty people, and a boat

Status: design, 29 December 2026. Steps 4, 5 and 6 of [the Gate](2026-12-29-the-gate.md), which has the story. This says how it is built and played. It makes one thing simpler than was first written, and the reason is given.

## One line for each

1. **The door** opens from the other side when whoever is behind it has seen enough.
2. **The waking:** you sit with the first. After that they do it themselves.
3. **The going:** the *Harrow* holds the ring open, and you are her hands. Then it is quiet, and then somebody knocks.

## The door

The Sitter stands at it and knocks: three times, then waits. It does so every few minutes, and again whenever you have slept. After each knock, whoever has the day looks out through the little hole and judges by what they can see and hear. They go one step at a time and never back.

| Step | What they must find | What comes back |
|---|---|---|
| 0 | Somebody knocks | One knock. This is where the Bright ended |
| 1 | The lamp over the door burns, and it is the ship that feeds it | Three knocks, as one ought to |
| 2 | The works are silent while they listen | A knock lower down, and something dragged away from the door |
| 3 | Whoever knocks has stood there a day and a night | A slip of paper through the hole: **IS IT GREEN** |
| 4 | Somebody picks a handful from the garden and holds it to the hole | A point of white light in the weld. It goes all the way round. The leaves open |

- The slip is the only word they ever send, and it asks for the one thing they cannot see from there. It is the hint for whoever has not planted the bed; and by the time it comes the bed is mostly green, so it has to be **answered**: a green bed they cannot see proves nothing to them.
- **Cut at the weld** and there is one hard knock. Nothing else happens, nothing is lost, and no message says so.
- Nothing here needs the ring. A player who did the garden first may have people aboard before ever sailing to the Gate. That is allowed: it is a sandbox.

### The room behind it

```
NAME          The Forty. They called it "the ward" at first and then stopped calling it anything.
WHAT IT DOES  Keeps forty people alive on what one eats.
REAL TRADE    Deep cold sleep, as at the Parasol; and a watch, as on any ship. Invented: the first.
HOW           Beds along both walls in two tiers. Nineteen degrees in the room, far less under the covers. One is up; thirty-nine are not.
WHY SO        The ship had taken its hands into every other room. This one has no arms, no rails and no eye.
WHO MINDED IT Everybody, a day each, in turn. It is written on the wall in forty hands.
A HUNDRED YEARS LATER   The writing goes round the room once and has started on a second line.
THE PLAYER    Comes in and is looked at. Sits on a stool.
SEEN FROM 20 M   One lamp with a shade made of a sleeve. One stool. A long row of covers, every one pulled straight.
SEEN FROM 1 M    A cup with a name on it. A thumb worn into the edge of a stool. A line of strokes that is not in the same hand twice.
SOUND         Breathing, very slow, and not all together. A kettle. When the works run, it can be felt in here, and nobody likes it.
LEAVES OUT    Glass pods. Blue light. Machines that go beep. Any face.
```

### The same room, as it is made (30 December)

What it was before: the **storm room**. When the sun throws a storm, everybody aboard goes to one place in the middle of the ship with water all round it, and stays there for a day or two with the plant shut down. So it has a berth for each, water in its walls, air and current of its own, and nothing of the ship's in it: her systems are off in a storm. That is why forty people had somewhere to go where she could not reach.

```
NAME          Storm room, on the drawings. The ward, for the first year. Then nothing.
WHAT IT DOES  Keeps thirty-nine people cold and one warm.
REAL TRADE    A ship's storm shelter; a ward at night; a watch-keeper's table. Invented: that a person can lie at a few degrees for forty days and get up.
HOW           Under each mattress is a thin mat with brine at two degrees in it. The cold set on the end wall pumps it round two pipes, one along
              each side, with a cock for every berth. What it takes out of thirty-nine people comes out of its back as warmth, and that heats
              the washing water and dries the socks. The pot beside it grows a yellow meal out of current, water and the breath of forty; the
              wall gives the water, and takes back what drips off the cold pipes.
SUMS          39 asleep give off some 100 W, what leaks in round the covers 600 W, and it takes 150 W to lift that out. Half a kilo of meal a day costs
              300 W. Lamps 60 W, the kettle a little. Under a kilowatt, day and night, from a cell of its own.
WHY SO        Nobody knew how long. So nothing was used that could run out, and nothing was thrown away.
WHO MINDED IT Whoever had the day: look at all forty, feel their feet, water, cold, air, the pot twice, turn one row, then your stroke, wake the next.
THE WRITING   A stroke for a day, seven to a week, a week to a centimetre. A year is half a metre. Round the four walls it is 51 metres: so it goes
              round once in a hundred years, and at the right of the door, where it began, it has started on a second line. Every fortieth stroke
              leans the same way. Over each year is its number, and a word if there was one to say.
A HUNDRED YEARS LATER   Clean. The paint is through to the metal at the edge of every upper berth, where a hand took hold to look in. The floor is
              worn in one line, down and back. One pump of the two is a box of parts for the other. All the stools were made here.
THE PLAYER    Walks down it and back. Reads as much of the wall as they like. Sits.
SEEN FROM 20 M   A low lamp with a sleeve on it, and a second at the far end over the water. Between them two long rows of covers pulled straight.
SEEN FROM 1 M    A name inked on tape on every rail. A hollow in a stool's edge, where one thumb after another lay. A jar under a cock that drips.
SOUND         Breath. One small pump. A kettle.
LEAVES OUT    Glass over anybody. Screens. Blue light. Candles, a shrine, anything that asks for a lowered head. New things.
```

> Nothing in there was spare. The jug had a wire handle. Beside the jug lay a needle, stuck in a cork, with wool in it. The walker turned its lamp to the wall and there were scratches on it, and then it saw how far the scratches went. They went down one side to the end, and along the end, and came back up the other side to the door. There was a number over them every half metre. It found the last one. The pencil hung there on a string. Under the pencil was one stroke that was darker than the rest, and somebody's hand had rubbed the wall smooth beside it, leaning there, thinking.

150,000 triangles as placed, four pages of 2048 (floor, shell, berths, things) and one sheet of marks. It is drawn by `game/tools/blender/forty_room.py`; what can be bumped into stays in `mill/mill_forty_room.gd`. A cover goes over the rail of a berth at the height of the mattress and 0.895 m out from the wall, so the rail stands neither higher nor further out than that.

**Faces.** Nobody's is ever shown. People here go hooded in their blankets, for it is cold, and they turn away from a droid's lamp. It is a matter of respect, and also of what can be made well. A hand is shown, once, held out to the Sitter.

> The leaves went back a hand's width and stuck, and somebody on the other side put a shoulder to them. The walker had its lamp on. It put it out. There was one light in there, low down, with a sleeve pulled over it. There were beds, and beds above them, and all of them were full and none of them moved. The one who had opened the door stood in the way with a blanket round them and the torch still hot in one hand. They were not looking at the walker. They were looking at the thing beside it with the warm palms. After a time they held out a wrist.

## The waking

There are two stools by the second bed. **Sit**, and time goes by as it does in a stall. It takes eighteen hours, as at the *Parasol*, and somebody has to be there for all of it: get up, and it waits for you. At the end there is a hand on the edge of the bed.

From then on they do it. Each who is up sits with one who is not, so the number up doubles with each day: 2, 4, 8, 16, 32, 40. You need not be there. **The commons fills:** cups come off their hooks, coats off their pegs, people sit at the tables with their backs to you, and there are voices in the next room.

What was left out: warming each bed by hand at the right rate, as you did for the Sitter. It was a good puzzle once. Here it would be work, and the scene is about sitting still.

## The going

The boat has stood at the crew's lock since the first day: *there was air in her for forty-one, and nobody cast off.*

What has to be so: the ring is whole, she lies at the Gate, all forty are up, the great plant burns, and **the boat has its own plant back in its seat**. That was the first thing the player ever took from it. Nobody gets into a cold boat. (What it held up, the bearings of the great wheels, the isotope cell can hold up as well. So giving it back never strands anybody.)

Then one of them hangs up their cup, and the rest follow.

- **The boat hauls herself in.** The line from the post by the lock has always run to a ring under her hatch. Now it comes in through that ring, and she comes down it. She does not stir with a droid in her, on her line, or where she will lie.
- **Her cloth.** With her hatch to the lock she runs out nine metres of pleated cloth on hoops, over the lock's outer door. They wind the lock to themselves from inside. With air on both sides of it both doors can stand open. Strips of the same cloth hang over the way out, and no droid goes past them.
- **They go two by two**, through the garden and the lock, and past the strips. Then she lies off a little way and waits.
- If the ring is let go warm, the plant dies or the ship sails, they turn round and come back the same way, and sit down again.

### What it is all made of

Sums first. The passage is 2.3 by 2.7 m inside and near enough square, 5.7 m². The ship's air is thin, a third of what there is at sea on Earth: 35 kPa. So with air in it the passage pushes boat and ship apart with 200 kN, twenty tonnes, and it tries to go round. Cloth carries neither. Eight straps carry the length (25 kN each: a lorry's lashing strap breaks at 50). Hoops as deep as a wrist, one every half metre, keep it square. The cloth only has to hold air over half a metre at a time, which it does by standing out between them like a sail. There is no air in it until its far end is shut to the ship, so air cannot be what drives it out. Real: *Voskhod 2* had a cloth lock blown up in orbit in 1965; hoops and straps are what every blown-up tunnel has had since. The lattice that drives it is a lift gate's.

```
NAME          The sock
WHAT IT DOES  A corridor that a boat carries folded, for doors that do not fit each other.
REAL TRADE    Boarding bridge, cloth airlock. Invented: that anything sewn holds air after a century folded. They have mended it to be sure.
HOW           Eighteen bays between nineteen hoops. Down each side a lattice of crossed links, as on a folding gate: draw its first pair together and the whole length goes out at once, every bay alike. Its front frame has six claws that take hold of the lock's coaming. Then air is let in, and the cloth stands out with a clap.
WHY SO        A stiff corridor cannot give. Boat and ship both move, and he who built the boat did not know what she would have to be made fast to.
WHO MINDED IT Whoever had the boat. Two hands to a claw. A lamp hung in every sixth bay, and a rope to go along, for there is no weight in there.
A HUNDRED YEARS LATER   It was folded at every half bay, and there it has cracked pale and will never lie flat. The corners are crushed into diamonds. One bay was sewn anew this week, in blanket stitch, by somebody whose hands had not done it for a while.
THE PLAYER    Cannot go in. Can stand on the walk and see it lit from within, and the shadows of forty people go by on the cloth.
SEEN FROM 20 M   A paper lantern nine metres long, laid across the walk. The shadows move.
SEEN FROM 1 M    The crease in each bay. The lacing round each hoop. A square of another cloth, with the stitches too long.
SOUND         The lattice, all its pins. Then the clap. Feet cannot be heard: they are not touching anything.
LEAVES OUT    A hard gangway. Ribbed plastic hose. Windows. Lights along the floor.

NAME          The strips
WHAT IT DOES  They hang in the way out, so that nobody has to look at how far it is.
REAL TRADE    A cold store's strip door. It is the same cloth: what was cut off when the sock was mended.
HOW           Six strips on a rail, each a third over the next, a rod sewn in the hem. Whoever goes through pushes two aside. They swing back, and the one behind goes through before they hang still.
WHY SO        Both doors stand open while they cross. Loose things drift out of a lock with no weight on one side.
A HUNDRED YEARS LATER   New. They are the only new thing here, and made of the oldest cloth.
THE PLAYER    No droid goes past them.
SEEN FROM 1 M    A cut edge that frays, and a crease across each where it was folded with the rest.
LEAVES OUT    Clear plastic. A gate. A sign that says no.

NAME          The line
WHAT IT DOES  Holds the boat to the ship, and pulls her in.
REAL TRADE    Warping a ship alongside by her own rope: make fast ashore, haul aboard.
HOW           It always went through the ring under her hatch, was turned back on itself and bound. Cut the binding and it can run. Two rubber rollers behind the ring pinch it and walk her along it. She keeps none of it: it goes out behind her, and with no weight and no air it stays more or less as it was let go of.
WHY SO        Engines so near the ship would burn the walk. A rope does not.
A HUNDRED YEARS LATER   Bare where it worked the most. One can count the torn lengths of its skin going in at the ring.
THE PLAYER    Climbed it for days. Now sees it go taut for the first time.
SEEN FROM 20 M   A straight line where there was always a slack one. Behind her a long loose curve that never quite comes to rest.
LEAVES OUT    A winch drum. Five cubic metres of rope will not go into her, and nobody would look for them.

NAME          The seat (the ship's end)
WHAT IT DOES  Where what the great plant gives goes into a hoop.
REAL TRADE    A magnet's pole piece with a feeder's two leads: the sister of the one at the ring's foot, and out of the same works.
HOW           A disc of iron as wide as the hoop. Two flat arms to the wall, a strut under it. Two leads come down to it from the last coil. What goes in at one hoop comes out at the other.
WHO MINDED IT Nobody. It was fitted for the first ring, and used eleven times.
A HUNDRED YEARS LATER   A clean round track on the iron where hoops sat, and grease outside it. FEED, OUT, wiped by a sleeve.
SEEN FROM 1 M    Three red pieces to set a hoop down by. The two leads, and which way up they go.
LEAVES OUT    A socket. A screen. Anything that lights up.
```

> The walker had come out to see her in. She came along her own line with nothing burning, and the line had never been straight before. She stopped a boat's width off the walk. Something unfolded from her side with a sound like a hundred gates and took hold of the ship, and then it filled, all at once, and stood across the walk so that there was no way on. The walker put its lamp out, because there was light in the cloth. It was old light, the colour of tea. A shadow came into it from the ship's end, very large, and grew small, and had a hood. There was another beside it. They were holding on to something at the height of a hand. The walker stood and counted them, and lost count, and did not mind.

**The *Harrow* leans on the ring.** Her plant must reach the ring's switch, half a kilometre off across the dark. There is no cable that long. There is a pair of hoops.

- One seat for a hoop is on the wall by the great plant's last coil, where its lead comes to. The words there are FEED, OUT. The other is on the post where the strap was, and is of no use while the strap is on.
- With a hoop on each, what she gives comes out over there. Every lamp aboard goes down. The hum climbs. The star opens: a head, a door, a house.
- The boat goes by the weigh house, up over the ring, and in. **Three seconds later, small, on the far side, it comes out.** Then the way draws in to the size of a fist, because she cannot hold it any longer, and the lamps come up again on an empty table.

A real sum: forty people, their beds and the boat are some sixteen tonnes. By the rule of the hoops this end is that much too heavy for ever after, until as much comes back.

**What the ship says**, once the ring is whole: *Standing order 1: keep the works going. I have struck it out. I am writing another.* And when it is over, nothing at all for a day.

**Then.** Days later, three knocks, felt all through the ship. On the walk at the ring's foot lies a stone that was not there: a weight cut in one face, and names in the other. After it another, every few days, for as long as anybody plays. Forty names, five to a stone, and then they start on what they have been doing.

The game goes on. The hoops are yours. The garden wants water.

## If they are never sent

They stay. The table is full every evening. Nobody asks. It is no worse an ending.

## Rules in figures

| What | Figure |
|---|---|
| A day and a night, for step 3 | 1 day since the Sitter came to the door |
| The weld | 40 s all the way round, then 6 s for the leaves |
| The first waking | 18 hours with somebody on a stool |
| The rest | the number up doubles in every 24 hours |
| The way opens | 50 s, from a fist to 56 m across; held for 60 s; 40 s to draw in |
| The boat comes in | 45 s down her line, 6 s for her cloth, 72 s for all of them to cross |
| The boat goes | 45 s from the lock to the ring |
| The stones | the first after 3 days, then one every 4 |

## To build

1. `MillForty`, rules: the steps of trust, the weld, the first, the doubling, the boat, the stones. With tests.
2. The room, plain, and the door that opens. The stools.
3. The commons with people in it.
4. The two seats, the leaning, the way opening, the boat.
5. The stones. Two-player parts for all of it.
