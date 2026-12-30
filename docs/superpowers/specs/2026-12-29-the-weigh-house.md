# The weigh house, as it looks

Status: design of its looks, 29 December 2026. Its rules are in [the Gate](2026-12-29-the-gate.md) and in `mill_gate.gd`, and nothing here changes them. Run through the four lives before anything was modelled.

## What was wrong with it plain

| What | Verdict | Why |
|---|---|---|
| The two hoops | RETHINK | A flat washer. Nothing says what it is made of, where hands go, what holds it to steel, or that the two belong together |
| The plates under them | RETHINK | The one thing the house is for, and it is a square of another grey |
| The stones | REDRESS | Right size, right numbers. But they are cartons: no cut, no wear, no proof that anybody ever trusted the number |
| The pen and its gate | REDRESS | What it is for is good. All of the gate is red, and no hand has ever moved it: the bolt has |
| The rod from the bolt | REDRESS | It stops at the bars, and nothing shows what it holds |
| The walls, the roof | REDRESS | Bare concrete in a place that held air |
| The slate | REDRESS | Its strokes run off its edge into the air |
| The gallery with no stair | KEEP | They went up by hoop. It has to show that they did |
| Chair, window, door that stands open | REDRESS | Right things in the right places, and all of them boxes |

## The house: the card

```
NAME          The weigh house.
WHAT IT DOES  Say what a thing weighs, so that as much can be put on the other side.
REAL TRADE    A public weigh house: a great balance, stones of known weight, a pen for what has not been paid for yet, and one person whose word is believed.
HOW           Two pans let into the floor, one each side of the bars, on the two ends of one beam that lies under the plates. What came stands on one. Stones go
              on the other until the reed stands on its mark. Nothing is read off: it is level or it is not.
WHY SO        A floor that pulls never pulls quite the same two days running. A spring would say another number each morning. Two things on one floor are pulled
              alike, so a stone is as good as its number for ever.
WHO MINDED IT Two, turn about, a year at a time by the end. One hand on the bolt, one on the chalk.
A HUNDRED YEARS LATER   The air went out by the door. Nothing has moved since but the droid. Two lamps of the seven are out.
THE PLAYER    Is weighed without being asked: the reed leans when one steps on a pan.
SEEN FROM 20 M   A tall pale hall with a dark gallery across it, and one thin upright line before that, on a white mark.
SEEN FROM 1 M    Floor worn grey between the rack and the pan. Numbers cut in stone. A lead plug with four stamps in it.
SOUND         None in the room; the bolt and the gate are felt in the feet.
LEAVES OUT    Any dial, any screen, any figure lit up. Balances with chains. A ladder.
```

**What holds it up.** A box of frames a stride apart with thin plate behind them, because it held air. As high as a shoulder it is lined, since things were dragged in here; above that the frames are bare. The great roof slopes because it faces the sun, and it is paved outside with cells: 166 square metres of them, 14 kW falling on that at 3.5 times the Earth's distance, some 4 kW when they were new, a few hundred watts now. That is the lamps.

**Where the weight comes from.** *Invented, as aboard the Harrow:* the bed under the floor pulls. It is as thick as a forearm is long: dark blocks set edge to edge between two plates, and it can be seen in section all along the sill, where the house stops. So does the pull.

**The gallery.** Two metres deep, for it is the girder the window wall hangs from. Nobody ever put a stair to it: a hoop lay on its floor and the other by the door, and they went up by that. Two rings are worn in the steel, one up, one down, each with the two short scars of its feet.

**The pen.** What had come through stood in here until it was paid for. Bars, since it has to be seen, and counted, and not touched.

**From outside** the house, its porch, its door and the stones on the hook are the ring's (`tools/blender/ring.py`, `mill_ring_look.gd`), for they are seen from the ring and from the ship. Between that and the room stands a shut box, `HouseShade`, that nobody sees: it lets the sun in at the door and the window and by no crack.

**The door** slid along the outside. It stands open: whoever was last did not mean to come back, and did not want anybody shut out.

> The walker stood on the plate because it was there. Something moved. It was a long way up, against the front of the gallery: a pale reed as tall as two droids that had stood upright, and now leaned. It stepped off. The reed came back past the mark, thought about it, and stopped. The walker fetched a stone. The number on it was 60, and its two short ends had gone smooth as soap from being carried. It put it on the other plate, beyond the bars, by way of the hoop. Then a second one. Then it stood on the first plate again. So this was how much it weighed. Somebody had sat up there year after year and looked at that reed, and beside the chair there was a slate.

## The hoops: the card

```
NAME          A sleeve. Two of them make a pair.
WHAT IT DOES  What goes in at one comes out at the other, three seconds late.
REAL TRADE    A coil: a hundred kilometres of tape wound on a former, set hard, and cased so that nobody can touch it. Invented: what it holds open.
HOW           The current in the tape goes round for ever. The tape is wound in a shallow bowl, turn on turn, and the way stands in the mouth of that. When the
              balance is out the way draws in and the bare turns are seen round it.
WHY SO        A bowl and not a tube, so that it can be laid flat, stood up, or hung on a wall, and nothing can be reached from behind.
WHO MINDED IT Everybody. It was the stair, the lift, the crane and the post.
A HUNDRED YEARS LATER   Both hold. The enamel has gone at the rim where things were pushed in crooked, and where hands take it.
THE PLAYER    Carries it by two red grips let into the rim. Its feet turn out to stand it up, and lie under the rim when it is flat.
SEEN FROM 20 M   A pale ring with another place in it. One has one dark band on it, the other two.
SEEN FROM 1 M    Twelve cast segments with a bright lip inside them; one of the second hoop's is newer than the rest. On the back four shoes, and a plate.
SOUND         As it is.
LEAVES OUT    Any light of its own. Blue. A swirl. Buttons. A screen.
```

Its rim, its mouth and its thickness are as they were. The bright lip is steel because it is the only part that is meant to be struck.

> It was lighter than it looked and it wanted to go on lying where it was. When the walker let the feet touch, the shoes took hold with a knock and that was that. There was a floor in it, and a pair of feet on the floor. They were the walker's own. It put a finger to the rim. The enamel had gone there, all along the lower edge, down through grey and then a warm red to the steel, in thousands of small nicks, each the length of something that had not quite been pushed in straight.

## The stones: the card

```
NAME          Stones.
WHAT IT DOES  Weigh what is cut in them.
REAL TRADE    Weigh-house stones: cut a little light, then made true with lead run into a hole, and the lead struck with a stamp each time they were proved.
HOW           Sawn from slag that the Harrow threw away. Two faces carry the number, as deep as a fingernail and rubbed with chalk. The short ends are hollowed for hands.
A HUNDRED YEARS LATER   Corners gone, ends polished. On the 60s, on the back, names: people who were leaving for good asked to be part of what stayed.
LEAVES OUT    Iron weights with a ring. Any sticker.
```

## Budget

150,000 triangles as placed for the house and 12,000 for a hoop; four pages of 2048 (walls, floor, gear, and the hoops with the stones) and one sheet of marks. The light is in the air of the place (`tools/blender/air.py`), worked out for its lamps and for the sun through the door.
