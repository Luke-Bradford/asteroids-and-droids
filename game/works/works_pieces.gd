class_name WorksPieces
extends RefCounted
## What wreckage is made of. Everything that can be salvaged or cleared is an assembly of
## real pieces, each held by something particular: bolts to undo, welds to burn through,
## clips to tear free, cracks to work open. Whatever lies on top comes off first.

## What a piece is once it is in the hand. "raw" is what a bench gets by grinding it up;
## "as" is the part it still is, if it turns out to be sound.
const ITEMS := {
	"panel": {"name": "Hull panel", "raw": {"metal": 2}, "as": "plate"},
	"strut": {"name": "Frame section", "raw": {"metal": 3}},
	"pipe": {"name": "Pipe section", "raw": {"metal": 2}, "as": "pipe"},
	"loom": {"name": "Cable loom", "raw": {"wire": 3}},
	"unit": {"name": "Circuit unit", "raw": {"metal": 1, "wire": 1, "chips": 2}, "as": "board"},
	"motor": {"name": "Drive motor", "raw": {"metal": 2, "wire": 3}, "as": "coil"},
	"sensor": {"name": "Sensor head", "raw": {"wire": 1, "chips": 2}, "as": "sensor"},
	"stack": {"name": "Cell stack", "raw": {"metal": 3, "chips": 1}, "as": "cell"},
	"fins": {"name": "Cooling fins", "raw": {"metal": 2, "wire": 2}},
	"valve": {"name": "Valve", "raw": {"metal": 2}},
	"ore": {"name": "Lump of ore", "raw": {"metal": 1}},
}
const FIXINGS := {
	"bolt": {"name": "bolt", "seconds": 0.45, "charge": 0.0, "act": "Hold E  undo the bolt"},
	"weld": {"name": "weld", "seconds": 0.15, "charge": 0.12, "act": "Hold E  burn along the weld"},
	"clip": {"name": "clip", "seconds": 1.0, "charge": 0.0, "act": "Hold E and pull back  tear it free"},
	"crack": {"name": "crack", "seconds": 0.5, "charge": 0.4, "act": "Hold E  work the crack open"},
}

