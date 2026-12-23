class_name WorksMap
extends RefCounted
## The first true-scale stretch of the Harrow: a droid dock, a lane between the hulls, part
## of Main Street, Works Annex 4, and the crusher hall. Metres; the bow is toward -Z.

const STREET := Rect2(-4.5, 0, 9, 140)
const STREET_HIGH := 7.0
const HALL := AABB(Vector3(-30, -38, 146), Vector3(60, 74, 120))

## id: [name, x0, z0, x1, z1, height, section]
const ROOMS := {
	"dock": ["Droid dock 7", -12.0, 18.0, -7.1, 24.0, 2.3, "veins"],
	"lane": ["Droid lane", -6.95, 10.0, -5.45, 64.0, 1.5, "veins"],
	"street": ["Main Street", -4.5, 0.0, 4.5, 140.0, 7.0, "street"],
	"spur": ["Annex 4 passage", 4.8, 78.5, 30.0, 81.5, 2.9, "annex"],
	"shop": ["Workshop", 8.0, 81.8, 18.0, 92.0, 4.0, "annex"],
	"plant": ["Plant room", 8.0, 67.0, 18.0, 78.2, 4.0, "annex"],
	"mess": ["Crew mess", 20.0, 81.8, 29.0, 90.0, 2.8, "annex"],
	"pumps": ["Pump room", 20.0, 65.0, 30.0, 78.2, 6.5, "annex"],
	"nest": ["Welder nest", 30.3, 77.0, 36.0, 83.0, 2.8, "annex"],
	"hall": ["Crusher hall", -30.0, 146.0, 30.0, 266.0, 36.0, "crusher"],
}
const SECTIONS := {"veins": "The Veins", "street": "Main Street", "annex": "Works Annex 4", "crusher": "Crusher hall"}

## Places anything can walk, crawl, climb or fly between.
const NODES := {
	"dock": Vector3(-9.5, 0, 21), "dock_b": Vector3(-9.6, 0, 19.4), "dock_r": Vector3(-10.6, 0, 22.8), "hatch": Vector3(-7.0, 0, 21), "lane_a": Vector3(-6.2, 0, 21), "lane_n": Vector3(-6.2, 0, 12.6), "lane_b": Vector3(-6.2, 0, 34), "lane_c": Vector3(-6.2, 0, 50), "lane_d": Vector3(-6.2, 0, 56),
	"grille": Vector3(-4.95, 0, 56), "st_60": Vector3(-1.5, 0, 56.4), "st_44": Vector3(-1.5, 0, 44), "st_25": Vector3(-1.5, 0, 25), "st_5": Vector3(-2, 0, 6), "st_70": Vector3(-1.5, 0, 69.6), "st_80": Vector3(0, 0, 80), "st_100": Vector3(-1, 0, 100), "st_120": Vector3(-1, 0, 120), "st_137": Vector3(0, 0, 137),
	"annex_door": Vector3(4.65, 0, 80), "sp_a": Vector3(8, 0, 80), "sp_b": Vector3(13, 0, 80), "sp_c": Vector3(24, 0, 80), "sp_d": Vector3(27.2, 0, 80), "nest": Vector3(32.6, 0, 80),
	"shop": Vector3(13, 0, 83.6), "shop_b": Vector3(15, 0, 88), "shop_c": Vector3(10.6, 0, 88.5), "plant": Vector3(13, 0, 76.4), "plant_b": Vector3(13, 0, 71.5), "mess": Vector3(24, 0, 84), "mess_b": Vector3(24.0, 0, 86.8), "pumps": Vector3(24, 0, 76.4), "pumps_b": Vector3(25.5, 0, 70), "leak": Vector3(29.1, 4.4, 70),
	"hall_door": Vector3(0, 0, 140.5), "gal": Vector3(0, 0, 149), "gal_b": Vector3(4, 0, 155), "cat_a": Vector3(-20, 0, 150), "cat_b": Vector3(-27, 0, 152), "cat_c": Vector3(-27, 0, 190), "cat_d": Vector3(-27, 0, 201), "deck": Vector3(-20, 0, 224),
}
## [from, to, how, door]. how: "" anything on the ground, "lane" small bodies only,
## "climb" the welder, "air" the probe.
const LINKS: Array[Array] = [
	["dock", "dock_b", "lane", ""], ["dock", "dock_r", "lane", ""], ["dock", "hatch", "lane", ""], ["hatch", "lane_a", "lane", "hatch"], ["lane_a", "lane_n", "lane", ""], ["lane_a", "lane_b", "lane", ""], ["lane_b", "lane_c", "lane", ""], ["lane_c", "lane_d", "lane", ""], ["lane_d", "grille", "lane", ""], ["grille", "st_60", "lane", "grille"],
	["st_60", "st_44", "", ""], ["st_44", "st_25", "", ""], ["st_25", "st_5", "", ""], ["st_60", "st_70", "", ""], ["st_70", "st_80", "", ""], ["st_80", "st_100", "", ""], ["st_100", "st_120", "", ""], ["st_120", "st_137", "", ""],
	["st_80", "annex_door", "", ""], ["annex_door", "sp_a", "", "annex_door"], ["sp_a", "sp_b", "", ""], ["sp_b", "sp_c", "", ""], ["sp_c", "sp_d", "", ""], ["sp_d", "nest", "", "debris"],
	["sp_b", "shop", "", ""], ["shop", "shop_b", "", ""], ["shop", "shop_c", "", ""], ["sp_b", "plant", "", ""], ["plant", "plant_b", "", ""], ["sp_c", "mess", "", ""], ["mess", "mess_b", "lane", ""], ["sp_c", "pumps", "", ""], ["pumps", "pumps_b", "", ""], ["pumps_b", "leak", "climb", ""],
	["st_137", "hall_door", "", ""], ["hall_door", "gal", "", "hall_door"], ["gal", "gal_b", "", ""], ["gal", "cat_a", "", ""], ["cat_a", "cat_b", "", ""], ["cat_b", "cat_c", "", ""], ["cat_c", "cat_d", "", ""], ["cat_d", "deck", "air", ""], ["gal", "deck", "air", ""],
]

