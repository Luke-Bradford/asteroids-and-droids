class_name MillCabin
extends Node3D
## The mill operator's cabin hangs across the starboard walk. It has a door at either end, on hinges, so the walk goes through it. Somebody sat
## in there for nine days: one boot and a breathing set are what is left of that, and a log. The set belongs on the third hook of the landing's board.
## What stands in it is tools/blender/watch.py's, and its space is that script's: x along the glass, z from the ship's side to the glass.

## The flags that say a door is open, and where its hinge is, in the cabin's own space. It swings out, over the walk, against the ship's side.
const DOORS: Array[String] = ["cab_near", "cab_far"]
## And the lamp over the log, which is switched as they are.
const LAMP := "cab_lamp"
const HELD: Array[String] = ["cab_near", "cab_far", LAMP]
const BREATHER := "Breather"
const BOOT := "JunkBootRight"
## The hook nobody had hung anything on, and how near to it is near enough.
const HOOK := Vector3(-19.98, 9.18, 2.8)
const HANGS := 1.7
const WIDE := 1.39
const TALL := 2.39
const OPENS := 1.72
const SWINGS := 1.1
const SEAL := 0.022

const AT := Vector3(18.4, 8.0, 38.0)
## The log, by its spine: x to the right of whoever reads, y up the page, z out of it. And the lamp over it, and the middle of a door's pane from its hinge.
const BOOK := Transform3D(Basis(Vector3(-0.99756, 0, 0.06976), Vector3(0.06738, 0.25882, 0.96357), Vector3(-0.01805, 0.96593, -0.25819)), Vector3(0.24, 0.998, 2.742))
const LAMP_AT := Vector3(0.24, 1.492, 3.010)
const PANE := Vector3(0.10, 1.58, 0.72)
const TURNS := 0.6
## How far the leaf that turns lies over the page beneath it: neither is quite flat. What is written is drawn as paint, which hides nothing by itself, so
## the leaf is told to come last as well.
const OVER := Vector3(0, 0, 0.0022)
## Its two dark plates: where, which way they lean, and how high a line on them is.
const PLATES: Array[Vector3] = [Vector3(-1.560, 1.0165, 3.0564), Vector3(-0.860, 1.0165, 3.0564)]
const LEANS := -64.5
const LINE := 0.0300
## What one bumps into: how big, and where.
const STANDS: Array = [[Vector3(5.24, 0.765, 0.69), Transform3D(Basis.IDENTITY, Vector3(0, 0.5525, 2.905))], [Vector3(5.24, 0.10, 0.345), Transform3D(Basis(Vector3.RIGHT, -0.4454), Vector3(0, 0.964, 3.081))],
	[Vector3(2.20, 0.90, 0.45), Transform3D(Basis.IDENTITY, Vector3(-1.74, 0.62, 0.325))],
	[Vector3(0.62, 0.51, 0.50), Transform3D(Basis(Vector3.UP, -0.6632), Vector3(1.16, 0.425, 1.98))], [Vector3(0.50, 0.86, 0.12), Transform3D(Basis(Vector3.UP, -0.6632) * Basis(Vector3.RIGHT, -0.5934), Vector3(1.468, 0.965, 1.586))]]
## What is in it that answers a hand and does nothing else, in its own space: the middle of each, how far it reaches, the words, and its sound if it has one.
const SAYS: Array = [
	[Vector3(-1.535, 1.73, 0.12), Vector3(0.25, 0.36, 0.14), "Forty-one names, and please. It was seen."],
	[Vector3(-2.500, 1.85, 0.12), Vector3(0.18, 0.26, 0.14), "Who had the watch. The same letter, nine times."],
	[Vector3(-2.110, 1.54, 0.12), Vector3(0.21, 0.19, 0.14), "When the hauler goes by. Three of the times are underlined, and there is a ring round the crane."],
	[Vector3(-2.085, 1.92, 0.12), Vector3(0.21, 0.18, 0.14), "This hall, in pencil. What is hatched is wherever nothing ever comes."],
	[Vector3(-1.035, 1.88, 0.12), Vector3(0.25, 0.18, 0.14), "H-4, waving. Whoever drew it was small."],
	[Vector3(-1.060, 1.12, 0.33), Vector3(0.20, 0.16, 0.24), "Nine tins, washed.", "cup"],
	[Vector3(-1.740, 0.60, 0.40), Vector3(1.12, 0.47, 0.30), "Bedding, papers, and two spoons out of three."],
	[Vector3(1.700, 1.02, 3.02), Vector3(0.19, 0.16, 0.24), "Pulled down, nine days before the end. It only ever asked."],
	[Vector3(0.960, 1.02, 3.02), Vector3(0.24, 0.16, 0.24), "More, or less. They only ask."],
	[Vector3(-0.312, 1.02, 3.02), Vector3(0.18, 0.16, 0.24), "The last answer. Nobody was here to tear it off."],
	[Vector3(-0.483, 1.98, 3.28), Vector3(0.11, 0.13, 0.14), "A hand, held up to the glass."],
	[Vector3(-0.480, 0.96, 2.72), Vector3(0.16, 0.16, 0.15), "Empty, and its lid beside it."],
	[Vector3(1.350, 0.95, 1.70), Vector3(0.55, 0.60, 0.60), "Somebody slept in this, and got up. It was turned to the glass."],
]

