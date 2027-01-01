class_name MillGateRoom
extends Node3D
## The weigh house of the Turnstile as one is in it: what is felt of it, what is worked by hand there, and the balance under its floor.

## What is seen of it has skins of its own: tools/blender/weigh_house.py.
const ROOM := "weigh_house"
## From how far off its lamps are worth having.
const FAR := 60.0
## The reed leans this far, and that is for so many kilos more on the one pan than on the other.
const LEANS := 0.085
const MOST := 180.0
## Whatever is on this layer stops no light of the lamps in here.
const SHUTS := 1 << 18
## And on this one the sun shines on nothing. It comes in at the door, on the floor; these stand so close before the outside that its shadow, which is
## out by some centimetres, would let it through on their edges.
const UNSUNNED := 1 << 19
const INNER: Array[String] = ["HouseWall", "HouseBay", "HouseTops", "HouseOver", "HouseRoof", "HouseCrown", "HouseFront", "HousePenTop", "HousePortal", "HouseWindow"]

var game: MillGame
var _built := false
var _here := false
var ring := MillRingRoom.new()
var _leaf: AnimatableBody3D
var _bolt: Node3D
var _reed: Node3D
var _swing := 0.0
var _fit: Fitted
var _lit := Node3D.new()


func setup(g: MillGame) -> void: game = g; position = MillGate.AT; ring.setup(g); add_child(ring); add_child(_lit)


func here() -> bool: return MillGate.within(game.body.position)
func anybody() -> bool: return here() or game.net != null and game.net.mate.here and MillGate.within(game.net.mate.at)


## What of it is felt, and nothing else: how it looks is tools/blender/weigh_house.py's.
func _box(from: Vector3, to: Vector3, on: Node3D = self) -> void: MillSolid.box(on, (to - from).abs(), (from + to) * 0.5)


## A plain slab from one height to another along the room.
func _slope(from: Vector3, to: Vector3) -> void:
	var by := to - from; var turn := Vector3(-atan2(by.y, by.z), 0, 0); MillSolid.box(self, Vector3(by.x, 0.3, Vector2(by.y, by.z).length()), (from + to) * 0.5 + Basis.from_euler(turn).y * 0.15, turn)


func _build() -> void:
	var h := MillGate.HOUSE; var a := Vector3(h.position.x, 0, h.position.z); var b := h.end; var g := MillGate.GALLERY; var z := MillGate.BARS
	# Floor, roof and walls. The far one is glass above the gallery, from knee height up, and through it one sees the ring.
	_box(a - Vector3(0.3, 0.4, 0.3), Vector3(b.x + 0.3, 0, b.z + 0.3)); _box(Vector3(a.x, b.y, MillGate.LEVEL_AT), Vector3(b.x, b.y + 0.3, b.z)); _slope(Vector3(a.x, MillGate.LOW, a.z), Vector3(b.x, b.y, MillGate.LEVEL_AT)); _box(Vector3(a.x - 0.3, 0, a.z), Vector3(a.x, b.y, b.z)); _box(Vector3(b.x, 0, a.z), Vector3(b.x + 0.3, b.y, b.z))
	_box(Vector3(a.x, 0, a.z - 0.3), Vector3(-0.9, b.y, a.z)); _box(Vector3(0.9, 0, a.z - 0.3), Vector3(b.x, b.y, a.z)); _box(Vector3(-0.9, 2.3, a.z - 0.3), Vector3(0.9, b.y, a.z))
	# The door has stood open since there was air. Before it a sill, with the wire to the ring's foot at one end of it, and stones on a hook.
	_box(Vector3(0.95, 0, a.z - 0.42), Vector3(2.75, 2.3, a.z - 0.32)); var sill := MillGate.SILL; _box(sill.position, sill.end); _box(Vector3(sill.position.x, -0.25, a.z - 0.3), Vector3(a.x - 0.3, 0, 2.0))
	var w: Vector3 = MillGate.WIRE[0]; _box(Vector3(w.x - 0.1, 0, w.z - 0.1), w + Vector3(0.1, 0.12, 0.1)); var h2 := MillGate.HOOK; _box(h2 + Vector3(0.15, -1.3, -0.08), h2 + Vector3(0.31, 0.5, 0.08))
	# Whoever watched sat here.
	_box(Vector3(-0.3, g + 0.42, 5.6), Vector3(0.3, g + 0.5, 6.2)); _box(Vector3(-0.3, g + 0.5, 5.52), Vector3(0.3, g + 1.15, 5.6)); _box(Vector3(-0.05, g, 5.85), Vector3(0.05, g + 0.42, 5.95))
	_box(Vector3(a.x, 0, b.z), Vector3(b.x, g + 0.5, b.z + 0.3)); _box(Vector3(a.x, g + 4.2, b.z), Vector3(b.x, b.y, b.z + 0.3)); MillSolid.box(self, Vector3(b.x - a.x, 3.7, 0.2), Vector3(0, g + 2.35, b.z + 0.1))
	# The gallery, with one rail along it.
	_box(Vector3(a.x, MillGate.PEN, z), Vector3(b.x, g, b.z)); _box(Vector3(a.x, g + 0.85, z), Vector3(b.x, g + 0.91, z + 0.06))
	# The bars under it: nothing gets between them but light. The gate runs aside along them.
	for r: Array in [[a.x, MillGate.GATE.x, 0.0], [MillGate.GATE.y, b.x, 0.0], [MillGate.GATE.x, MillGate.GATE.y, MillGate.GATE_HIGH]]: MillSolid.box(self, Vector3(r[1] - r[0], MillGate.PEN - r[2], 0.06), Vector3((r[0] + r[1]) * 0.5, (r[2] + MillGate.PEN) * 0.5, z))
	_leaf = AnimatableBody3D.new(); _leaf.sync_to_physics = false; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(2.0, MillGate.GATE_HIGH, 0.08); c.shape = s; c.position = Vector3(4.0, MillGate.GATE_HIGH * 0.5, z + 0.12); _leaf.add_child(c); add_child(_leaf)
	# What draws its bolt is on the far wall of the pen; and the rack the stones stand on.
	_box(MillGate.BOLT + Vector3(-0.16, -0.35, 0.08), MillGate.BOLT + Vector3(0.16, 0.35, 0.2)); _box(Vector3(5.5, 0.42, -6.1), Vector3(6.4, 0.5, -1.7))
	await game.ahead.breath(); _dress(); await game.ahead.breath(); game.sun.light_cull_mask &= ~UNSUNNED; _room_falls(); await ring.build(); _built = true