## Everything that can be worked on. parts: what must be fitted once. kw: what it draws, or
## gives when it is a source. bus: which wiring it hangs off. who: the only body able to do it.
const THINGS := {
	"rtg": {"name": "Isotope cell", "at": Vector3(-11.6, 0, 22.8), "node": "dock_r", "kind": "source", "kw": 2.0, "bus": "rtg", "about": "A decay battery. Weak, and will outlast the stars nearby."},
	"bench": {"name": "Field bench", "at": Vector3(-9.6, 0, 18.5), "node": "dock_b", "kind": "bench", "kw": 1.0, "bus": "rtg", "on": true},
	"hatch": {"name": "Lane hatch", "at": Vector3(-7.05, 0, 21), "node": "hatch", "kind": "door", "kw": 1.0, "bus": "hatch"},
	"grille": {"name": "Maintenance grille", "at": Vector3(-4.95, 0, 56), "node": "grille", "kind": "force"},
	"cart": {"name": "Generator cart", "at": Vector3(-3.6, 0, 66), "node": "st_70", "kind": "generator", "kw": 14.0, "bus": "cart"},
	"tram_tank": {"name": "Tram fuel tank", "at": Vector3(0.6, 0, 58), "node": "st_60", "kind": "tank"},
	"tram_pack": {"name": "Tram power pack", "at": Vector3(0.6, 0, 66.5), "node": "st_70", "kind": "source", "kw": 9.0, "bus": "tram", "parts": {"coil": 1}, "about": "The tram's own reactor, thumb-sized and still warm. It needs a new coil."},
	"street_box": {"name": "Street junction", "at": Vector3(-4.2, 0, 73), "node": "st_70", "kind": "junction", "bus": "street", "parts": {"fuse": 1}},
	"street_lights": {"name": "Street lighting", "kind": "load", "kw": 4.0, "bus": "street", "section": "street", "on": true},
	"annex_door": {"name": "Annex 4 door", "at": Vector3(4.65, 0, 80), "node": "annex_door", "kind": "door", "kw": 2.0, "bus": "street", "parts": {"coil": 1, "sensor": 1}},
	"annex_box": {"name": "Annex junction", "at": Vector3(6.2, 0, 81.3), "node": "sp_a", "kind": "junction", "bus": "annex", "parts": {"fuse": 1}},
	"annex_lights": {"name": "Annex lighting", "kind": "load", "kw": 2.0, "bus": "annex", "section": "annex", "on": true},
	"relay": {"name": "Network relay", "at": Vector3(18.8, 0, 81.3), "node": "sp_c", "kind": "relay", "kw": 1.0, "bus": "annex", "section": "annex", "parts": {"board": 1}, "on": true},
	"fab": {"name": "Workshop fabricator", "at": Vector3(15, 0, 90.6), "node": "shop_b", "kind": "bench", "kw": 3.0, "bus": "annex", "on": true},
	"hauler_dock": {"name": "Hauler cradle", "at": Vector3(9.4, 0, 89.8), "node": "shop_c", "kind": "cradle", "kw": 2.0, "bus": "annex", "parts": {"cell": 1}, "wakes": "hauler"},
	"plant": {"name": "Plant generator", "at": Vector3(13, 0, 69), "node": "plant_b", "kind": "generator", "kw": 32.0, "bus": "annex", "parts": {"coil": 1, "fuse": 1, "pipe": 1}},
	"main_tank": {"name": "Main fuel line", "at": Vector3(17.2, 0, 72), "node": "plant_b", "kind": "tank"},
	"debris": {"name": "Fallen ceiling", "at": Vector3(29.8, 0, 80), "node": "sp_d", "kind": "force"},
	"welder_dock": {"name": "Welder cradle", "at": Vector3(34.8, 0, 80), "node": "nest", "kind": "cradle", "kw": 2.0, "bus": "annex", "parts": {"coil": 1}, "wakes": "welder"},
	"leak": {"name": "Split coolant main", "at": Vector3(29.8, 4.4, 70), "node": "leak", "kind": "fix", "parts": {"plate": 1, "pipe": 1}, "who": "welder"},
	"pump": {"name": "Coolant pump", "at": Vector3(25.5, 0, 67.2), "node": "pumps_b", "kind": "load", "kw": 10.0, "bus": "annex", "parts": {"fuse": 1}, "needs": ["leak"], "section": "annex"},
	"hall_door": {"name": "Hall pressure door", "at": Vector3(0, 0, 141.5), "node": "hall_door", "kind": "door", "kw": 4.0, "bus": "street", "parts": {"coil": 1}},
	"hall_box": {"name": "Hall junction", "at": Vector3(-6, 0, 147.0), "node": "gal", "kind": "junction", "bus": "hall", "parts": {"fuse": 2}},
	"hall_lights": {"name": "Hall floods", "kind": "load", "kw": 6.0, "bus": "hall", "section": "crusher", "on": true},
	"hall_relay": {"name": "Hall relay", "at": Vector3(8, 0, 147.0), "node": "gal", "kind": "relay", "kw": 1.0, "bus": "hall", "section": "crusher", "parts": {"board": 1, "sensor": 1}, "on": true},
	"canary_dock": {"name": "Probe cradle", "at": Vector3(10.5, 0, 153), "node": "gal_b", "kind": "cradle", "kw": 1.0, "bus": "hall", "parts": {"cell": 1}, "wakes": "canary"},
	"jam": {"name": "Wedged slab", "at": Vector3(-24.6, 0, 190), "node": "cat_c", "kind": "force"},
	"jaw_box": {"name": "Jaw drive", "at": Vector3(-18, 0, 224), "node": "deck", "kind": "junction", "bus": "jaw"},
	"crusher": {"name": "Crusher", "at": Vector3(0, 0, 157.2), "node": "gal_b", "kind": "crusher", "kw": 36.0, "bus": "jaw", "needs": ["leak", "jam", "hall_box"]},
}

