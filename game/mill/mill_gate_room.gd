class_name MillGateRoom
extends Node3D
## The weigh house of the Turnstile as one is in it. Plain so far: every place is where it is going to be, and nothing is yet as it will look.

const WARM := Color(1.0, 0.93, 0.84)
const FAR := 60.0

var game: MillGame
var _built := false
var _here := false
var ring := MillRingRoom.new()
var _leaf: AnimatableBody3D
var _bolt: Node3D


func setup(g: MillGame) -> void: game = g; position = MillGate.AT; ring.setup(g); add_child(ring)


func here() -> bool: return MillGate.within(game.body.position)
func anybody() -> bool: return here() or game.net != null and game.net.mate.here and MillGate.within(game.net.mate.at)


func _box(from: Vector3, to: Vector3, paint: String, on: Node3D = self, solid := true) -> MeshInstance3D:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = (to - from).abs(); m.mesh = b; m.position = (from + to) * 0.5; m.material_override = Hall.paint(paint, false, 0.25, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)
	if solid: MillSolid.box(on, b.size, m.position)
	return m


## A plain slab from one height to another along the room.
func _slope(from: Vector3, to: Vector3) -> void:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); var by := to - from; var long := Vector2(by.y, by.z).length(); b.size = Vector3(by.x, 0.3, long); m.mesh = b; m.material_override = Hall.paint("liner_dark", false, 0.25, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var turn := Vector3(-atan2(by.y, by.z), 0, 0); m.rotation = turn; m.position = (from + to) * 0.5 + Basis.from_euler(turn).y * 0.15; add_child(m); MillSolid.box(self, b.size, m.position, turn)


func _build() -> void:
	_built = true; var h := MillGate.HOUSE; var a := Vector3(h.position.x, 0, h.position.z); var b := h.end; var g := MillGate.GALLERY; var z := MillGate.BARS
	# Floor, roof and walls. The far one is glass above the gallery, from knee height up, and through it one sees the ring.
	_box(a - Vector3(0.3, 0.4, 0.3), Vector3(b.x + 0.3, 0, b.z + 0.3), "deck"); _box(Vector3(a.x, b.y, MillGate.LEVEL_AT), Vector3(b.x, b.y + 0.3, b.z), "liner_dark"); _slope(Vector3(a.x, MillGate.LOW, a.z), Vector3(b.x, b.y, MillGate.LEVEL_AT)); _box(Vector3(a.x - 0.3, 0, a.z), Vector3(a.x, b.y, b.z), "liner"); _box(Vector3(b.x, 0, a.z), Vector3(b.x + 0.3, b.y, b.z), "liner")
	_box(Vector3(a.x, 0, a.z - 0.3), Vector3(-0.9, b.y, a.z), "liner"); _box(Vector3(0.9, 0, a.z - 0.3), Vector3(b.x, b.y, a.z), "liner"); _box(Vector3(-0.9, 2.3, a.z - 0.3), Vector3(0.9, b.y, a.z), "liner")
	# The door has stood open since there was air. Before it a sill, with the wire to the ring's foot at one end of it, and stones on a hook.
	_box(Vector3(0.95, 0, a.z - 0.42), Vector3(2.75, 2.3, a.z - 0.32), "accent"); var sill := MillGate.SILL; _box(sill.position, sill.end, "deck"); _box(Vector3(sill.position.x, -0.25, a.z - 0.3), Vector3(a.x - 0.3, 0, 2.0), "deck")
	var w: Vector3 = MillGate.WIRE[0]; _box(Vector3(w.x - 0.1, 0, w.z - 0.1), w + Vector3(0.1, 0.12, 0.1), "frame"); var h2 := MillGate.HOOK; _box(h2 + Vector3(0.15, -1.3, -0.08), h2 + Vector3(0.31, 0.5, 0.08), "frame"); _box(h2 + Vector3(-0.5, 0.34, -0.05), h2 + Vector3(0.2, 0.42, 0.05), "accent", self, false); for k in 3: _box(h2 + Vector3(-0.44 + k * 0.02, -0.42 - k * 0.36, -0.17), h2 + Vector3(-0.1 + k * 0.02, -0.08 - k * 0.36, 0.17), "liner", self, false)
	# Whoever watched sat here. The slate says who for.
	_box(Vector3(-0.3, g + 0.42, 5.6), Vector3(0.3, g + 0.5, 6.2), "frame"); _box(Vector3(-0.3, g + 0.5, 5.52), Vector3(0.3, g + 1.15, 5.6), "frame"); _box(Vector3(-0.05, g, 5.85), Vector3(0.05, g + 0.42, 5.95), "steel"); _box(Vector3(1.2, g + 0.5, 7.72), Vector3(2.5, g + 1.6, 7.8), "liner_dark", self, false)
	var slate := Label3D.new(); slate.text = "HARROW   41\n" + "\u2002".join(range(9).map(func(_k: int) -> String: return "||||")) + "\n" + "\u2002".join(range(9).map(func(_k: int) -> String: return "||||")) + "\n" + "\u2002".join(range(7).map(func(_k: int) -> String: return "||||")); slate.font_size = 40; slate.pixel_size = 0.0028; slate.position = Vector3(1.85, g + 1.05, 7.71); slate.rotation.y = PI; slate.modulate = Color(0.8, 0.8, 0.76); slate.outline_size = 0; slate.shaded = true; add_child(slate)
	_box(Vector3(a.x, 0, b.z), Vector3(b.x, g + 0.5, b.z + 0.3), "liner"); _box(Vector3(a.x, g + 4.2, b.z), Vector3(b.x, b.y, b.z + 0.3), "liner"); MillSolid.box(self, Vector3(b.x - a.x, 3.7, 0.2), Vector3(0, g + 2.35, b.z + 0.1)); for k in 5: var x := lerpf(a.x, b.x, k / 4.0); _box(Vector3(x - 0.08, g + 0.5, b.z), Vector3(x + 0.08, g + 4.2, b.z + 0.3), "frame", self, false)
	# The gallery, with a low lip and one rail along it.
	_box(Vector3(a.x, MillGate.PEN, z), Vector3(b.x, g, b.z), "deck"); _box(Vector3(a.x, g + 0.85, z), Vector3(b.x, g + 0.91, z + 0.06), "accent"); for k in 8: var x := lerpf(a.x + 0.05, b.x - 0.05, k / 7.0); _box(Vector3(x - 0.03, g, z), Vector3(x + 0.03, g + 0.85, z + 0.06), "frame", self, false)
	# The bars under it: nothing gets between them but light. The gate runs aside along them.
	for k in 71:
		var x := lerpf(a.x + 0.1, b.x - 0.1, k / 70.0); if x > MillGate.GATE.x and x < MillGate.GATE.y: _box(Vector3(x - 0.02, MillGate.GATE_HIGH, z - 0.02), Vector3(x + 0.02, MillGate.PEN, z + 0.02), "steel", self, false)
		else: _box(Vector3(x - 0.02, 0, z - 0.02), Vector3(x + 0.02, MillGate.PEN, z + 0.02), "steel", self, false)
	for y: float in [1.3, MillGate.GATE_HIGH]:
		for r: Array in ([[a.x, b.x]] if y > 1.4 else [[a.x, MillGate.GATE.x], [MillGate.GATE.y, b.x]]): _box(Vector3(r[0], y - 0.04, z - 0.035), Vector3(r[1], y + 0.04, z + 0.035), "frame", self, false)
	for r: Array in [[a.x, MillGate.GATE.x, 0.0], [MillGate.GATE.y, b.x, 0.0], [MillGate.GATE.x, MillGate.GATE.y, MillGate.GATE_HIGH]]: MillSolid.box(self, Vector3(r[1] - r[0], MillGate.PEN - r[2], 0.06), Vector3((r[0] + r[1]) * 0.5, (r[2] + MillGate.PEN) * 0.5, z))
	_leaf = AnimatableBody3D.new(); _leaf.sync_to_physics = false; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(2.0, MillGate.GATE_HIGH, 0.08); c.shape = s; c.position = Vector3(4.0, MillGate.GATE_HIGH * 0.5, z + 0.12); _leaf.add_child(c); add_child(_leaf)
	for k in 11: var x := lerpf(3.03, 4.97, k / 10.0); _box(Vector3(x - 0.02, 0.05, z + 0.10), Vector3(x + 0.02, MillGate.GATE_HIGH, z + 0.14), "accent", _leaf, false)
	for y: float in [0.08, 1.3, 2.52]: _box(Vector3(3.0, y - 0.04, z + 0.09), Vector3(5.0, y + 0.04, z + 0.15), "accent", _leaf, false)
	# What draws its bolt: a red bar on the far wall of the pen, with a rod from it to the gate.
	_box(MillGate.BOLT + Vector3(-0.16, -0.35, 0.08), MillGate.BOLT + Vector3(0.16, 0.35, 0.2), "frame"); _bolt = Node3D.new(); _bolt.position = MillGate.BOLT + Vector3(0, -0.2, 0.05); add_child(_bolt); _box(Vector3(-0.03, 0, -0.05), Vector3(0.03, 0.42, 0.0), "accent", _bolt, false)
	_box(Vector3(MillGate.BOLT.x + 0.16, 1.22, 7.93), Vector3(6.9, 1.27, 7.98), "steel", self, false); _box(Vector3(6.88, 1.22, z), Vector3(6.93, 1.27, 7.98), "steel", self, false)
	# The rack the stones stand on, and the two plates that weigh.
	_box(Vector3(5.5, 0.42, -6.1), Vector3(6.4, 0.5, -1.7), "steel"); for q: float in [-6.0, -3.9, -1.8]: _box(Vector3(5.55, 0, q - 0.04), Vector3(6.35, 0.42, q + 0.04), "frame", self, false)
	for p: Array in MillGate.HOOPS: _box((p[0] as Vector3) * Vector3(1, 0, 1) + Vector3(-1.0, 0.0, -1.0), (p[0] as Vector3) * Vector3(1, 0, 1) + Vector3(1.0, 0.006, 1.0), "steel", self, false)
	_lamps(); _room_falls()


## Where nothing falls, for things: all of it but the house, whose floor pulls.
func _room_falls() -> void:
	for k in 2:
		var a := Area3D.new(); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); var r: AABB = MillGate.SPACE if k == 0 else MillGate.HOUSE; x.size = r.size; c.shape = x; a.add_child(c); a.position = r.get_center(); a.priority = 3 + k; a.gravity_space_override = Area3D.SPACE_OVERRIDE_REPLACE; a.gravity = 9.8 * k; a.gravity_direction = Vector3.DOWN; a.collision_mask = 2 | 8; a.collision_layer = 0; add_child(a)


