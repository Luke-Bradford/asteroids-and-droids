# The Forty: who they are, how they are made, and what of it is whose

## The card

```
NAME          The Forty. Each has a name, and it is on a tape sewn to the hem of the blanket they lay under.
WHAT IT DOES  They lay down in what they had on, with one blanket each, and got up again.
REAL TRADE    Nobody is put to sleep naked in a ship that is running out of everything. Long underwear, two pairs of socks, a jumper: what
              trawler crews, polar huts and miners' dry rooms all came to. Invented: only the hundred years.
HOW           Nineteen degrees in the room and less in the bed. So wool next to wool, nothing with a belt or a buckle to lie on, boots off and under
              the bed. The blanket is the bed's own, 1.3 by 1.95 metres, and it has been their coat ever since they stood up.
WHY SO        Coats and working clothes went into the garden's heap and the filters years before. What was left was what could be darned.
WHO MINDED IT Whoever had the day darned. There is a hand to be told by its darns in every jumper in the room.
A HUNDRED YEARS LATER   Knees and elbows gone at the crease they lay in. Cuffs let out and turned. One wool mended with whatever wool there was.
              Their hair was cut the day before they lay down, all in one evening, by two people, and has not grown much. The old have less of it.
THE PLAYER    Meets the backs of their heads. They are slow, they hold on to things, and they turn from the lamp.
SEEN FROM 20 M   People: no two the same height, some thick, some thin, stooped or straight, a blanket hanging off one shoulder. What moves is
              one of them shifting from one foot to the other.
SEEN FROM 1 M    A hand shut on a blanket's edge, its knuckles pale. A darn in another colour. An ear, and hair cut badly round it.
SOUND         Asleep: breath. Up: felt soles, a cough, low talk that stops when a droid comes near.
LEAVES OUT    Hoods, robes, bare feet, uniform, sandals, one colour for all, anybody posed. Any face to the lamp.
```

> The walker came round the garden and there were people at the counter. One had her back to it. She had a grey blanket round her with a brown stripe, and it had slid off one shoulder, and under it was a green jumper with a blue elbow. Her hair had been cut with the wrong scissors. She was holding the blanket shut with one hand and holding on to the counter with the other. She put her weight on her left foot, and after a while on her right. The walker's lamp reached her and she turned her head away from it, not fast. Beside her a very tall man moved up to make room.

## Ten bodies

| | Who | Age | Build | Hair | Wears |
|---|---|---|---|---|---|
| a | man, West African | 46 | broad, 1.80 m | cropped, going grey | jumper, work trousers, boots |
| b | woman, northern | 62 | thin, 1.73 m | grey, tied low | roll-neck, thermals, slippers |
| c | man, Andean | 33 | short, solid, 1.64 m | black, thick | jumper, work trousers, socks |
| d | woman, east Asian | 38 | small, slight, 1.57 m | black, to the jaw | jumper, thermals, slippers |
| e | man, Levantine | 66 | heavy, stooped, 1.71 m | thin on top, grey | jumper, work trousers, slippers |
| f | woman, West African | 52 | broad, 1.68 m | cropped | roll-neck, work trousers, boots |
| g | man, Slav | 57 | tall, gaunt, 1.88 m | brown, receding | jumper, work trousers, socks |
| h | woman, Korean | 24 | slim, 1.66 m | black, tied high | jumper, work trousers, boots |
| i | man, Irish | 27 | big shoulders, 1.83 m | red-brown | jumper, work trousers, boots |
| j | girl | 13 | 1.50 m, thin | brown, tied | jumper handed down, work trousers taken in, socks |

Each comes twice over: a second head of hair or a cap, other shoes, other wool, and the other way round.

A child's drawings hang in the homes, so there was one. She is always dressed as the others are, and her jumper is too big for her.

## How they are made

All of it by script, in game/tools, and none of what comes out is in git:

