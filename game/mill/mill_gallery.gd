class_name MillGallery
extends Node3D
## The gallery of the long fire as it is seen, heard and bumped into: the door that rolls back, eleven hoops and what runs through them,
## the watch's warm room, and the fire itself. What is so of them is MillFire's business.

const PATH := "res://assets/models/fire/fire.glb"
## The doorway through the wheel room's aft wall: its foot, half its width, its height, and how far the slab over it rolls.
const WAY := Vector3(4.1, -9.0, 152.88)
const HALF := 1.10
const TALL := 2.62
const ROLLS := 2.54
const LENGTHS := 13
## The bottle's own line above the floor, and which hoop the vessel stands open beside.
const AXIS := 2.9
const OPENED := 4
const LID := Vector3(1.19, AXIS, 0.56)
const AJAR := 104.0
## Which of MillLock.WHEELS are down here, and how many turns each takes: the cover, the vent and the aft plug.
const WHEELS: Array[int] = [MillFire.FIRST, MillFire.FIRST + 1, MillVoyage.WHEEL]
const TURNS: Array[float] = [8.0, 6.0, 9.0]
## How far the ice gets round each hoop from where the cold goes in, in metres. The one whose line was sawn has let its jacket fill with
## air, and goes white all over: the others are still sound.
const ICES: Array[float] = [2.1, 1.5, 2.8, 1.8, 3.3, 1.3, 2.4, 60.0, 1.6, 2.9, 2.0]
## From the foot of a hoop: where the cold goes in, and where its leads come out.
const COLDEST := Vector3(-2.39, 3.97, 0)
const TAIL := Vector3(2.20, 1.47, 0)
## How a link lies when it is up out of the way, and when it is over the studs.
const UP := -0.55
const DOWN := -PI
const HANGS := Vector3(0, 1.06, 0.40)
const THROWN := -2.3
## Seconds from the blow to a fire that burns by itself.
const CATCHES := 6.5
const GROUP := "fire"
const BURNS := "burn"
## How brightly it burns beside each hoop.
const GLOWS := 2.6
const PINK := Color(0.90, 0.66, 1.0)
## The glass on the tanks.
const READS := Vector3(0, 1.30, 0.57)

var game: MillGame
var _leaf := AnimatableBody3D.new()
var _parts: Array[Node3D] = []
var _coils: Array[Array] = []
var _links: Array[MeshInstance3D] = []
var _hubs: Array[Node3D] = []
var _lid: MeshInstance3D
var _handle: MeshInstance3D
var _glows: Array[OmniLight3D] = []
var _seen: OmniLight3D
var _air: Air
const SKINS := "res://assets/models/fire_skins/"
var _hum: Array[AudioStreamPlayer3D] = []
var _pump: AudioStreamPlayer3D
var _went: Array[float] = [0.0, 0.0, 0.0]
var _clicked: Array[int] = [0, 0, 0]
var _door := -1.0
var _caught := CATCHES
var _ticks := 3.0
var _threw := 0.0
var _clock := 0.0


