class_name MillGallery
extends Node3D
## The gallery of the long fire as it is seen, heard and bumped into: the door that rolls back, eleven hoops and what runs through them,
## the watch's warm room, and the fire itself. What is so of them is MillFire's business.

## What there is only this once of it: what is carried off, and the plain shapes that hands and feet find. What is seen is in ROOM, with skins of
## its own: tools/blender/plant.py.
const PATH := "res://assets/models/fire/fire.glb"
const ROOM := "plant"
## What is seen -> what it is felt as, where the two go by different names.
const FELT := {"VesselA": "Vessel", "VesselB": "Vessel", "VesselC": "Vessel", "FireWindlass": "Windlass"}
## What of the hall itself is worth bumping into; behind it there is plain hull.
const HARD: Array[String] = ["frame", "primer", "skin_pale", "skin_white", "drum", "cast_dark", "steel", "copper", "lagging", "ceramic", "shadow"]
## What of a hoop goes white.
const WHITENS: Array[String] = ["case", "steel", "frame", "skin_pale", "ceramic", "copper", "rubber"]
## A mirror to so many metres of it.
const MIRRORS := 17.5
## And from where each is taken, off its own middle: over the walk, for the middle is inside a hoop.
const MIRROR := Vector3(2.0, 0.6, -1.6)
## What keeps the sun out, for the plate one sees is one sheet and is not there from behind: slabs of dark round all of it, the watch's cab and the
## passage too, each its middle and its size. Clear of the doorways, or no lamp would shine through those.
const DARKS: Array[Array] = [[Vector3(1.6, -0.55, -1.7), Vector3(15.8, 0.1, 70.4)], [Vector3(1.6, 7.05, 0.3), Vector3(15.8, 0.1, 66.6)], [Vector3(-6.2, 3.2, 0.3), Vector3(0.1, 7.6, 66.6)], [Vector3(9.4, 3.2, 0.3), Vector3(0.1, 7.6, 66.6)], [Vector3(1.6, 3.2, 33.6), Vector3(15.8, 7.6, 0.1)],
	[Vector3(-1.78, 3.2, -33.0), Vector3(8.9, 7.6, 0.1)], [Vector3(7.28, 3.2, -33.0), Vector3(4.3, 7.6, 0.1)], [Vector3(3.9, 4.95, -33.0), Vector3(2.5, 4.1, 0.1)], [Vector3(2.62, 1.3, -34.8), Vector3(0.1, 3.4, 3.6)], [Vector3(5.18, 1.3, -34.8), Vector3(0.1, 3.4, 3.6)], [Vector3(3.9, 2.95, -34.8), Vector3(2.7, 0.1, 3.6)]]
## The doorway through the wheel room's aft wall: its foot, half its width, its height, and how far the slab over it rolls.
const WAY := Vector3(4.1, -9.0, 152.88)
const HALF := 1.10
const TALL := 2.62
const ROLLS := 2.54
const LENGTHS := 13
const END := 32.5
## Past this it is the watch's own room, off to the side.
const CAB := 5.5
## How brightly a lamp shows in bare metal: as bright as it is, it burns a white hole in the vessel and the cold line. In the cab it hangs a yard from the glass.
const SHINES := 0.5
const SHINES_CAB := 0.35
## The bottle's own line above the floor, and which hoop the vessel stands open beside.
const AXIS := 2.9
const OPENED := 4
const LID := Vector3(1.19, AXIS, 0.56)
const AJAR := 104.0
## Which of MillLock.WHEELS are down here, and how many turns each takes: the cover, the vent and the aft plug.
const WHEELS: Array[int] = [MillFire.FIRST, MillFire.FIRST + 1, MillVoyage.WHEEL]
const TURNS: Array[float] = [8.0, 6.0, 9.0]
## A cold coil hangs in a jacket with nothing in it, so its outside is dry and as warm as the room. Only where something goes in to it does the cold
## come out: the necks of both pipes, both leads, and the valve on top. From the foot of a hoop, each of those.
const NECKS: Array[Vector3] = [Vector3(-2.56, 1.834, -0.16), Vector3(-2.56, 1.834, 0.16), Vector3(2.56, 1.573, -0.27), Vector3(2.56, 1.573, 0.27), Vector3(-1.28, 5.28, 0)]
## How far the frost gets from there, in metres, when the coil is as cold as it goes: so how cold one is can be read off its leads. The one whose line
## was sawn has let its jacket fill with air, and goes white all over, and thick.
const ICES: Array[float] = [0.42, 0.34, 0.50, 0.38, 0.46, 0.32, 0.44, 60.0, 0.36, 0.52, 0.40]
## One joint that lets go a little, on the line to this hoop: "this one leaks. only a bit".
const WEEPS := 8
const WEPT := Vector3(-3.30, 1.712, -0.16)
const WEEPING := 0.40
## What two of them were painted with, the day they came back from being mended.
const PAINTED := {5: Vector3(0.150, 0.172, 0.140), 9: Vector3(0.205, 0.176, 0.118)}
## How a link lies when it is up out of the way, and when it is over the studs.
const UP := -0.55
## And no two were pushed up equally far.
const LEFT: Array[float] = [0.0, -0.14, 0.07, 0.10, -0.24, 0.03, -0.09, 0.11, -0.19, 0.05, -0.05]
const DOWN := -PI
const HANGS := Vector3(0, 1.06, 0.40)
const THROWN := -2.3
## Seconds from the blow to a fire that burns by itself.
const CATCHES := 6.5
## What a window's own light is worth beside what its air already holds of it: enough to put a shine on what passes.
const GLOWS := 0.7
## And what a lamp throws upward.
const ROOF := 0.8
const GROUP := "fire"
const BURNS := "burn"
const PINK := Color(0.90, 0.66, 1.0)
## And what comes out of the throat at the after end, where it leaves her.
const THROAT := Vector3(2.35, 2.6, 30.9)
## The glass on the tanks.
const READS := Vector3(0, 1.30, 0.57)