## Every piece of it where the drawing says it goes, and its lamps.
func _dress() -> void:
	_fit = Fitted.new(ROOM); var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/%s/%s.json" % [ROOM, ROOM])).stands
	for n: String in _fit.pieces:
		if not n.begins_with("House"): continue
		for q: Array in told.get(n, [[0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1]]):
			# What is never seen of it was not drawn, so its shadow is thrown by either side of what was.
			var m := _fit.put(n); m.transform = Transform3D(Vector3(q[3], q[4], q[5]), Vector3(q[6], q[7], q[8]), Vector3(q[9], q[10], q[11]), Vector3(q[0], q[1], q[2])); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
			m.set_instance_shader_parameter("which", float(absi(hash(m.position)) % 97)); (_leaf if n == "HouseGate" else self).add_child(m)
			if INNER.any(func(i: String) -> bool: return n.begins_with(i)): m.layers = UNSUNNED
			match n:
				"HouseLever": _bolt = m
				"HouseReed": _reed = m
				# They stand a thumb off the wall, and the shadow a lamp above draws of that is all steps.
				"HouseRails": m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.layers = UNSUNNED
				# Only the sun is to be stopped by it. Its sides are ten metres in one piece, and a lamp near by would throw them crooked.
				# It is the dark behind every joint, too: without it the sunlit outside shows through them.
				"HouseShade": m.layers = SHUTS; var dark := StandardMaterial3D.new(); dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; dark.albedo_color = Color.BLACK; dark.cull_mode = BaseMaterial3D.CULL_DISABLED; m.material_override = dark
				# The star is a sheet of light drawn over all that is seen through. The panes are nearer than that, so they come after it.
				"HouseWindow": for k in m.mesh.get_surface_count(): if m.mesh.surface_get_material(k).resource_name.ends_with("glass"): var pane := m.get_surface_override_material(k) as ShaderMaterial; pane.shader = load("res://kit/pane_weigh.gdshader"); pane.render_priority = 3
	_fit.light_up(_lit, AABB(Vector3(-7, 0, -8), Vector3(14, 14, 16)), MillGate.AT, 1000.0, Vector3(0, -2.6, -2.0))
	# One was turned to the roof by whoever took the blankets down.
	for k in _fit.lit.size(): if _fit.lit[k].size() > 7 and _fit.lit[k][7] == "wh_roof_lamp": var up := _lit.get_child(k) as Node3D; up.basis = Basis.looking_at(Vector3.UP, up.basis.y)
	for l: Node in _lit.get_children(): if l is Light3D: var lamp := l as Light3D; lamp.shadow_caster_mask &= ~SHUTS; lamp.shadow_blur = 1.7; lamp.shadow_normal_bias = 2.0  # they hang close to the walls and shine along them, and a hard shadow there is all steps