func setup(g: MillGame) -> void:
	game = g; if Commons.baked() and Air.kept(SKINS): _air = Air.new(SKINS, Vector3.ZERO); _air.rest = Hall.AIR * Commons.REST
	var hall := g.view.hall; var was := hall.filth; hall.filth = 0.12; hall.group = GROUP; var at := MillFire.AT
	for k in LENGTHS: MillSolid.like(_put("Watch" if k == LENGTHS / 2 else "Length%d" % (k % 3), at + Vector3(0, 0, (k - LENGTHS / 2) * MillFire.EVERY)))
	for e: Array in [["Fore", -32.5, 0.0], ["Aft", 32.5, 180.0], ["PlugFore", -27.5, 180.0], ["PlugAft", 27.5, 0.0]]: MillSolid.like(_put(e[0], at + Vector3(0, 0, e[1]), e[2]))
	MillSolid.like(_put("Passage", Vector3(WAY.x, at.y, 155.3))); MillSolid.like(_put("Beams", at + Vector3(0, 0, -32.5)))
	for e: Array in [[-1.4, -90.0], [0.1, -66.0], [1.5, -98.0]]: MillSolid.like(_put("WatchChair", at + Vector3(7.2, 0.02, e[0]), e[1]))
	_put("Drawing", at + Vector3(6.85, 1.62, 2.27), 180.0)
	for k in MillFire.HOOPS:
		var foot := MillFire.hoop(k); hall.group = BURNS; MillSolid.like(_put("VesselOpen" if k == OPENED else "Vessel", foot)); hall.group = GROUP
		var hoop: MeshInstance3D = g.view.bodies.lead.get_parent() if k == MillFire.BURNT else _put("Hoop", foot); if k != MillFire.BURNT: MillSolid.like(hoop)
		if k != MillFire.SPLIT: MillSolid.like(_put("ColdFeed", foot))
		_coils.append(_own(hoop, k)); _links.append(_put("Link", foot + MillFire.HINGE, 0.0, true))
		var l := OmniLight3D.new(); l.position = foot + Vector3(1.75, AXIS, 0); l.light_color = PINK; l.omni_range = 6.5; l.light_energy = 0.0; l.light_specular = 0.3; l.visible = false; l.set_meta("throws", [BURNS, GLOWS]); add_child(l); _glows.append(l)
	for id: String in ["lead", "coldline", "chill", "tanks", "strike", "post6"]: _parts.append(g.view.bodies[id].get_parent())
	# What the watch saw of it, with their backs turned: the wall before them going violet.
	_seen = OmniLight3D.new(); _seen.position = at + Vector3(4.9, 2.3, 0); _seen.light_color = PINK; _seen.omni_range = 6.0; _seen.light_specular = 0.6; _seen.visible = false; _seen.set_meta("throws", [BURNS, GLOWS * 0.9]); add_child(_seen)
	_lid = _put("Cover", MillFire.hoop(OPENED) + LID, 0.0, true); _handle = _put("StrikeHandle", MillMap.place("strike", HANGS), 0.0, true); _lights(); hall.group = ""
	for k in WHEELS.size():
		var i := WHEELS[k]; var stand: Vector3 = MillLock.WHEELS[i][0]; var yaw: float = MillLock.WHEELS[i][1]; MillSolid.like(_put("Windlass", stand, yaw)); var hub := Node3D.new(); hub.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), MillLock.grip(i)).translated_local(Vector3(0, 0, -0.03)); add_child(hub); _put("Wheel", Vector3.ZERO, 0.0, true).reparent(hub, false); _hubs.append(hub); _went[k] = _wound(k)
	hall.filth = 0.45; _put("DoorRail", WAY, 0.0, false, false)
	_leaf.sync_to_physics = false; _leaf.collision_mask = 0; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(HALF * 2 + 0.34, TALL + 0.2, 0.36); c.shape = s; c.position.y = s.size.y * 0.5; _leaf.add_child(c); _leaf.position = WAY; add_child(_leaf); _put("FireDoor", Vector3.ZERO, 0.0, true, false).reparent(_leaf, false); hall.filth = was
	for k in 3: _hum.append(_voice("reactor", MillFire.AT + Vector3(0, AXIS, (k - 1) * 20.0), 7.0, 70.0))
	_pump = _voice("pump", MillMap.place("chill", Vector3(0, 1.0, 0)), 3.0, 26.0); _solid(); _caught = CATCHES if g.sim.fire.lit else 0.0; _show()


func _put(name: String, at: Vector3, yaw := 0.0, moves := false, deep := true) -> MeshInstance3D:
	var m := game.view.hall.put(name, at, yaw, moves); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(self, false)
	if deep: _parts.append(m)
	return m


func _voice(name: String, at: Vector3, near: float, far: float) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new(); p.bus = "Hall"; p.stream = game.air._loop(name); p.position = at; p.unit_size = near; p.max_distance = far; p.volume_db = -80; add_child(p); p.play(); return p


## A hoop's case is painted for itself alone, so that it can be white while its neighbour is not.
func _own(hoop: MeshInstance3D, which: int) -> Array[ShaderMaterial]:
	var all: Array[ShaderMaterial] = []
	for k in hoop.mesh.get_surface_count():
		var name := hoop.mesh.surface_get_material(k).resource_name; if name not in ["coil", "steel", "bone"]: continue
		var m: ShaderMaterial = hoop.get_surface_override_material(k).duplicate(); hoop.set_surface_override_material(k, m); all.append(m)
		m.set_shader_parameter("rime_from", MillFire.hoop(which) + COLDEST); m.set_shader_parameter("rime_too", MillFire.hoop(which) + TAIL); m.set_shader_parameter("rime_reach", ICES[which])
	return all


