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
	"boot": "One left boot. Reported lost, 36,891 days ago.",
	"boot2": "And the right one. That closes the file.",
	"cab_in": "Somebody kept watch at that window for nine days. The log has it down as diligence.",
	"sets": "Breathing sets, four. The count is right again.",
	"grip": "The grip was unscrewed. The screws were put back.",
	"relay": "The relay was taken, and the cover closed again after it.",
	"sled": "That sled did not slide. Its cold was poured away, and it was pushed.",
	"leads": "Two leads were crossed. It takes somebody who knows mills to stop one that way.",
	"slept": "You hung here for 36,891 days. Nobody asked me to wake you.",
	"hauler": "H-4 was sent to put the leads right. The crane was let down on it.",
	"mill": "Standing order 1: the works come first.",
	"eats": "The great plant failed, and the works ran on for nine days. They asked me to stop on the first.",
	"feeds": "Forty kilowatts will feed four. There were forty-one.",
	"rings": "The rings in the throat have hold again. What comes in between them will not touch them.",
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
	"cold": "The Kettle. The last word I had from her was: hold full, all well.",
	"kettle": "Her hatch is frozen from the inside. Nothing in the dark does that.",
	"lamp": "There is a lamp in there. It is none of mine.",
	"beds": "Sling over sling, on every wall. There were six in her crew.",
	"rooms": "Both valves to the rooms. That is how the ice got out. She let her cargo go, and kept sixty-six people warm. She was asked once.",
	"thaws": "It was told to keep that way clear, and lit its lamp when it could not.",
	"ways": "Dry, from end to end. She could carry again. I would have liked to tell her so.",
	"seed": "Sixty mouths to feed, and they left it for somebody they would never meet.",
	"green": "That bed feeds one. It always did feed one. I never asked who.",
	"winks": "There is a light far down by the sun that comes and goes. I had it down as a fault in my eye. I have asked the desk.",
	"bright": "It has gone round for ninety years. It was never my eye.",
	"parasol": "The Parasol. One of mine learned her trade there. I marked it down as time lost to the works.",
	"ward": "Keep them cold until relieved. She had that order, and I had mine. She stopped waiting.",
	"sitter": "It has nothing to count, and it is counting. I have done that.",
	"nurse": "It knocked, and somebody knocked back. I had that door down as a wall.",
	"quiet": "They asked me to stop. I have stopped.",
	"called": "There is one more call I put down as noise. It came every day for eleven years. Harrow, forty-one. We can take you yet.",
	"gate": "The Turnstile. It is still holding the door.",
	"turnstile": "It weighed us all to the kilogram. What went out had to come in.",
	"slate": "It never stopped counting us. I had stopped.",
	"warm": "Eleven are cold and one is not. That was done on purpose, for the last boat. Then there was nobody left to undo it.",
	"forty": "They are thinner than I have them written down. I have changed what I have written.",
	"struck": "Standing order 1: keep the works going. I have struck it out. I am writing another.",
	"whole": "One note. I had forgotten that it was one note.",
}
## What has to have happened for each: a flag, or something in the rules asked for by name in `_so`.
const FLAGS := {"wake": "balcony", "boot": "boot", "boot2": "boot2", "cab_in": "cab_in", "sets": "sets", "slept": "lain", "hauler": "hauler", "mill": "mill", "eats": "fed", "feeds": "commons", "row": "row", "door": "door", "gap": "gap", "crewlock": "crewlock", "dray": "dray", "ticker": "ticker", "under": "under", "brim": "brim", "gallery": "gallery", "fuel": "fuel", "lit": "lit", "pick_tank": "pick_tank", "pick_foot": "pick_foot", "pick_sold": "pick_sold", "pick_waiting": "pick_waiting", "sailed": "sailed", "yards": "yards", "aboard": "aboard", "tuck": "tuck", "given": "given", "board": "board", "cold": "cold", "kettle": "kettle", "bright": "bright", "parasol": MillParasol.SEEN, "sitter": "sitter", "nurse": "nurse", "called": "nurse", "gate": "gate", "turnstile": MillGate.SEEN}
## What is only to be seen from one of the Kettle's rooms, by whichever droid is in it.
const HERS := {"lamp": 1, "beds": 3, "rooms": 4}
## What makes a noise that is heard in the garden. The mill itself only hums.
const LOUD: Array[String] = ["lance", "intake", "grinder", "grinder2"]


## It has looked, and not run: from here it can be followed. Not saved, for neither is the visit.
var seen := false
## Does a droid in the crew's hall show a light?
var lamp := false


func step(s: MillSim) -> void:
	for id: String in LINES:
		if s.flags.has("m_" + id) or not _so(s, id): continue
		s.flags["m_" + id] = true; s.events.append({"what": "remember", "id": id, "text": LINES[id]})


## The last thing it said, or nothing if it has not spoken.
func last(s: MillSim) -> String:
	var out := ""; for f: String in s.flags: if f.begins_with("m_") and LINES.has(f.substr(2)): out = LINES[f.substr(2)]
	return out