const KINDS := {
	"repair": {"name": "Repair unit", "small": true, "ways": ["", "lane"], "speed": 3.4, "eye": 0.92, "radius": 0.32, "carry": 40.0, "about": "Cuts, builds, fits parts. Goes through the lanes."},
	"hauler": {"name": "Hauler", "small": false, "ways": [""], "speed": 2.7, "eye": 1.35, "radius": 0.62, "carry": 200.0, "about": "Shifts what nothing else can. Carries for everyone."},
	"welder": {"name": "Welder", "small": false, "ways": ["", "climb"], "speed": 3.0, "eye": 0.7, "radius": 0.42, "carry": 0.0, "about": "Climbs. Seals pipes and plates out of reach."},
	"canary": {"name": "Probe", "small": true, "ways": ["", "lane", "air"], "speed": 6.0, "eye": 0.0, "radius": 0.2, "carry": 0.0, "about": "Flies. Carries a line across any gap."},
}

## Wreckage to cut up: [position, model or shape, yields].
static func scrap() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for s: Array in [
		[Vector3(-11.4, 0, 19.2), "actuator"], [Vector3(-8.0, 0, 23.4), "sensor_b"], [Vector3(-7.9, 0, 18.7), "loom"], [Vector3(-10.9, 0, 21.0), "plating"], [Vector3(-6.3, 0, 58.6), "loom"], [Vector3(-6.2, 0, 61.2), "plating"], [Vector3(-6.2, 0, 11.0), "console"],
		[Vector3(3.6, 0, 8), "rack_b"], [Vector3(-3.9, 0, 14), "pod"], [Vector3(3.7, 0, 22), "console"], [Vector3(-3.8, 0, 31), "exchanger"], [Vector3(3.4, 0, 37), "fuel_cell"], [Vector3(-3.9, 0, 46), "actuator_b"], [Vector3(-3.8, 0, 52.4), "loom"], [Vector3(3.9, 0, 72), "rack"], [Vector3(-3.9, 0, 86), "console"], [Vector3(3.6, 0, 94), "husk"], [Vector3(-3.6, 0, 107), "plating"], [Vector3(3.7, 0, 113), "rack_b"], [Vector3(-3.8, 0, 124), "pod"], [Vector3(3.5, 0, 131), "loom"],
		[Vector3(10.6, 0, 78.92), "plating"], [Vector3(21.5, 0, 81.0), "loom"], [Vector3(17.2, 0, 83.4), "actuator"], [Vector3(8.8, 0, 84.0), "console"], [Vector3(17.2, 0, 86.6), "exchanger"], [Vector3(12.4, 0, 91.2), "valve"], [Vector3(9.0, 0, 76.8), "rack"], [Vector3(9.0, 0, 69.5), "fuel_cell"], [Vector3(16.6, 0, 77.2), "console"], [Vector3(21.2, 0, 88.9), "sensor"], [Vector3(28.0, 0, 83.0), "plating"], [Vector3(21.0, 0, 67.0), "rack_b"], [Vector3(21.2, 0, 73.5), "fuel_cell"], [Vector3(32.0, 0, 78.0), "console"], [Vector3(31.4, 0, 82.2), "loom"],
		[Vector3(-11.5, 0, 148.2), "rack"], [Vector3(12.8, 0, 148.4), "exchanger"], [Vector3(-12.8, 0, 156.5), "console"], [Vector3(-28.2, 0, 165), "plating"], [Vector3(-28.2, 0, 178), "loom"], [Vector3(-25.6, 0, 199), "pod"]]:
		out.append({"at": s[0], "model": s[1], "gives": WorksPieces.yields(s[1])})
	return out