func _lamps() -> void:
	for q: Array in [[Vector3(0, 11.2, -4.5), 3.4], [Vector3(-4.5, 2.8, 5.0), 1.0], [Vector3(3.0, 2.8, 5.0), 1.0], [Vector3(0, 13.6, 5.0), 2.0]]:
		var l := OmniLight3D.new(); l.position = q[0]; l.light_color = WARM; l.light_energy = q[1]; l.omni_range = 18.0 if q[0].y > 10.0 else 8.0; l.omni_attenuation = 0.8; l.shadow_enabled = true; l.light_specular = 0.4; add_child(l)
		var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(1.6, 0.05, 0.16); m.mesh = b; m.material_override = Hall.lamp("lamp", true); m.position = q[0] + Vector3(0, 0.15, 0); add_child(m)


# --- as it is lived in ------------------------------------------------------------------------------

func step(_dt: float) -> void:
	if not _built and anybody(): _build(); ring.build()
	ring.step(_dt)
	if _built and not here() and game.body.position.distance_to(MillGate.AT) < MillGate.STRAYS: game.wake_at(MillGate.WAKES, "Your line wound you back.")
	if not anybody(): return
	if not game.follows(): for id: int in game.sim.items: if not game.things.has(id) and MillGate.within(game.sim.items[id].at) and game.sim.items[id].where == "world": game._embody(id)
	_leaf.position.x = -2.1 * smoothstep(0.0, 1.0, game.sim.gate.open)


## What there is to do by hand here just now: what it is, where, and how near one has to look.
func offers() -> Array: return [["bolt", position + MillGate.BOLT, 0.34], ["hook", position + MillGate.HOOK + Vector3(-0.27, -0.6, 0), 0.5]] + ring.offers() if _built else []


func hears(e: Dictionary) -> void:
	match e.what:
		"unstrap": game.air.at("groan3", position + MillRing.CLAMP, 0.9, 0.7, 60.0)
		"hook": game.air.at("clank1", position + MillGate.HOOK, 0.5, 0.9, 12.0)
		"bolt": game.air.at("breaker", position + MillGate.BOLT, 0.8, 0.8, 24.0); game.air.at("groan1" if e.on else "groan2", position + Vector3(4, 1.3, MillGate.BARS), 0.7, 0.8, 40.0)


func show_as(dt: float) -> void:
	var now := here(); if now != _here: _here = now; get_viewport().positional_shadow_atlas_16_bits = not now
	visible = _built and anybody(); ring.show_as(dt); if visible: _bolt.rotation.x = lerp_angle(_bolt.rotation.x, -0.9 if game.sim.gate.drawn else 0.0, 1.0 - exp(-dt * 8.0))