var game: MillGame
## How far the log's leaf is over: 0 is how it was left.
var turned := 0.0
var _turns_to := 0.0
var _times := 0
var _over: MeshInstance3D
var _back: MeshInstance3D
var _plates: Array[Label3D] = []
var _glow: OmniLight3D
var _slow := 0.0
var _leaves: Array[Node3D] = []
var _solid: Array[CollisionShape3D] = []
var _open := [0.0, 0.0]


static func room() -> Transform3D: return Transform3D(Basis(Vector3.UP, -PI / 2), AT)
static func hinge(k: int) -> Transform3D:
	var s := -1.0 if k == 0 else 1.0; return room() * Transform3D(Basis.IDENTITY, Vector3(s * 3.0, MillHall.CAB_LOW, MillHall.CAB_FROM))
## Where one takes hold of it: the side away from the hinge, on both faces.
static func grip(k: int, turned := 0.0) -> Vector3: return hinge(k) * (Basis(Vector3.UP, (1.0 if k == 1 else -1.0) * turned * OPENS) * Vector3(0, 0.92, WIDE - 0.10))


func setup(g: MillGame) -> void:
	game = g
	for k in 2:
		var h := AnimatableBody3D.new(); h.sync_to_physics = false; h.collision_mask = 0; add_child(h); h.transform = hinge(k); _leaves.append(h)
		var m := game.view.hall.put(MillHall.CAB_DOORS[k], Vector3.ZERO, 0, true); m.reparent(h, false); m.transform = Transform3D.IDENTITY
		var pane := game.view.hall.put("WatchDoorPane", Vector3.ZERO, 0, true); pane.reparent(h, false); pane.transform = Transform3D(Basis.IDENTITY if k == 0 else Basis(Vector3.UP, PI), PANE * Vector3(1.0 if k == 0 else -1.0, 1, 1))
		var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(0.14, TALL, WIDE); c.shape = b; c.position = Vector3(0, TALL * 0.5, WIDE * 0.5); h.add_child(c); _solid.append(c)
		_edge(h, 0.10, SEAL, true); var round_ := Node3D.new(); add_child(round_); round_.transform = hinge(k); _edge(round_, 0.16, SEAL, false)
		for face: float in [-1.0, 1.0]: _handle(h, face)
		_open[k] = 1.0 if game.sim.flags.has(DOORS[k]) else 0.0; _stands(k)
	_desk()


## The log, with the one leaf of it that turns, as it lies to either side; and what is written on the two plates.
func _desk() -> void:
	var lies := Node3D.new(); add_child(lies); lies.transform = room() * BOOK; var got: Array[MeshInstance3D] = []
	for n: String in ["WatchBook", "WatchLeafOver", "WatchLeafBack"]: var m := game.view.hall.put(n, Vector3.ZERO, 0, true); m.reparent(lies, false); m.transform = Transform3D(Basis.IDENTITY, Vector3.ZERO if got.is_empty() else OVER); m.layers = MillHall.OVER; m.sorting_offset = 0.0 if got.is_empty() else 0.3; got.append(m)
	_over = got[1]; _back = got[2]; _back.visible = false
	for p in PLATES:
		var l := Label3D.new(); l.font = MillHud.BOLD; l.font_size = 64; l.pixel_size = LINE / 64.0; l.outline_size = 0; l.shaded = false; l.double_sided = false; l.line_spacing = 8; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; l.offset.x = l.font.get_string_size("0".repeat(ROW), HORIZONTAL_ALIGNMENT_LEFT, -1, l.font_size).x * -0.5; l.visible = false
		add_child(l); l.transform = room() * Transform3D(Basis(Vector3.UP, PI) * Basis(Vector3.RIGHT, deg_to_rad(LEANS)), p); _plates.append(l)
	_glow = OmniLight3D.new(); _glow.light_color = Color(0.55, 0.85, 1.0); _glow.light_energy = 0.16; _glow.omni_range = 1.5; _glow.light_specular = 0.0; _glow.visible = false; add_child(_glow); _glow.position = room() * Vector3(-1.21, 1.22, 2.92)


