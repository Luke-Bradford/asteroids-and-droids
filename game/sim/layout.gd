class_name Layout
extends RefCounted
## Where everything is aboard. One source for the walls, the doors, the droids' routes and
## the places where work is done. Metres; the bow is toward -Z.

const CORRIDOR := "spine"
## id: [name, x0, z0, x1, z1, ceiling]
const ROOMS := {
	"bridge": ["Bridge", -3.7, -3.4, 3.7, 3.3, 2.75],
	"core": ["Sensor core", -6.4, 5.0, -1.2, 10.4, 2.7],
	"quarters": ["Crew quarters", 1.2, 5.0, 6.2, 10.0, 2.5],
	"laser": ["Laser capacitors", 1.2, 11.0, 5.8, 15.4, 3.0],
	"forge": ["Forge", -8.4, 11.4, -1.2, 20.0, 3.6],
	"bay": ["Droid bay", 1.2, 16.4, 7.0, 22.0, 3.0],
	"hold": ["Ore hold", -6.4, 23.2, 6.4, 33.2, 4.8],
	"reactor": ["Reactor", -4.8, 36.4, 4.8, 45.0, 4.8],
}
## The corridor runs aft from the bridge in two lengths, before and after the hold.
const SPINE: Array[Rect2] = [Rect2(-0.9, 3.6, 1.8, 19.3), Rect2(-0.9, 33.5, 1.8, 2.6)]
## id: [x, z, true when the door faces fore and aft]
const DOORS := {
	"bridge": [0.0, 3.45, true], "core": [-1.05, 7.6, false], "quarters": [1.05, 7.4, false],
	"laser": [1.05, 13.2, false], "forge": [-1.05, 16.0, false], "bay": [1.05, 19.0, false],
	"hold": [0.0, 23.05, true], "hold_aft": [0.0, 33.35, true], "reactor": [0.0, 36.25, true],
}
## Places a droid can walk between, and which join up.
const NODES := {
	"chair": Vector2(0, 2.3), "bridge": Vector2(-1.6, 1.9), "d_bridge": Vector2(0, 3.45), "s1": Vector2(0, 7.5), "s2": Vector2(0, 13.2), "s3": Vector2(0, 16.0),
	"s4": Vector2(0, 19.0), "d_hold": Vector2(0, 23.05), "hold_f": Vector2(0, 24.6), "hold_a": Vector2(0, 31.8), "d_hold2": Vector2(0, 33.35),
	"d_reactor": Vector2(0, 36.25), "reactor": Vector2(0, 37.6), "reactor_p": Vector2(-3.3, 38.6), "reactor_s": Vector2(3.3, 38.6),
	"core": Vector2(-2.4, 7.6), "core_w": Vector2(-4.6, 8.4), "core_n": Vector2(-3.8, 6.6), "quarters": Vector2(2.6, 7.4), "quarters_e": Vector2(4.4, 7.8),
	"laser": Vector2(2.4, 13.2), "laser_e": Vector2(3.6, 13.2), "forge": Vector2(-2.6, 16.0), "forge_w": Vector2(-5.2, 16.6), "forge_n": Vector2(-4.0, 14.0), "forge_s": Vector2(-3.2, 18.4),
	"bay": Vector2(2.6, 19.0), "bay_1": Vector2(3.2, 20.6), "bay_2": Vector2(4.6, 20.6), "bay_3": Vector2(6.0, 20.6), "bay_4": Vector2(4.6, 17.9),
	"hold_p": Vector2(-3.6, 27.0), "hold_s": Vector2(3.6, 27.0), "hold_m": Vector2(0, 28.2),
}
const LINKS: Array[Array] = [
	["chair", "bridge"], ["chair", "d_bridge"], ["bridge", "d_bridge"], ["d_bridge", "s1"], ["s1", "s2"], ["s2", "s3"], ["s3", "s4"], ["s4", "d_hold"], ["d_hold", "hold_f"],
	["hold_f", "hold_p"], ["hold_f", "hold_s"], ["hold_f", "hold_m"], ["hold_m", "hold_a"], ["hold_p", "hold_m"], ["hold_s", "hold_m"], ["hold_a", "d_hold2"], ["d_hold2", "d_reactor"],
	["d_reactor", "reactor"], ["reactor", "reactor_p"], ["reactor", "reactor_s"], ["s1", "core"], ["core", "core_w"], ["core", "core_n"], ["core_n", "core_w"], ["s1", "quarters"], ["quarters", "quarters_e"],
	["s2", "laser"], ["laser", "laser_e"], ["s3", "forge"], ["forge", "forge_w"], ["forge", "forge_n"], ["forge", "forge_s"], ["forge_n", "forge_w"], ["s4", "bay"],
	["bay", "bay_1"], ["bay", "bay_2"], ["bay_1", "bay_2"], ["bay_2", "bay_3"], ["bay", "bay_4"],
]
## Where each system is worked on.
const SYSTEM_NODES := {"reactor": "reactor_p", "engines": "reactor_s", "scanner": "core_w", "network": "core_n", "lasers": "laser_e", "tractor": "hold_s", "forge": "forge_w"}


static func room_at(p: Vector2) -> String:
	for id: String in ROOMS:
		var r: Array = ROOMS[id]
		if p.x >= r[1] and p.x <= r[3] and p.y >= r[2] and p.y <= r[4]: return id
	for part in SPINE:
		if part.grow(0.3).has_point(p): return CORRIDOR
	return ""


static func room_name(id: String) -> String:
	return ROOMS[id][0] if ROOMS.has(id) else "Spine corridor"


## Nearest place on the network to a position, preferring one in the same room.
static func nearest(p: Vector2) -> String:
	var room := room_at(p); var best := ""; var score := INF
	for id: String in NODES:
		var at: Vector2 = NODES[id]
		var d := at.distance_to(p) + (0.0 if room_at(at) == room else 50.0)
		if d < score: score = d; best = id
	return best


## Shortest way between two places, as points to walk through. Empty when there is none.
static func route(from: String, to: String) -> PackedVector2Array:
	var cost := {from: 0.0}; var came := {}; var open: Array[String] = [from]
	while not open.is_empty():
		var here: String = open[0]
		for id in open:
			if cost[id] < cost[here]: here = id
		open.erase(here)
		if here == to:
			var path := PackedVector2Array(); var step: String = to
			while true:
				path.append(NODES[step])
				if not came.has(step): break
				step = came[step]
			path.reverse()
			return path
		for link in LINKS:
			var next: String = link[1] if link[0] == here else (link[0] if link[1] == here else "")
			if next == "": continue
			var total: float = cost[here] + (NODES[here] as Vector2).distance_to(NODES[next])
			if total < cost.get(next, INF):
				cost[next] = total; came[next] = here
				if not open.has(next): open.append(next)
	return PackedVector2Array()