static func room_at(p: Vector3) -> String:
	for id: String in ROOMS:
		var r: Array = ROOMS[id]
		if p.x >= r[1] - 0.15 and p.x <= r[3] + 0.15 and p.z >= r[2] - 0.15 and p.z <= r[4] + 0.15: return id
	return ""


static func section_at(p: Vector3) -> String:
	var r := room_at(p)
	return ROOMS[r][6] if r != "" else ("street" if p.z > 138 and p.z < 147 else "annex")


static func nearest(p: Vector3) -> String:
	var best := ""; var score := INF; var room := room_at(p)
	for id: String in NODES:
		var d := (NODES[id] as Vector3).distance_to(p) + (0.0 if room_at(NODES[id]) == room else 30.0)
		if d < score: score = d; best = id
	return best


## Shortest way between two places for something that can use the given ways, through doors
## that are open. Empty when there is none.
static func route(from: String, to: String, ways: Array, open: Dictionary) -> Array[String]:
	var cost := {from: 0.0}; var came := {}; var todo: Array[String] = [from]
	while not todo.is_empty():
		var here := todo[0]
		for id in todo:
			if cost[id] < cost[here]: here = id
		todo.erase(here)
		if here == to:
			var path: Array[String] = []; var step := to
			while true:
				path.push_front(step)
				if not came.has(step): return path
				step = came[step]
		for l in LINKS:
			var next: String = l[1] if l[0] == here else (l[0] if l[1] == here else "")
			if next == "" or not ways.has(l[2]) or (l[3] != "" and not open.has(l[3])): continue
			var total: float = cost[here] + (NODES[here] as Vector3).distance_to(NODES[next])
			if total < cost.get(next, INF):
				cost[next] = total; came[next] = here
				if not todo.has(next): todo.append(next)
	return []


static func length(path: Array[String]) -> float:
	var total := 0.0
	for k in path.size() - 1: total += (NODES[path[k]] as Vector3).distance_to(NODES[path[k + 1]])
	return total