## How much more stands on the pan out here than on the one in the pen, in kilos. The balance is for looking at: no rule asks it anything.
func _uneven() -> float:
	var on := [0.0, 0.0]; var add := func(p: Vector3, kg: float) -> void:
		for k in 2: var c: Vector3 = MillGate.HOOPS[k][0]; var d := p - position - c; if maxf(absf(d.x), absf(d.z)) < 1.0 and absf(d.y) < 1.4: on[k] += kg
	for id: int in game.things: var t: MillItem = game.things[id]; if t.visible and not t.carried and MillGate.housed(t.position): var k := game.sim.sleeve.which(id); add.call(t.position, t.mass if k < 0 else game.sim.sleeve.weighs(k))
	var own: float = MillMap.SHAPES[game.sim.shape].weighs + (game.sim.weight(game.carrying) if game.carrying >= 0 else 0.0); if game.body.is_on_floor(): add.call(game.body.position + Vector3(0, 0.6, 0), own)
	if game.net != null and game.net.mate.here: add.call(game.net.mate.at + Vector3(0, 0.6, 0), 140.0)
	return on[0] - on[1]


## The reed goes where the weight is, past it, and comes back, slowly, for there are some tonnes of beam under the floor.
func _lean(dt: float) -> void:
	var to := clampf(_uneven() / MOST, -1.0, 1.0) * LEANS; dt = minf(dt, 0.05); _swing += ((to - _reed.rotation.z) * 3.2 - _swing * 0.85) * dt; _reed.rotation.z += _swing * dt


## Where nothing falls, for things: all of it but the house, whose floor pulls.
func _room_falls() -> void:
	for k in 2:
		var a := Area3D.new(); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); var r: AABB = MillGate.SPACE if k == 0 else MillGate.HOUSE; x.size = r.size; c.shape = x; a.add_child(c); a.position = r.get_center(); a.priority = 3 + k; a.gravity_space_override = Area3D.SPACE_OVERRIDE_REPLACE; a.gravity = 9.8 * k; a.gravity_direction = Vector3.DOWN; a.collision_mask = 2 | 8; a.collision_layer = 0; add_child(a)


# --- as it is lived in ------------------------------------------------------------------------------

func step(_dt: float) -> void:
	if not _built and anybody(): game.ahead.now(self)
	ring.step(_dt)
	if _built and not here() and game.body.position.distance_to(MillGate.AT) < MillGate.STRAYS: game.wake_at(MillGate.WAKES, "Your line wound you back.")
	if not anybody(): return
	if not game.follows(): for id: int in game.sim.items: if not game.things.has(id) and MillGate.within(game.sim.items[id].at) and game.sim.items[id].where == "world": game._embody(id)
	_leaf.position.x = -2.1 * smoothstep(0.0, 1.0, game.sim.gate.open)


## What there is to do by hand here just now: what it is, where, and how near one has to look.
func offers() -> Array: return [["bolt", position + MillGate.BOLT, 0.34], ["peg", position + MillGate.HOOK + Vector3(-0.27, -0.6, 0), 0.5]] + ring.offers() if _built else []


func hears(e: Dictionary) -> void:
	match e.what:
		"unstrap": game.air.at("groan3", position + MillRing.CLAMP, 0.9, 0.7, 60.0)
		"hook": game.air.at("clank1", position + MillGate.HOOK, 0.5, 0.9, 12.0)
		"bolt": game.air.at("breaker", position + MillGate.BOLT, 0.8, 0.8, 24.0); game.air.at("groan1" if e.on else "groan2", position + Vector3(4, 1.3, MillGate.BARS), 0.7, 0.8, 40.0)


func show_as(dt: float) -> void:
	var now := here(); if now != _here: _here = now; get_viewport().positional_shadow_atlas_16_bits = not now
	visible = _built and anybody(); ring.show_as(dt); if _built and visible and get_viewport().get_camera_3d().global_position.distance_to(position) < FAR: _lit.visible = true; _fit.shine(1.0, 1.0); _lean(dt)
	elif _built: _lit.visible = false; _fit.leave()
	if visible: _bolt.rotation.x = lerp_angle(_bolt.rotation.x, -0.9 if game.sim.gate.drawn else 0.0, 1.0 - exp(-dt * 8.0))