func _so(s: MillSim, id: String) -> bool:
	match id:
		"crew": return s.gives("pilot") > 0.0
		"fuse": return s.fitted.has("hall")
		"grip": return s.fitted.has("coolant")
		"relay": return s.fitted.has("drive")
		"sled": return s.clear("car1")
		"leads": return s.phase() == 1
		"rings": return s.working("intake")
		"burnt": return s.fitted.has("lead") or s.fire.out[MillFire.BURNT]
		"cut": return s.fitted.has("coldline") or s.fire.out[MillFire.SPLIT]
		"cover": return s.fire.cover >= 1.0
		"heart": return s.pot.jaws.any(func(j: float) -> bool: return j >= 1.0)
		"dark": return not s.working("lamp")
		"quiet": return ready(s) and hushed(s)
		"thaws": return s.kettle.fellow.free
		"seed": return s.items.values().any(func(i: Dictionary) -> bool: return i.kind == MillGarden.SEED and i.where != MillGarden.KEPT)
		"green": return s.garden.ripe() > 0
		"winks": return s.flags.has("m_green") and s.voyage.knows(s, MillVoyage.INNER)
		"ward": return s.about.any(MillParasol.warded)
		"slate": return s.about.any(MillGate.watched)
		"warm": return s.about.any(MillGate.at_ring) and not s.gate.ring.cold()
		"whole": return not s.gate.ring.strap
		"forty": return s.forty.opened()
		"struck": return s.forty.up == MillForty.MANY and not s.gate.ring.strap
		"ways": return s.flags.has("kettle") and s.kettle.dry()
	if HERS.has(id): return s.about.any(func(p: Vector3) -> bool: return MillKettle.room_of(p) == HERS[id])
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


## What is wanted once she can sail, wherever she lies: first what is to be done where she is, then what those behind the door want, then a place that
## is known of and where nobody has been, and last what was left half done. There is always something, until there is nothing.
func onward(s: MillSim) -> Array[String]:
	var here: Array[String] = []
	match s.voyage.here:
		"yards": here = _aim_yards(s)
		MillVoyage.OUTER: here = aim_cold(s)
		MillVoyage.INNER: here = aim_bright(s)
		MillVoyage.LAST: here = aim_gate(s)
	if not here.is_empty(): return here
	var up := aim_forty(s); if not up.is_empty(): return up
	if not s.flags.has("sailed"): return ["Find who is left", "She can go again. The watch's desk knows of one place that still turns."]
	for place: String in NEXT: if s.voyage.knows(s, place) and not s.flags.has(place): return _two(NEXT[place])
	return _left(s)


## What is said of each place from when it is known of until she has been there.
const NEXT := {
	"cold": ["Follow the boats", "They went for water, to where it is cold. The desk can find it now."],
	"bright": ["Look into that light", "Far down by the sun something comes and goes. The desk has it now."],
	"gate": ["Answer the call", "It came every day for eleven years, and they had a place for forty-one. The desk knows from where."],
}
static func _two(a: Array) -> Array[String]: var out: Array[String] = []; out.assign(a); return out


## What was begun somewhere and is not done.
func _left(s: MillSim) -> Array[String]:
	var r := s.gate.ring; var f := s.forty
	if f.phase == MillForty.GONE: return ["The garden wants water", "There is nothing else that has to be done."]
	if s.flags.has(MillVoyage.OUTER) and not s.garden.sown:
		if s.items.values().any(func(i: Dictionary) -> bool: return i.kind == MillGarden.SEED and i.where != MillGarden.KEPT): return ["Sow what they left", "There is a bed of dry soil in the garden."]
		return ["Go back to the Kettle", "Somebody there left a case, marked for whoever comes next."]
	if s.garden.sown and s.garden.wet <= 0.0: return ["Water the bed", "It drinks from its foot, and ice is water."]
	if s.garden.sown and s.garden.ripe() == 0: return ["Let it grow", "It wants light, and a season."]
	if s.flags.has(MillVoyage.INNER) and not s.parasol.nurse.home: return ["Go back to the Parasol", "Somebody is still at the last bed there, and knows what to do at a door."]
	if s.parasol.nurse.home and f.trust == MillForty.SLIP: return ["Answer them", "They have asked for one thing they cannot see from in there. It was put in writing."]
	if s.parasol.nurse.home and not f.opened(): return ["Let it knock", "Somebody is awake behind that door. They will want to know who is out here, and what it has turned into."]
	if s.flags.has(MillVoyage.LAST) and (r.strap or not r.cold()): return ["Go back to the Turnstile", "Its ring is not whole yet."]
	if s.flags.has(MillVoyage.LAST) and f.up == MillForty.MANY: return ["Go back to the Gate", "They are all awake, and it is open to them."]
	if s.pot.where != MillPot.HOME: return ["Go back to Long Tom", "Its heart is still there. It is four tonnes, and there is a place for it here."]
	if s.flags.has("yards") and not s.flags.has("board"): return ["Ask after them", "Somebody lived at the far end of Long Tom. They may have left word of where they went."]
	if not s.flags.has("cast"): return ["Cast something", "It stands on the deck by the mouth, and wants what only the fire gives."]
	return ["The works are yours", "There is power aboard for every hall she has."]