## Rubber round the leaf, and round the hole it shuts.
func _edge(on: Node3D, deep: float, thick: float, leaf: bool) -> void:
	var out := -thick if leaf else thick; var rubber := StandardMaterial3D.new(); rubber.albedo_color = Color(0.030, 0.030, 0.032); rubber.roughness = 0.82
	for e: Array in [[Vector3(0, TALL * 0.5, -out * 0.5), Vector3(deep, TALL + absf(out), thick)], [Vector3(0, TALL * 0.5, WIDE + out * 0.5), Vector3(deep, TALL + absf(out), thick)], [Vector3(0, -out * 0.5, WIDE * 0.5), Vector3(deep, thick, WIDE)], [Vector3(0, TALL + out * 0.5, WIDE * 0.5), Vector3(deep, thick, WIDE)]]:
		var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = e[1]; b.material = rubber; m.mesh = b; m.position = e[0]; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)


## A bar on two feet, upright, painted red once: hands have had most of it off in the middle.
func _handle(on: Node3D, face: float) -> void:
	var red := StandardMaterial3D.new(); red.albedo_color = Color(0.30, 0.050, 0.035); red.roughness = 0.55; var bare := StandardMaterial3D.new(); bare.albedo_color = Color(0.36, 0.35, 0.34); bare.metallic = 0.9; bare.roughness = 0.38
	for p: Array in [[Vector3(0.085, 0.92, WIDE - 0.10), 0.34, 0.011, red, false], [Vector3(0.085, 0.92, WIDE - 0.10), 0.13, 0.0116, bare, false], [Vector3(0.045, 0.76, WIDE - 0.10), 0.085, 0.010, red, true], [Vector3(0.045, 1.08, WIDE - 0.10), 0.085, 0.010, red, true]]:
		var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.height = p[1]; c.top_radius = p[2]; c.bottom_radius = p[2]; c.radial_segments = 14; c.rings = 1; c.material = p[3]; m.mesh = c; m.position = (p[0] as Vector3) * Vector3(face, 1, 1); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if p[4]: m.rotation.z = PI / 2
		on.add_child(m)


func _stands(k: int) -> void: _leaves[k].transform = hinge(k) * Transform3D(Basis(Vector3.UP, (1.0 if k == 1 else -1.0) * smoothstep(0.0, 1.0, _open[k]) * OPENS), Vector3.ZERO)


## Each door, by what it does, where one takes hold of it and how wide of that one may look; and the lamp, and the log. A door is taken hold of
## wherever on it an eye at `p` that looks along `d` meets it, and not only by its bar.
func offers(p: Vector3, d: Vector3) -> Array:
	var all := [["cab", room() * LAMP_AT, 0.17, 2], ["log", room() * BOOK.origin, 0.27, -1]]
	for k in 2: var on: Variant = _meets(k, p, d); all.append(["cab", on if on != null else grip(k, _open[k]), 0.42, k])
	return all


func _meets(k: int, p: Vector3, d: Vector3) -> Variant:
	var to := _leaves[k].global_transform.affine_inverse(); var from := to * p; var way := to.basis * d; if absf(way.x) < 0.01 or from.x / way.x > 0.0: return null
	var at := from - way * (from.x / way.x); return _leaves[k].global_transform * at if at.y > 0.0 and at.y < TALL and at.z > 0.0 and at.z < WIDE else null


func word(k: int) -> String:
	if k == 2: return "Out" if burns() else "Light"
	return "Shut" if game.sim.flags.has(DOORS[k]) else "Open"
## Does the lamp over the log burn?
func burns() -> bool: return game.sim.flags.has(LAMP) and game.sim.live("hall")
func tried(k: int) -> void:
	if k != 2: return
	game.air.at("click", room() * LAMP_AT, 0.5, 1.5, 6.0); if not game.sim.live("hall"): game.hud.tell("No current comes to the hall yet.")


## The leaf goes over, or back. Whoever does it the first time is told whose book it is, and the second time what was made of it.
func turn() -> void:
	_turns_to = 1.0 - _turns_to; game.air.at("grit1", room() * BOOK.origin, 0.22, 2.3, 5.0); _times += 1; var fed: bool = game.sim.flags.has("fed")
	if _times == 1: game.hud.tell("Nine days, one hand. " + ("I marked every page seen." if fed else "Every page is marked seen."))
	elif _times == 2: game.hud.tell("I wrote diligent, four times. I had not read it." if fed else "All well, it says, nine times.")