1. `blender/folk_bodies.py`: ten bodies out of MPFB 2, a Blender add-on, each scaled to its height, with a skeleton and with the eyelids most of the way down.
2. `blender/folk_cut.py`: a jumper and trousers cut out of a body. All ten have the same corners in the same order, so what is cut once fits all.
3. `blender/folk_pose.py`: how each stands, sits, gets up and walks. Own work: figures for hips, feet and hands, and the joints follow.
   Two of them, f and i, can also lean: a flat right hand put on something 0.90 m high, the weight on one leg, the head down (`Way.leans`).
4. `blender/folk_cloth.py`: trousers, then jumper over them, worked out as cloth over twenty seconds of going about. Then what that does not know:
   a jumper hangs from the chest and the shoulder blades and gathers at its welt, there is an arm in each sleeve, and trousers go over boots. A blanket is first laid round
   what they have on, for each picture, from the neck down, and then let go of as cloth: a hand has its edge, the shoulders keep it, and the rest
   falls on to whatever is under it. Without the first of the two it bunched up and never settled.
   Standing, it is laid differently: over the shoulders and down the upper arms, its edges brought to the hand at the breast, one side further down than
   the other, narrower at the hem than at the elbows. `throw` lays it and `upright` lets it fall.
   Trousers are creased where trousers are: out from the crotch, behind the knee, and in a break over the shoe. Their hem is open, and the shoe comes out of it.
5. `folk_threads.py`: knitting, thermal, drill and blanket wool, drawn stitch by stitch; darns, patches, a name tape. `blender/folk_hair.py`: hair and caps.
6. `blender/folk_small.py`: collars, cuffs, socks, slippers, boots, a cup. `blender/folk_beds.py`: those still asleep, and beds that somebody has left.
   A blanket has a sixth more length than the bed it covers, or it lies from shoulder to hip like a board and whoever is under it looks boxed. Three lie on
   their backs, three on their sides or their faces, and one is about to wake; the three whose heads show from the foot of the bed as well are dealt twice as often.
7. `blender/folk_pack.py`, then `folk_make.gd`: into what the game loads. Where every corner of the cloth is goes on a page, picture by picture, and
   `kit/folk_cloth.gdshader` reads it; heads, hands and shoes hang from a few bones on a second, very small page.

```
FOLK_WORK=<folder> blender -b -P game/tools/blender/folk_bodies.py          (MPFB 2 enabled)
FOLK_WORK=<folder> blender -b -P game/tools/blender/folk_cloth.py -- a      (each of a to j; an hour or so, several at once)
FOLK_WORK=<folder> blender -b -P game/tools/blender/folk_beds.py -- lies0   (each of lies0 to lies6, empty0 to empty2; then -- pack)
FOLK_WORK=<folder> blender -b -P game/tools/blender/folk_pack.py -- a       (each)
python game/tools/folk_threads.py; python game/tools/blender/folk_hair.py game/assets/models/folk/strands.png
FOLK_WORK=<folder> godot --headless --path game -s tools/folk_make.gd
```

Their clothes as they sit are from an earlier run of the same script than their clothes as they stand. A run from nothing makes all of it again, and those
who sit will then have other folds than they have now.

Do their feet slide? `godot --headless --path game -s dev/folk_feet.gd` sends each of the ten over a floor and says how far a sole that is down moves.

## What is whose

| What | From | Licence | In the game? |
|---|---|---|---|
| Base body, its skeleton's weights and its shape targets | MakeHuman core assets, as they come inside MPFB 2.0.18 | CC0 (makehumancommunity.org says so of the core assets) | Yes, changed: heads and hands |
| MPFB 2 itself | makehumancommunity.org / static.makehumancommunity.org | GPL 3 | No. Used as a tool; none of its code is here |
| Clothes, hair, caps, shoes, weaves, darns, movement, skin | Made for this, by the scripts above | Own | Yes |

Nothing else was used. MakeHuman's packs of clothes, hair and skins were not taken: many are CC-BY, and the servers that hold them ask not to be fetched from by programs.