func _aim_yards(s: MillSim) -> Array[String]:
	if not s.flags.has("aboard"): return ["Get aboard Long Tom", "All of it moves but one place."]
	if s.pot.where != MillPot.HOME: return ["Bring its heart home", "It is four tonnes, and down where things weigh."]
	if not s.flags.has("cast"): return ["Cast something", "It stands on the deck by the mouth, and wants what only the fire gives."]
	if not s.flags.has("board"): return ["See who lived there", "The far end of it goes round slowly. There are windows."]
	return []


## What is wanted at the Cold, or nothing if all is done there. It says what, and never how.
func aim_cold(s: MillSim) -> Array[String]:
	var k := s.kettle
	if not s.flags.has("kettle"): return ["Get aboard the Kettle", "She lies off the deck, and the beam reaches as far as her porch." if s.wears(MillMap.COAT) else "It is colder over there than a bare droid can stand for long."]
	if not s.flags.has("m_lamp"): return ["Get in", "It is only ice that holds her doors. Ice goes from where it is warm to where it is not."]
	if not k.fellow.free: return ["See whose lamp that is", "It is fourteen metres in, and has not moved in a hundred years."]
	if not k.dry(): return ["Clear her ways", "There is a season's work in it for two droids, or for her. She is set for something else."]
	if not s.garden.sown: return ["Take home what was left", "By her hold there is a case, marked for whoever comes next. There is a bed of dry soil in the garden."]
	if s.garden.wet <= 0.0: return ["Water the bed", "There is ice here for years, and it drinks from its foot."]
	return []


## What is wanted at the Bright. The same.
func aim_bright(s: MillSim) -> Array[String]:
	var p := s.parasol
	if not s.flags.has(MillParasol.SEEN): return ["Get aboard the Parasol", "She keeps the sun off whatever lies behind her. One thing gets by."]
	if p.door < 1.0: return ["Get in at the ward", "Nothing aboard her has any power, and there is more light outside than anybody could use."]
	if not p.sitter.awake: return ["See to whoever is at the last bed", "Eighteen hours for each, it says on the rails, and somebody beside them for all of it."]
	if not p.nurse.home: return ["Take it home", "It knows what to do at a door that nobody has opened."]
	if not s.flags.has("nurse"): return ["Let it knock", "It found the door by itself."]
	return []


## What is wanted at the Gate. The same.
func aim_gate(s: MillSim) -> Array[String]:
	var r := s.gate.ring
	if not s.flags.has(MillGate.SEEN): return ["Get over to the Turnstile", "It has had one ship left on its list for a hundred years."]
	if not r.out(): return ["See what ails the ring", "Twelve lengths, and eleven of them alike." if not s.flags.has("m_warm") else "The sun is on it. It was never meant to be for long."]
	if not r.cold(): return ["Let it go cold", "It has its shade again. The rest is a night or two."]
	if r.strap: return ["See to the strap", "It carried what the length should. It carries nothing now."]
	if s.forty.phase == MillForty.GONE: return []
	if s.forty.phase == MillForty.GOES: return ["Watch", "They will not look back. They were asked not to."]
	var up := aim_forty(s); if not up.is_empty(): return up
	if not s.forty.opened(): return ["The ring is whole", "It wants a ship's weight put through it, and there is somebody to ask first."]
	if not s.tender.alive(s): return ["Put back what was hers", "There was air in that boat for forty-one. It is dark in her now, and cold."]
	if s.forty.phase == MillForty.WAITS and not r.fed(): return ["Give the ring what she has", "It is half a kilometre from the last coil to where the strap was. No cable is that long."]
	return ["Let them go", "They know the way from here."]


## What is wanted by those behind the door, wherever she lies, or nothing if they want nothing.
func aim_forty(s: MillSim) -> Array[String]:
	var f := s.forty; if not f.opened() or f.up == MillForty.MANY or f.phase != MillForty.HERE: return []
	if f.up == 1: return ["Sit with them", "There are two stools by the second bed. It takes as long as it takes."]
	return ["Give them time", "They are waking one another now, and each who is up wakes one more."]


## What is wanted once the ship is fed and the far door is open, or nothing if the rest of the works can say.
func aim(s: MillSim) -> Array[String]:
	if not s.flags.has("shoot"): return ["Look around", "Something here is not as it was left."]
	if not s.flags.has("row"): return ["See how they lived", "They ate along the wall there. Not everything on the counter is for eating."]
	if not s.flags.has("door"): return ["See what is past the garden", "There is one more door."]
	if s.flags.has("ended"): return []
	if not hushed(s): return ["Stop the works", "Whoever waters it does not come while the ship is eating."]
	if s.working("commons"): return ["Put out the lights", "It has never come into the light."]
	if lamp: return ["Put out the lights", "It has never come into the light, and you carry one."]
	if seen: return ["See where it goes", "It has looked at you, and gone on with its rounds."]
	return ["Keep still", "It comes to the garden when it is dark, and nothing moves."]