## [look, item, where, turned (yaw, pitch, roll), size, fixing, lying on it, heavy]
const MODELS := {
	"actuator": [["loom", "loom", Vector3(-0.05, 0.50, 0.16), Vector3(0, 0, 6), Vector3(0.62, 0.09, 0.12), "clips", []], ["motor", "motor", Vector3(-0.14, 0.27, 0), Vector3(0, 0, -6), Vector3(0.74, 0.30, 0.30), "ends", [0]], ["casing", "strut", Vector3(0.36, 0.28, 0), Vector3(8, 0, 10), Vector3(0.24, 0.50, 0.38), "seam", [1]]],
	"rack": [["loom", "loom", Vector3(0.12, 0.62, 0.29), Vector3(0, 0, 84), Vector3(0.8, 0.07, 0.10), "clips", []], ["unit", "unit", Vector3(0, 0.90, 0), Vector3(), Vector3(0.50, 0.19, 0.42), "face", [0]], ["unit", "unit", Vector3(0, 0.66, 0.05), Vector3(), Vector3(0.50, 0.19, 0.42), "face", [0]], ["unit", "unit", Vector3(0, 0.42, 0), Vector3(), Vector3(0.50, 0.19, 0.42), "face", [0]], ["cage", "strut", Vector3(0, 0.56, 0), Vector3(), Vector3(0.58, 1.12, 0.46), "seam", [1, 2, 3]]],
	"fuel_cell": [["panel", "panel", Vector3(0, 0.86, 0), Vector3(20, 0, 0), Vector3(0.44, 0.05, 0.44), "corners", []], ["stack", "stack", Vector3(0, 0.43, 0), Vector3(), Vector3(0.52, 0.80, 0.52), "seam", [0]]],
	"pod": [["panel", "panel", Vector3(0.05, 0.90, 0), Vector3(4, 5, 0), Vector3(1.0, 0.06, 0.78), "corners", []], ["panel", "panel", Vector3(0, 0.46, 0.40), Vector3(0, 90, 0), Vector3(0.92, 0.05, 0.72), "corners", [0]], ["unit", "unit", Vector3(-0.18, 0.25, 0), Vector3(12, 0, 0), Vector3(0.40, 0.22, 0.36), "", [0, 1]], ["casing", "strut", Vector3(0, 0.42, -0.14), Vector3(), Vector3(1.0, 0.78, 0.40), "seam", [2]]],
	"exchanger": [["pipe", "pipe", Vector3(0, 0.74, 0), Vector3(), Vector3(1.0, 0.12, 0.12), "ends", []], ["pipe", "pipe", Vector3(0.06, 0.12, 0.22), Vector3(), Vector3(0.92, 0.12, 0.12), "ends", []], ["fins", "fins", Vector3(-0.23, 0.42, 0), Vector3(), Vector3(0.44, 0.56, 0.36), "clips", [0, 1]], ["fins", "fins", Vector3(0.23, 0.42, 0), Vector3(), Vector3(0.44, 0.56, 0.36), "clips", [0, 1]]],
	"sensor": [["sensor", "sensor", Vector3(0, 0.24, 0), Vector3(20, 0, 0), Vector3(0.36, 0.34, 0.36), "corners", []], ["loom", "loom", Vector3(-0.12, 0.05, -0.18), Vector3(40, 0, 0), Vector3(0.42, 0.08, 0.1), "", [0]]],
	"valve": [["valve", "valve", Vector3(0, 0.30, 0), Vector3(), Vector3(0.34, 0.40, 0.30), "ends", []], ["pipe", "pipe", Vector3(0, 0.12, 0), Vector3(), Vector3(0.62, 0.15, 0.15), "seam", [0]]],
	"husk": [["panel", "panel", Vector3(-0.04, 0.42, 0.04), Vector3(18, 0, 10), Vector3(0.40, 0.04, 0.50), "corners", []], ["unit", "unit", Vector3(-0.02, 0.31, 0.04), Vector3(18, 0, 10), Vector3(0.28, 0.14, 0.34), "clips", [0]], ["motor", "motor", Vector3(0.44, 0.12, -0.18), Vector3(-30, 0, 0), Vector3(0.42, 0.12, 0.12), "ends", []], ["motor", "motor", Vector3(-0.42, 0.12, 0.32), Vector3(-40, 0, 0), Vector3(0.42, 0.12, 0.12), "ends", []], ["sensor", "sensor", Vector3(0.08, 0.16, -0.52), Vector3(30, 0, 0), Vector3(0.28, 0.22, 0.22), "clips", []], ["casing", "strut", Vector3(0, 0.15, 0.02), Vector3(18, 0, 10), Vector3(0.44, 0.22, 0.62), "seam", [1]]],
	"plating": [["panel", "panel", Vector3(0.06, 0.29, 0.0), Vector3(24, 3, 0), Vector3(0.80, 0.04, 0.56), "", []], ["panel", "panel", Vector3(-0.05, 0.20, 0.04), Vector3(-9, 0, 3), Vector3(0.80, 0.04, 0.56), "", [0]], ["panel", "panel", Vector3(0, 0.08, 0), Vector3(5, 0, 0), Vector3(0.84, 0.05, 0.62), "corners", [1]]],
	"loom": [["loom", "loom", Vector3(0, 0.30, 0.02), Vector3(8, 0, 4), Vector3(0.82, 0.14, 0.24), "clips", []], ["loom", "loom", Vector3(-0.03, 0.12, 0.12), Vector3(-12, 0, 0), Vector3(0.86, 0.16, 0.22), "clips", [0]], ["loom", "loom", Vector3(0.04, 0.12, -0.14), Vector3(10, 0, 0), Vector3(0.80, 0.16, 0.22), "clips", [0]]],
	"console": [["sensor", "sensor", Vector3(0.01, 0.84, 0.04), Vector3(0, -62, 0), Vector3(0.66, 0.10, 0.40), "ends", []], ["panel", "panel", Vector3(0, 0.36, 0.21), Vector3(0, 90, 0), Vector3(0.56, 0.04, 0.62), "corners", []], ["unit", "unit", Vector3(-0.02, 0.48, 0.02), Vector3(), Vector3(0.44, 0.18, 0.30), "face", [1]], ["loom", "loom", Vector3(0, 0.20, 0.04), Vector3(), Vector3(0.44, 0.12, 0.20), "clips", [1]], ["casing", "strut", Vector3(0, 0.36, -0.08), Vector3(), Vector3(0.62, 0.72, 0.36), "seam", [0, 2, 3]]],
	# What stands in the way. The grille faces the lane; the rest can be met from either side.
	"grille": [["grating", "panel", Vector3(0.42, 0.55, 0), Vector3(0, 0, 90), Vector3(1.08, 0.05, 1.04), "corners", []]],
	"debris": [
		["panel", "panel", Vector3(-0.92, 0.95, 0.35), Vector3(10, 0, 62), Vector3(1.10, 0.05, 0.80), "", []], ["loom", "loom", Vector3(-0.78, 1.50, -0.60), Vector3(80, 20, 0), Vector3(1.10, 0.14, 0.22), "clips", []], ["pipe", "pipe", Vector3(-0.70, 0.62, -0.50), Vector3(70, 0, 24), Vector3(1.5, 0.14, 0.14), "seam", [0]],
		["panel", "panel", Vector3(-0.55, 0.35, 0.70), Vector3(-20, 0, 30), Vector3(1.05, 0.05, 0.90), "corners", [0]], ["casing", "unit", Vector3(-0.35, 0.30, -0.80), Vector3(24, 0, 0), Vector3(0.70, 0.56, 0.60), "face", [2]],
		["beam", "strut", Vector3(0.05, 1.12, 0.05), Vector3(86, 0, 21), Vector3(2.7, 0.28, 0.24), "seam", [1, 3], true], ["beam", "strut", Vector3(0.15, 0.62, 0.10), Vector3(98, 0, -14), Vector3(2.6, 0.28, 0.24), "seam", [4, 5], true],
		["panel", "panel", Vector3(0.62, 1.05, -0.55), Vector3(-14, 0, -58), Vector3(1.10, 0.05, 0.90), "corners", [5]], ["fins", "fins", Vector3(0.60, 0.35, 0.65), Vector3(15, 0, 0), Vector3(0.80, 0.60, 0.50), "clips", [6]], ["panel", "panel", Vector3(0.70, 0.18, -0.55), Vector3(33, 0, -8), Vector3(1.0, 0.06, 0.8), "", [7]]],
	"jam": [
		["rock", "ore", Vector3(0.0, 1.35, 0.35), Vector3(20, 10, 0), Vector3(1.0, 0.75, 0.9), "cracks", []], ["rock", "ore", Vector3(0.65, 1.45, -0.45), Vector3(80, 0, 15), Vector3(1.1, 0.8, 1.0), "cracks", []], ["rock", "ore", Vector3(-0.35, 0.60, 0.70), Vector3(140, 0, 0), Vector3(1.0, 1.0, 1.0), "cracks", [0]], ["rock", "ore", Vector3(-0.15, 0.55, -0.70), Vector3(50, 0, 10), Vector3(1.1, 1.0, 1.1), "cracks", [0, 1]],
		["rock", "ore", Vector3(1.10, 0.70, 0.75), Vector3(200, 0, 0), Vector3(1.2, 1.2, 1.1), "cracks", [0]], ["rock", "ore", Vector3(1.30, 0.65, -0.60), Vector3(290, 0, 0), Vector3(1.2, 1.2, 1.2), "cracks", [1]]],
}
const ALIAS := {"rack_b": "rack", "actuator_b": "actuator", "sensor_b": "sensor"}
const BLOCKS: Array[String] = ["grille", "debris", "jam"]