func _solid() -> void:
	var at := MillFire.AT; MillSolid.box(self, Vector3(11.4, 1, 65.6), at - Vector3(0, 0.5, 0)); MillSolid.box(self, Vector3(4.2, 1, 5.2), at + Vector3(7.1, -0.48, 0)); MillSolid.box(self, Vector3(3.0, 1, 5.4), Vector3(WAY.x, at.y - 0.5, 155.4))
	MillSolid.box(self, Vector3(1, 8, 66), at + Vector3(-6.05, 4, 0)); for s: float in [-1.0, 1.0]: MillSolid.box(self, Vector3(1, 8, 30.0), at + Vector3(6.05, 4, s * 17.7)); MillSolid.box(self, Vector3(0.6, 3.4, 4.2), Vector3(WAY.x + s * (HALF + 0.45), at.y + 1.7, 155.4)); MillSolid.box(self, Vector3(4.4, 3.4, 0.6), at + Vector3(7.0, 1.7, s * 2.72))
	MillSolid.box(self, Vector3(0.6, 3.4, 5.4), at + Vector3(9.05, 1.7, 0)); MillSolid.box(self, Vector3(3.0, 0.6, 4.2), Vector3(WAY.x, at.y + TALL + 0.44, 155.4)); MillSolid.box(self, Vector3(12, 8, 1), at + Vector3(0, 4, 33.35))
	# The vessel is solid right through: nothing is thrown into it that could not be got out.
	var c := MillSolid.box(self, Vector3.ONE, at + Vector3(0, AXIS, 0), Vector3(PI / 2, 0, 0)); var tube := CylinderShape3D.new(); tube.radius = 0.96; tube.height = 60.0; (c.get_child(0) as CollisionShape3D).shape = tube


func _lights() -> void:
	var hall := game.view.hall; var at := MillFire.AT; var fakes := not Commons.baked()
	for k in LENGTHS:
		var z := (k - LENGTHS / 2) * MillFire.EVERY
		for s: float in [-1.0, 1.0]:
			if k == LENGTHS / 2 and s > 0.0: continue
			var l := SpotLight3D.new(); l.position = at + Vector3(s * 4.30, 5.35, z + (1.25 if k % 3 != 1 else -1.25)); l.rotation = Vector3(-PI / 2, 0, 0); l.rotation.z = -s * 0.30; l.spot_angle = 62; l.spot_range = 8.5; l.spot_attenuation = 0.9; l.light_color = Color(0.86, 0.94, 1.0); l.light_energy = 18.0 if not fakes else 9.0; l.light_specular = 0.35; l.light_size = 0.2
			l.shadow_enabled = k % 2 == (0 if s > 0.0 else 1); l.distance_fade_enabled = true; l.distance_fade_begin = 34.0; l.distance_fade_length = 14.0; l.distance_fade_shadow = 16.0; hall.hang(l)
		# What comes back off the walls, for when none of it has been worked out: hung where the light would have come from.
		if fakes: for s: float in [-1.0, 1.0]: if k != LENGTHS / 2 or s < 0.0: _fill(at + Vector3(s * 4.2, 3.9, z), Color(0.80, 0.90, 1.0), 1.5, 7.5)
	if fakes: for z: float in [-1.1, 1.1]: _fill(at + Vector3(6.7, 2.2, z), Color(1.0, 0.94, 0.86), 1.5, 5.2)
	# The strip over the watch's desk.
	if not fakes: for z: float in [-1.1, 1.1]: var l := SpotLight3D.new(); l.position = at + Vector3(6.7, 2.55, z); l.rotation.x = -PI / 2; l.spot_angle = 80; l.spot_angle_attenuation = 0.8; l.spot_range = 5.0; l.light_color = Color(1.0, 0.94, 0.86); l.light_energy = 3.0; l.light_specular = 0.0; l.light_size = 0.3; l.shadow_enabled = z > 0.0; hall.hang(l)
	if fakes: for x: float in [-2.7, 2.7]: _fill(at + Vector3(x, 4.2, -31.4), Color(0.80, 0.90, 1.0), 1.3, 4.5)


func _fill(at: Vector3, col: Color, energy: float, reach: float) -> void:
	game.view.hall._small(at, col, energy, reach); var l: Light3D = game.view.hall._of(GROUP).lights.back(); l.light_specular = 0.0; l.distance_fade_enabled = true; l.distance_fade_begin = 40.0; l.distance_fade_length = 12.0


# --- as it goes ------------------------------------------------------------------------------------

func _wound(k: int) -> float: return game.sim.fire.cover if k == 0 else (game.sim.fire.vent if k == 1 else game.sim.voyage.plug)
func round_of(wheel: int) -> float: var k := WHEELS.find(wheel); return _wound(k) * TURNS[k]
## Where a hand goes on a link, wherever it lies.
func grip(k: int) -> Vector3: return _links[k].position + _links[k].basis * Vector3(0.02, 0.46, 0)