## What something in here answers to a hand put to it at `p`: [words, sound], or nothing.
func says(p: Vector3) -> Array:
	var at := room().affine_inverse() * p; if not MillHall.CAB_ROOM.grow(0.1).has_point(at): return []
	for c in PLATES: if absf(at.x - c.x) < 0.34 and at.z > 2.80 and at.y > 0.90 and at.y < 1.2: return ["Dark glass. No current comes to the hall yet." if not game.sim.live("hall") else "Nine point four, and holding. Somebody used to write that down." if game.sim.spin > 0.98 else "It says what the window says.", ""]
	for e: Array in SAYS: var off := (at - (e[0] as Vector3)).abs(); if off.x < e[1].x and off.y < e[1].y and off.z < e[1].z: return [e[2], e[3] if e.size() > 3 else ""]
	return []


## How many letters to a line, and what each plate has to say: what the mill does, and what there is besides.
const ROW := 22
const FULL := 9.4 ## turns a minute: three quarters of where its load would go right round with it
const LOAD := 31
static func _row(name: String, what: String) -> String: return name + what.lpad(ROW - name.length()) + "\n"
func _mill() -> String:
	var s := game.sim; var way := "WRONG WAY" if s.spin < -0.02 else "AT SPEED" if s.spin > 0.98 else "TURNING" if s.spin > 0.02 else "STANDING"
	return _row("MILL 1", way) + _row("TURNS", "%.1f" % (absf(s.spin) * FULL)) + _row("LOAD", "%d %%" % LOAD) + _row("BEARING", "66 K" if s.cool() else "WARM") + _row("DRAWN", "%.0f kW" % (s.draws("drive") * s.pace("drive")))
func _rest() -> String:
	var s := game.sim; var cuts := "OFF" if not s.working("lance") else "FULL" if s.intake.resting else "CUTTING"
	return _row("LANCE", cuts) + _row("INTAKE", "%.0f %%" % (s.intake.pull(s) * 100.0) if s.working("intake") else "OFF") + _row("WHEELS", "%d MJ" % floori(s.wheels.kilojoules() / 1000.0)) + _row("CABIN LOG", "") + _row("LAST SEEN", "36,891 DAYS")


func show_as(dt: float) -> void:
	_read(dt)
	for k in 2:
		var to := 1.0 if game.sim.flags.has(DOORS[k]) else 0.0; if _open[k] == to: continue
		if _open[k] in [0.0, 1.0]: game.air.at("clank2", grip(k, _open[k]), 0.5, 1.25, 14.0); game.air.at("groan2", hinge(k).origin, 0.12, 2.4, 12.0)
		_open[k] = move_toward(_open[k], to, dt / SWINGS); _stands(k); _solid[k].disabled = _open[k] not in [0.0, 1.0]
		if _open[k] == 0.0: game.air.at("clank1", grip(k), 0.6, 0.9, 18.0)
	if game.follows(): return
	for f in game.folk(): if Rect2(15.1, 34.9, 3.2, 6.2).has_point(Vector2(f.at.x, f.at.z)) and f.at.y > 7.5 and f.at.y < 10.5: game.sim.flags.cab_in = true
	_hang()


## The leaf on its way over, and the plates.
func _read(dt: float) -> void:
	if turned != _turns_to:
		turned = move_toward(turned, _turns_to, dt / TURNS); var a := smoothstep(0.0, 1.0, turned) * PI; _over.visible = a < PI / 2; _back.visible = not _over.visible
		_over.basis = Basis(Vector3.UP, a); _back.basis = Basis(Vector3.UP, a - PI)
	game.view._switch(game.view.hall, LAMP, burns()); var on: bool = game.sim.live("hall")
	_slow -= dt; if _slow > 0.0: return
	_slow = 0.25; _glow.visible = on
	for k in 2:
		var l := _plates[k]; l.visible = on; if not on: continue
		l.text = _mill() if k == 0 else _rest(); l.modulate = (Color(1.0, 0.62, 0.2) if k == 0 and (game.sim.spin < -0.02 or not game.sim.cool()) else Color(0.6, 0.92, 1.0)) * 1.2


## Let go of before the hook it came from, by somebody who looks at that hook, it hangs there again.
func _hang() -> void:
	var looks := game.folk().any(func(f: Dictionary) -> bool: var to: Vector3 = HOOK + Vector3(0, 0.3, 0) - f.eye.origin; return to.length() < 2.6 and to.normalized().dot(-f.eye.basis.z) > 0.9)
	for id: int in game.things:
		var t: MillItem = game.things[id]; if t.kind != BREATHER or t.carried or t.freeze or not t.visible or game.sim.items[id].where != "world": continue
		if (t.position - HOOK).length() < (HANGS if looks and t.linear_velocity.length() < 2.0 else 0.4): t.stand(Transform3D(Basis(Vector3.UP, PI / 2), HOOK)); game.sim.flags.sets = true; game.air.at("clank3", HOOK, 0.4, 1.5, 10.0)