static var _made := {}


## The pieces of a model: look, item, at (a transform in the model's space), size, on, heavy,
## and holds, each {kind, at, out}: a fixing, where it is, and the way it faces.
static func of(model: String) -> Array:
	model = ALIAS.get(model, model)
	if _made.has(model): return _made[model]
	var out: Array = []; var middle := Vector3.ZERO
	for d: Array in MODELS[model]: middle += d[2] / float(MODELS[model].size())
	# What stands in the way is worked from the side a droid arrives at.
	if BLOCKS.has(model): middle = Vector3(4, 0.4, 0)
	for d: Array in MODELS[model]:
		var turn: Vector3 = d[3]; var at := Transform3D(Basis.from_euler(Vector3(deg_to_rad(turn.y), deg_to_rad(turn.x), deg_to_rad(turn.z))), d[2])
		out.append({"look": d[0], "item": d[1], "at": at, "size": d[4], "on": d[6], "heavy": d.size() > 7, "holds": _fixings(d[5], at, d[4], middle)})
	_made[model] = out; return out


static func _fixings(how: String, at: Transform3D, size: Vector3, middle: Vector3) -> Array:
	var out: Array = []; var flat := size.min_axis_index(); var long := size.max_axis_index()
	if how in ["", "face"]: flat = Vector3.AXIS_Z
	if long == flat: long = (flat + 1) % 3
	var side := 3 - flat - long; var n := Vector3.ZERO; n[flat] = 1.0
	# Fixings are on the side that can be got at: outward from the heap, and never beneath it.
	var facing := at.basis * n
	if how != "face" and facing.dot((at.origin - middle) + Vector3(0, 0.6, 0.12)) < 0.0: n = -n
	var put := func(kind: String, a: float, b: float) -> void:
		var p := n * size[flat] * 0.5; p[long] = a * size[long]; p[side] = b * size[side]; out.append({"kind": kind, "at": at * p, "out": (at.basis * n).normalized()})
	match how:
		"corners": for a: float in [-0.42, 0.42]: for b: float in [-0.40, 0.40]: put.call("bolt", a, b)
		"ends": for a: float in [-0.43, 0.43]: put.call("bolt", a, 0.0)
		"face": for a: float in [-0.44, 0.44]: put.call("bolt", a, 0.0)
		"clips": for a: float in [-0.40, 0.40]: put.call("clip", a, 0.0)
		"seam":
			var many := clampi(int(size[long] / 0.075), 5, 12)
			for k in many: put.call("weld", lerpf(-0.44, 0.44, k / float(many - 1)) if size[long] < 1.2 else lerpf(-0.18, 0.18, k / float(many - 1)), -0.42)
		"cracks": for k in 4: put.call("crack", -0.3 + k * 0.2, 0.16 * (1.0 if k % 2 else -1.0))
	return out


## Whether a piece is still sound enough to use as it is. Fixed for good when the ship died.
static func sound(k: int, p: int, item: String) -> bool: return ITEMS[item].has("as") and (k * 7919 + p * 10473 + 31) % 100 < 24


## What a bench gets from everything in a model.
static func yields(model: String) -> Dictionary:
	var out := {"metal": 0, "wire": 0, "chips": 0}
	for d: Dictionary in of(model):
		for r: String in ITEMS[d.item].raw: out[r] += ITEMS[d.item].raw[r]
	return out