var game: MillGame
var _room: Fitted
var _lit := Node3D.new()
var _leaf := AnimatableBody3D.new()
var _parts: Array[Node3D] = []
var _coils: Array[Array] = []
var _weeps: Array[ShaderMaterial] = []
var _links: Array[MeshInstance3D] = []
var _hubs: Array[Node3D] = []
var _lid: MeshInstance3D
var _handle: MeshInstance3D
var _glows: Array[OmniLight3D] = []
var _seen: AreaLight3D
var _ends: Array[OmniLight3D] = []
var _roof: Array[SpotLight3D] = []
var _hum: Array[AudioStreamPlayer3D] = []
var _pump: AudioStreamPlayer3D
var _went: Array[float] = [0.0, 0.0, 0.0]
var _clicked: Array[int] = [0, 0, 0]
var _door := -1.0
var _caught := CATCHES
var _ticks := 3.0
var _threw := 0.0
var _clock := 0.0


static func fitted() -> Fitted: return Fitted.new(ROOM)


func setup(g: MillGame) -> void:
	game = g; var hall := g.view.hall; var was := hall.filth; hall.filth = 0.12; hall.group = GROUP; var at := MillFire.AT
	_room = hall.fitted.Fore
	for k in LENGTHS: MillSolid.some(_put("Hull%d" % k, at), HARD); MillSolid.some(_put("Over%d" % k, at), HARD); _put("Fit%d" % k, at)
	for name: String in ["Fore", "Aft"]: MillSolid.some(_put(name, at), HARD)
	for e: Array in [["PlugFore", -27.5, 180.0], ["PlugAft", 27.5, 0.0]]: MillSolid.like(_put(e[0], at + Vector3(0, 0, e[1]), e[2]))
	MillSolid.some(_put("Passage", Vector3(WAY.x, at.y, 155.3)), HARD); MillSolid.like(_put("Beams", at + Vector3(0, 0, -32.5)))
	for e: Array in [[-1.4, -90.0], [0.1, -66.0], [1.5, -98.0]]: MillSolid.like(_put("WatchChair", at + Vector3(7.2, 0.02, e[0]), e[1]))
	_put("Drawing", at + Vector3(6.85, 1.62, 2.27), 180.0)
	for k in MillFire.HOOPS:
		var foot := MillFire.hoop(k); hall.group = BURNS; MillSolid.like(_put("VesselOpen" if k == OPENED else ["VesselA", "VesselB", "VesselC"][k % 3], foot)); hall.group = GROUP
		var hoop: MeshInstance3D = g.view.bodies.lead.get_parent() if k == MillFire.BURNT else _put("Hoop", foot); if k != MillFire.BURNT: MillSolid.like(hoop)
		if k != MillFire.SPLIT:
			var line := _put("ColdFeed", foot); MillSolid.like(line)
			if k == WEEPS: _weeps = _room.own(line, WHITENS); frost(_weeps, [foot + WEPT], WEEPING)
		_coils.append(_own(hoop, k)); _links.append(_put("Link", foot + MillFire.HINGE, 0.0, true))
		var l := OmniLight3D.new(); l.position = foot + Vector3(1.75, AXIS, 0); l.light_color = PINK; l.omni_range = 6.5; l.light_energy = 0.0; l.light_specular = 0.0; l.visible = false; add_child(l); _glows.append(l)
	for id: String in ["lead", "coldline", "chill", "tanks", "strike", "post6"]: _parts.append(g.view.bodies[id].get_parent())
	# What the watch saw of it, with their backs turned: the wall before them going violet.
	# It is a long lamp lying along the walk, for so it lies in the dead glass: a streak, and not a star.
	_seen = AreaLight3D.new(); _seen.position = at + Vector3(4.9, 2.5, 0); _seen.basis = Basis.looking_at(Vector3.RIGHT, Vector3.UP); _seen.set("area_size", Vector2(4.2, 0.10)); _seen.set("area_range", 6.0); _seen.set("area_attenuation", 1.0); _seen.set("area_normalize_energy", true); _seen.light_color = PINK; _seen.light_specular = 0.5; _seen.visible = false; add_child(_seen)
	for s: float in [-1.0, 1.0]: var l := OmniLight3D.new(); l.position = at + Vector3(THROAT.x * s, THROAT.y, THROAT.z); l.light_color = PINK; l.omni_range = 5.0; l.light_energy = 0.0; l.light_specular = 0.0; l.visible = false; add_child(l); _ends.append(l)
	_lid = _put("Cover", MillFire.hoop(OPENED) + LID, 0.0, true); _handle = _put("StrikeHandle", MillMap.place("strike", HANGS), 0.0, true); hall.group = ""
	for k in WHEELS.size():
		var i := WHEELS[k]; var stand: Vector3 = MillLock.WHEELS[i][0]; var yaw: float = MillLock.WHEELS[i][1]; MillSolid.like(_put("FireWindlass", stand, yaw)); var hub := Node3D.new(); hub.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), MillLock.grip(i)).translated_local(Vector3(0, 0, -0.03)); add_child(hub); _put("Wheel", Vector3.ZERO, 0.0, true).reparent(hub, false); _hubs.append(hub); _went[k] = _wound(k)
	hall.filth = 0.45; _put("DoorRail", WAY, 0.0, false, false)
	_leaf.sync_to_physics = false; _leaf.collision_mask = 0; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(HALF * 2 + 0.34, TALL + 0.2, 0.36); c.shape = s; c.position.y = s.size.y * 0.5; _leaf.add_child(c); _leaf.position = WAY; add_child(_leaf); _put("FireDoor", Vector3.ZERO, 0.0, true, false).reparent(_leaf, false); hall.filth = was
	for e: Array in DARKS:
		var dark := MeshInstance3D.new(); var slab := BoxMesh.new(); slab.size = e[1]; dark.mesh = slab; dark.position = at + (e[0] as Vector3); dark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; dark.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(dark); _parts.append(dark)
	# Every lamp is open along its top as well, and throws a little on the roof. It costs next to nothing, having no shadow.
	for l: Array in _room.lit:
		if l.size() > 7 or l[2] < -END: continue
		var up := SpotLight3D.new(); up.position = Vector3(l[0], l[1] + 0.12, l[2]); up.basis = Basis.looking_at(Vector3.UP, Vector3.BACK); up.spot_range = 4.5; up.spot_angle = 78.0; up.spot_angle_attenuation = 0.6; up.light_specular = 0.0; _lit.add_child(up); _roof.append(up)
	_lit.position = at; add_child(_lit); _room.light_up(_lit, AABB(Vector3(-5.9, -0.1, -36.7), Vector3(14.6, 6.9, 69.9)), at, MIRRORS, MIRROR)
	for l in _lit.get_children(): if l is AreaLight3D: l.light_specular = SHINES_CAB if l.position.x > CAB else SHINES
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
	var all := _room.own(hoop, WHITENS); var foot := MillFire.hoop(which); frost(all, NECKS.map(func(n: Vector3) -> Vector3: return foot + n), ICES[which])
	if PAINTED.has(which):
		for k in hoop.mesh.get_surface_count():
			if hoop.mesh.surface_get_material(k).resource_name == "case": (hoop.get_surface_override_material(k) as ShaderMaterial).set_shader_parameter("colour", PAINTED[which])
	return all


