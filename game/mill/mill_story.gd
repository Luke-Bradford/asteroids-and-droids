class_name MillStory
extends RefCounted
## What the ship remembers as it is made whole, and what it takes to end the demo.
## The player is never told this: every fault in the hall was made on purpose, by a crew that wanted the ship stopped, and
## the droid is only what the ship has for hands. See docs/superpowers/specs/2026-12-25-the-demo.md.

## One line each, in the ship's own words. It does not say "I" until it has eaten again.
const LINES := {
	"wake": "Last entry: 36,891 days ago.",
	"crew": "Forty-one on the crew list. None of them answers.",
	"fuse": "The hall fuse had not blown. It was taken out.",
	"grip": "The grip was unscrewed. The screws were put back.",
	"relay": "The relay was taken, and the cover closed again after it.",
	"sled": "That sled did not slide. Its cold was poured away, and it was pushed.",
	"leads": "Two leads were crossed. It takes somebody who knows mills to stop one that way.",
	"slept": "You hung here for 36,891 days. Nobody asked me to wake you.",
	"hauler": "H-4 was sent to put the leads right. The crane was let down on it.",
	"mill": "Standing order 1: the works come first.",
	"eats": "The great plant failed, and the works ran on for nine days. They asked me to stop on the first.",
	"feeds": "Forty kilowatts will feed four. There were forty-one.",
	"row": "The fuse. The relay. The grip. They kept them where I had no hands.",
	"door": "It is welded, from the other side. The lamp is not mine. Behind it: nineteen degrees.",
	"gap": "The deck out there did not tear. It was cut, from the far side.",
	"crewlock": "The crew's own lock. No power goes to it, and no word comes from it.",
	"dray": "The tender. There was air in her for forty-one, and nobody cast off.",
	"ticker": "That could light the great plant again. It was put where the ship has no hands.",
	"under": "The nine days came out of these. Then there was nothing left in them, and the works stopped after all.",
	"brim": "Ten thousand megajoules. It lights the great plant once, or a garden for twenty-three days. I know which I was asked for.",
	"gallery": "This is what I ran on. The works only ever leaned on it.",
	"burnt": "That lead had been reported warm four times. I had the works to think of.",
	"cut": "Sawn through and squared off with a file. The fire was out by then. Somebody meant it to stay out.",
	"cover": "It took three of them to work that loose, and none of them told me. They were making sure.",
	"fuel": "It reads full, and it is. A hundred years have turned it into something that burns cleaner, and is far harder to light.",
	"lit": "There. I can feel every hall I have.",
	"pick_tank": "It called to say a gauge was stuck. The works had the channel.",
	"pick_foot": "It asked me to stand by for an hour. I do not stand by.",
	"pick_sold": "Sold to me, signed for, and its owner taken aboard. That makes one of the forty-one.",
	"pick_waiting": "Switched off by hand, in the right order. Somebody meant to come back.",
	"sailed": "I have not gone anywhere in a hundred years. I had an order to stay.",
	"yards": "Long Tom. It bought everything I ever made. It used to go round faster. Nobody answers.",
	"aboard": "Its mind had the same order I had: keep the works going.",
	"heart": "It let its furnace go cold, and gave what it had left to the people. I did not know that could be done.",
	"dark": "That was the light I steered by.",
	"tuck": "It was told to keep the beds made. Nobody was left to tell it to stop. I know how that goes.",
	"given": "It had enough for itself or for the window.",
	"board": "Sixty of them. Its mind stopped the works, and sixty got away. Read me the last line again.",
	"quiet": "They asked me to stop. I have stopped.",
}
## What has to have happened for each: a flag, or something in the rules asked for by name in `_so`.
const FLAGS := {"wake": "balcony", "slept": "lain", "hauler": "hauler", "mill": "mill", "eats": "fed", "feeds": "commons", "row": "row", "door": "door", "gap": "gap", "crewlock": "crewlock", "dray": "dray", "ticker": "ticker", "under": "under", "brim": "brim", "gallery": "gallery", "fuel": "fuel", "lit": "lit", "pick_tank": "pick_tank", "pick_foot": "pick_foot", "pick_sold": "pick_sold", "pick_waiting": "pick_waiting", "sailed": "sailed", "yards": "yards", "aboard": "aboard", "tuck": "tuck", "given": "given", "board": "board"}
## What makes a noise that is heard in the garden. The mill itself only hums.
const LOUD: Array[String] = ["lance", "intake", "grinder", "grinder2"]


## It has looked, and not run: from here it can be followed. Not saved, for neither is the visit.
var seen := false


func step(s: MillSim) -> void:
	for id: String in LINES:
		if s.flags.has("m_" + id) or not _so(s, id): continue
		s.flags["m_" + id] = true; s.events.append({"what": "remember", "id": id, "text": LINES[id]})


func _so(s: MillSim, id: String) -> bool:
	match id:
		"crew": return s.gives("pilot") > 0.0
		"fuse": return s.fitted.has("hall")
		"grip": return s.fitted.has("coolant")
		"relay": return s.fitted.has("drive")
		"sled": return s.clear("car1")
		"leads": return s.phase() == 1
		"burnt": return s.fitted.has("lead") or s.fire.out[MillFire.BURNT]
		"cut": return s.fitted.has("coldline") or s.fire.out[MillFire.SPLIT]
		"cover": return s.fire.cover >= 1.0
		"heart": return s.pot.jaws.any(func(j: float) -> bool: return j >= 1.0)
		"dark": return not s.working("lamp")
		"quiet": return ready(s) and hushed(s)
	return s.flags.has(FLAGS[id])


## Nothing aboard is eating.
func hushed(s: MillSim) -> bool: return LOUD.all(func(id: String) -> bool: return not s.working(id))
## All there is to be found in the garden has been found.
func ready(s: MillSim) -> bool: return s.flags.has("fed") and s.flags.has("row") and s.flags.has("door")
## Dark and quiet enough for whoever waters the garden. Once is all.
func may_come(s: MillSim) -> bool: return ready(s) and hushed(s) and not s.working("commons") and not s.flags.has("ended")


func end(s: MillSim) -> void:
	if s.flags.has("ended"): return
	seen = false; s.flags.ended = true; s.events.append({"what": "ended"})


## What is wanted once the ship is fed and the far door is open, or nothing if the rest of the works can say.
func aim(s: MillSim) -> Array[String]:
	if not s.flags.has("shoot"): return ["Look around", "Something here is not as it was left."]
	if not s.flags.has("row"): return ["See how they lived", "They ate along the wall there. Not everything on the counter is for eating."]
	if not s.flags.has("door"): return ["See what is past the garden", "There is one more door."]
	if s.flags.has("ended"): return []
	if not hushed(s): return ["Stop the works", "Whoever waters it does not come while the ship is eating."]
	if s.working("commons"): return ["Put out the lights", "It has never come into the light."]
	if seen: return ["See where it goes", "It has looked at you, and gone on with its rounds."]
	return ["Keep still", "It comes to the garden when it is dark, and nothing moves."]