func step(_dt: float) -> void:
	var f := game.sim.flags; if not f.has("gallery") and MillFire.within(game.body.position): f.gallery = true
	if not f.has("fuel") and game.sim.live("tanks") and game.camera.position.distance_to(MillMap.place("tanks", READS)) < 2.6 and (MillMap.place("tanks", READS) - game.camera.position).normalized().dot(-game.camera.basis.z) > 0.93: f.fuel = true


func _show() -> void:
	var f := game.sim.fire
	for k in WHEELS.size(): _hubs[k].basis = Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[WHEELS[k]][1])) * Basis(Vector3.BACK, -_wound(k) * TURNS[k] * TAU)
	_lid.rotation.y = deg_to_rad(AJAR) * (1.0 - smoothstep(0.0, 1.0, f.cover))


## The light of it, 0 to 1, from the blow on: it catches in one place, gutters, runs from end to end, and stands.
func _burning(k: int) -> float:
	var t := _caught; if t >= CATCHES: return 0.93 + 0.07 * sin(_clock * 0.9 + k * 0.7)
	var far := absf(k - 5.0) * 0.32; var here := clampf((t - 0.5 - far) * 0.5, 0.0, 1.0); var gutter := 0.5 + 0.5 * sin(t * 23.0 + k * 1.9) * sin(t * 9.1 - k); return here * lerpf(gutter, 1.0, smoothstep(2.5, 5.5, t))
func struck() -> void: _caught = 0.0; _threw = 1.0


func show_as(dt: float) -> void:
	_clock += dt; var s := game.sim; var f := s.fire; var ear := game.camera.position; var hall := game.view.hall
	var near := MillFire.ROOM.grow(1.0).has_point(ear) or f.door > 0.0 and MillWheels.within(ear); for m in _parts: m.visible = near
	if f.door != _door: _door = f.door; _leaf.position = WAY - Vector3(smoothstep(0.0, 1.0, _door) * ROLLS, 0, 0)
	var moved := false
	for k in WHEELS.size():
		var now := _wound(k); if now == _went[k]: continue
		_went[k] = now; moved = true; var n := floori(now * TURNS[k] * 6.0); if n != _clicked[k]: _clicked[k] = n; game.air.at("click", MillLock.grip(WHEELS[k]), 0.35, 0.5, 6.0)
	if moved: _show()
	hall.light(GROUP, s.live("post6")); hall.light(BURNS, f.lit); _caught = minf(CATCHES, _caught + dt) if f.lit else 0.0
	hall.dim(GROUP, snappedf(0.35 + 0.65 * smoothstep(0.0, CATCHES, _caught), 0.02) if f.lit else 1.0)
	for k in MillFire.HOOPS:
		var glow := _burning(k) if f.lit else 0.0; _glows[k].visible = near and glow > 0.01; _glows[k].light_energy = glow * GLOWS
		if near: _links[k].rotation.z = lerpf(_links[k].rotation.z, DOWN if f.out[k] else UP, minf(1.0, dt * 7.0)); for m: ShaderMaterial in _coils[k]: m.set_shader_parameter("rime", snappedf(f.cold[k], 0.01))
	if _air != null and near: _air.throw({"": Color.WHITE, GROUP: hall.burning().get(GROUP, Color.BLACK), BURNS: Color.WHITE * (_glows[5].light_energy / GLOWS)})
	elif _air != null: _air.leave()
	_seen.visible = _glows[5].visible; _seen.light_energy = _glows[5].light_energy * 0.9
	_threw = move_toward(_threw, 0.0, dt * 0.45); _handle.basis = MillMap.basis_of("strike") * Basis(Vector3.RIGHT, THROWN * smoothstep(0.0, 0.8, _threw))
	for k in 3: var loud := (_burning(5) if f.lit else 0.0) * ((0.8 if s.voyage.going() else 0.55) if MillFire.within(ear) else 0.18); _hum[k].volume_db = lerpf(_hum[k].volume_db, linear_to_db(maxf(0.0001, loud)), minf(1.0, dt * 2.5)); _hum[k].pitch_scale = (0.36 if s.voyage.going() else 0.42) + k * 0.006
	_pump.volume_db = lerpf(_pump.volume_db, linear_to_db(0.5 if near and s.working("chill") else 0.0001), minf(1.0, dt * 3.0)); _pump.pitch_scale = 0.6
	# Metal ticking as it takes the cold.
	if near and s.working("chill") and not f.ready_hoops():
		_ticks -= dt; if _ticks <= 0.0: _ticks = randf_range(0.6, 4.0); game.air.at("click", MillFire.hoop(randi() % MillFire.HOOPS) + Vector3(0, randf_range(0.5, 5.0), 0), randf_range(0.10, 0.3), randf_range(0.35, 0.7), 14.0)