static func frost(on: Array[ShaderMaterial], from: Array, reach: float) -> void:
	var five: PackedVector3Array = []; for k in NECKS.size(): five.append(from[mini(k, from.size() - 1)])
	for m in on: m.set_shader_parameter("rime_from", five); m.set_shader_parameter("rime_reach", reach)


func _solid() -> void:
	var at := MillFire.AT; MillSolid.box(self, Vector3(11.4, 1, 65.6), at - Vector3(0, 0.5, 0)); MillSolid.box(self, Vector3(4.2, 1, 5.2), at + Vector3(7.1, -0.48, 0)); MillSolid.box(self, Vector3(3.0, 1, 5.4), Vector3(WAY.x, at.y - 0.5, 155.4))
	MillSolid.box(self, Vector3(1, 8, 66), at + Vector3(-6.05, 4, 0)); for s: float in [-1.0, 1.0]: MillSolid.box(self, Vector3(1, 8, 30.0), at + Vector3(6.05, 4, s * 17.7)); MillSolid.box(self, Vector3(0.6, 3.4, 4.2), Vector3(WAY.x + s * (HALF + 0.45), at.y + 1.7, 155.4)); MillSolid.box(self, Vector3(4.4, 3.4, 0.6), at + Vector3(7.0, 1.7, s * 2.72))
	MillSolid.box(self, Vector3(0.6, 3.4, 5.4), at + Vector3(9.05, 1.7, 0)); MillSolid.box(self, Vector3(3.0, 0.6, 4.2), Vector3(WAY.x, at.y + TALL + 0.44, 155.4)); MillSolid.box(self, Vector3(12, 8, 1), at + Vector3(0, 4, 33.35))
	# The vessel is solid right through: nothing is thrown into it that could not be got out.
	var c := MillSolid.box(self, Vector3.ONE, at + Vector3(0, AXIS, 0), Vector3(PI / 2, 0, 0)); var tube := CylinderShape3D.new(); tube.radius = 0.96; tube.height = 60.0; (c.get_child(0) as CollisionShape3D).shape = tube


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
	# The blow takes nearly all there is: the lamps sink with it, and come up as the fire does.
	var bright := snappedf(0.35 + 0.65 * smoothstep(0.0, CATCHES, _caught), 0.02) if f.lit else 1.0; hall.dim(GROUP, bright); _lit.visible = near
	if near: _room.shine(float(s.live("post6")) * bright * bright, (1.0 if _caught >= CATCHES else snappedf(_burning(5), 0.05)) if f.lit else 0.0)
	else: _room.leave()
	for k in MillFire.HOOPS:
		var glow := _burning(k) if f.lit else 0.0; _glows[k].visible = near and glow > 0.01; _glows[k].light_energy = glow * GLOWS
		if near: _links[k].rotation.z = lerpf(_links[k].rotation.z, DOWN if f.out[k] else UP + LEFT[k], minf(1.0, dt * 7.0)); for m: ShaderMaterial in _coils[k]: m.set_shader_parameter("rime", snappedf(f.cold[k], 0.01))
	for m in _weeps: m.set_shader_parameter("rime", snappedf(f.cold[WEEPS], 0.01))
	_seen.visible = _glows[5].visible; _seen.light_energy = _glows[5].light_energy * 0.9
	for l in _ends: l.visible = _glows[10].visible; l.light_energy = _glows[10].light_energy * 1.6
	for l in _roof: l.light_energy = ROOF * float(s.live("post6")) * bright; l.visible = l.light_energy > 0.0
	_threw = move_toward(_threw, 0.0, dt * 0.45); _handle.basis = MillMap.basis_of("strike") * Basis(Vector3.RIGHT, THROWN * smoothstep(0.0, 0.8, _threw))
	for k in 3: var loud := (_burning(5) if f.lit else 0.0) * ((0.8 if s.voyage.going() else 0.55) if MillFire.within(ear) else 0.18); _hum[k].volume_db = lerpf(_hum[k].volume_db, linear_to_db(maxf(0.0001, loud)), minf(1.0, dt * 2.5)); _hum[k].pitch_scale = (0.36 if s.voyage.going() else 0.42) + k * 0.006
	_pump.volume_db = lerpf(_pump.volume_db, linear_to_db(0.5 if near and s.working("chill") else 0.0001), minf(1.0, dt * 3.0)); _pump.pitch_scale = 0.6
	# Metal ticking as it takes the cold.
	if near and s.working("chill") and not f.ready_hoops():
		_ticks -= dt; if _ticks <= 0.0: _ticks = randf_range(0.6, 4.0); game.air.at("click", MillFire.hoop(randi() % MillFire.HOOPS) + Vector3(0, randf_range(0.5, 5.0), 0), randf_range(0.10, 0.3), randf_range(0.35, 0.7), 14.0)
