class_name MillSock
extends Node3D
## The boat's cloth passage from her sill to the crew's lock, as it is seen: bay by bay out on its lattice, then blown up, lit from within, with the
## shadows of those who go through on it. And the strips that hang over the way out, which part for a person. tools/blender/sock.py drew it all;
## when it goes out, and who goes through, is MillForty's business.

const SET := "sock"
## These are tools/blender/sock.py's, and have to stay so.
const BAY := 0.50
const WIDE := 1.16
const SIDE := 0.105
const LINK := 0.54
const MID := 1.24
const HANGS := 2.36
## How many bays, and how thick each lies when it is folded.
const BAYS := 16
const FOLDED := 0.052
## And how far apart they stand when her front frame is up against the ring round the lock's door.
const OPEN := 0.5076
## The one that was sewn anew.
const MENDED := 12
## By what part of the time her lattice has run it out, and when the air is let in.
const OUT_BY := 0.70
const AIR := Vector2(0.74, 0.92)
## Which hoops the lamps hang from, and on which side.
const LAMPS: Array[Vector2i] = [Vector2i(2, 1), Vector2i(8, -1), Vector2i(13, 1)]
const LAMP_Y := 1.66
const BURNS := 1.0
const GLOW := 9.0
## What is lit by the lamps in here and by nothing else of this ship's.
const LAYER := 1 << 19
## How fast they pull themselves along the ropes, and how long after their turn the first and the last of them are at its door.
const PULLS := 1.4
const COMES := Vector2(12.1, 8.7)
const ABREAST := 0.64
const MOST := 9
## The strips: how many, how far from one to the next, how quickly each swings and how soon it stops.
const STRIPS := 7
const EACH := 0.325
const SWINGS := 2.7
const STOPS := 1.3
const RAIL_Y := 2.45

var look := Fitted.new(SET)
var _bays: Array[MeshInstance3D] = []
var _runs: MultiMesh
var _hoops: Array[MeshInstance3D] = []
var _slats: Array[MeshInstance3D] = []
var _links: MultiMesh
var _lamps: Array[MeshInstance3D] = []
var _front: MeshInstance3D
var _inner: OmniLight3D
var _spill: OmniLight3D
var _strips := Node3D.new()
var _strip: Array[MeshInstance3D] = []
var _rods: Array[MeshInstance3D] = []
var _swing: Array[Vector2] = []
var _speed: Array[Vector2] = []
var _was := -1.0
var _through := PackedVector4Array()


## `sill`: her sill with her hatch to the lock; it goes from there along -x. `hangs`: the middle of the way out, on the floor, where the strips are.
func _init(sill: Vector3, hangs: Vector3) -> void:
	position = sill; look.tell("by_air", true)
	for k in BAYS:
		var kind := 3 if k == MENDED else 1 + (k + k / 5) % 2; _bays.append(_put("Bay" + "ABC"[kind - 1])); _bays[-1].set_instance_shader_parameter("which", kind + 10.0 * k)
		_slats.append(_put("SockSlat"))
	_runs = _many("SockRun", BAYS); _links = _many("SockTong", BAYS * 4)
	for k in BAYS + 1: _hoops.append(_put("SockHoop"))
	for l in LAMPS: _lamps.append(_put("SockLamp"))
	_front = _put("SockFront"); _put("SockBack"); _inner = _light(4.2, LAYER); _spill = _light(5.0, ~LAYER); look.tell("by_air", true)
	add_child(_strips); _strips.top_level = true; _strips.position = hangs; var rail := look.put("StripRail", Vector3(0, RAIL_Y, 0)); _strips.add_child(rail)
	for k in STRIPS:
		var at := Vector3(-0.034 + 0.068 * (k % 2), RAIL_Y - 0.02, -0.5 * EACH * (STRIPS - 1) + EACH * k); var s := look.put("StripA" if k % 3 != 1 else "StripB", at, 0.0 if k % 4 < 2 else 180.0); s.extra_cull_margin = 1.0; _strips.add_child(s); _strip.append(s); s.set_instance_shader_parameter("which", float(k))
		var r := look.put("StripRod"); r.scale = Vector3(0.6, 0.6, 1.0); _strips.add_child(r); _rods.append(r); _swing.append(Vector2.ZERO); _speed.append(Vector2.ZERO)
	look.tell("by_air", true); _through.resize(MOST); visible = false; _strips.visible = false


func _put(piece: String) -> MeshInstance3D: var m := look.put(piece); m.layers = 1 | LAYER; add_child(m); return m


## So many of one piece that need nothing of their own but a place.
func _many(piece: String, count: int) -> MultiMesh:
	var one := look.put(piece); var mesh: Mesh = one.mesh.duplicate(); for k in mesh.get_surface_count(): mesh.surface_set_material(k, one.get_surface_override_material(k))
	var out := MultiMesh.new(); out.transform_format = MultiMesh.TRANSFORM_3D; out.mesh = mesh; out.instance_count = count; one.free()
	var i := MultiMeshInstance3D.new(); i.multimesh = out; i.layers = 1 | LAYER; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.custom_aabb = AABB(Vector3(-BAYS * OPEN - 0.3, -0.3, -1.6), Vector3(BAYS * OPEN + 0.6, 3.4, 3.2)); add_child(i); return out


func _light(far: float, whom: int) -> OmniLight3D: var l := OmniLight3D.new(); l.light_color = Color(1.0, 0.72, 0.42); l.omni_range = far; l.omni_attenuation = 1.0; l.light_cull_mask = whom; l.light_volumetric_fog_energy = 0.0; l.light_specular = 0.2; add_child(l); return l


## Folded on her sill, with nothing in it: it goes with her.
static func folded(on: Node3D, at: Vector3) -> void: var s := MillSock.new(at, Vector3.ZERO); on.add_child(s); s.lies(0.0); s.visible = true


## How far it is from hoop to hoop, `cloth` of the way through its being run out.
static func pitch(cloth: float) -> float: return lerpf(FOLDED, OPEN, smoothstep(0.0, OUT_BY, cloth))


func lies(cloth: float) -> void:
	if is_equal_approx(cloth, _was): return
	_was = cloth; var p := pitch(cloth); var full := smoothstep(AIR.x, AIR.y, cloth); full += 0.10 * sin(PI * smoothstep(AIR.y - 0.06, 1.0, cloth)); look.tell("blown", full)
	var a := asin(clampf(p / LINK, 0.0, 1.0)); var lies_down := acos(clampf((p - 0.06) / (OPEN - 0.06), 0.0, 1.0)); var thin := p / BAY
	for k in BAYS:
		var x := -(k + 1) * p; _bays[k].transform = Transform3D(Basis.from_scale(Vector3(thin, 1, 1)), Vector3(x, 0, 0)); _runs.set_instance_transform(k, _bays[k].transform); _slats[k].transform = Transform3D(Basis(Vector3.BACK, lies_down), Vector3(x + 0.02, -0.018, 0))
		for j in 4: var side := -1.0 if j < 2 else 1.0; var lean := -1.0 if j % 2 else 1.0; _links.set_instance_transform(k * 4 + j, Transform3D(Basis(Vector3.BACK, a * lean), Vector3(x + p * 0.5, MID, side * (WIDE + SIDE + (0.006 if j % 2 else -0.006)))))
	for k in BAYS + 1: _hoops[k].position = Vector3(-k * p, 0, 0)
	for k in LAMPS.size(): _lamps[k].transform = Transform3D(Basis(Vector3.RIGHT, PI * 0.5 * LAMPS[k].y), Vector3(-LAMPS[k].x * p, LAMP_Y, LAMPS[k].y * (WIDE - 0.05))); _lamps[k].visible = full > 0.0
	_front.position = Vector3(-BAYS * p - 0.112, 0, 0); _inner.position = Vector3(-BAYS * p * 0.5, 1.5, 0); _spill.position = _inner.position


## Lamps, shadows and strips. `folk`: where people are who can be seen.
func show_as(f: MillForty, folk: Array, dt: float) -> void:
	if not visible and not _strips.visible: return
	var on := smoothstep(0.80, 0.90, f.cloth) * BURNS; look.tell("burns", on); look.tell("glow", GLOW * on); _inner.light_energy = 1.1 * on; _inner.visible = on > 0.0; _spill.light_energy = 0.20 * on; _spill.visible = on > 0.0; var p := pitch(f.cloth); var lamps: Array[Vector4] = []
	for l in LAMPS: lamps.append(Vector4(position.x - l.x * p, LAMP_Y, position.z + l.y * (WIDE - 0.17), -l.y))
	look.tell("lamp_at", PackedVector4Array(lamps)); _crowd(f); look.tell("walks", _through); _part(folk, dt)


## Who is on the way through, k-th of them with their shoulder to one rope or the other.
func _crowd(f: MillForty) -> void:
	var n := 0; _through.fill(Vector4.ZERO); if f.crossed <= 0.0 or f.phase > MillForty.WAITS: return
	var back := f.phase == MillForty.HERE; var long := BAYS * OPEN
	for k in range(MillForty.MANY - 1, -1, -1):
		var gone := (f.crossed - MillFortyRoom.THROUGH_BY.x - MillFortyRoom.THROUGH_BY.y * k - (0.0 if back else lerpf(COMES.x, COMES.y, k / 39.0))) * PULLS
		if gone < -0.6 or gone > long + 0.4 or n >= MOST: continue
		_through[n] = Vector4(position.x - long + gone, 0.03 + 0.05 * sin(gone * 1.9 + k * 2.4), position.z + ABREAST * (1.0 if k % 2 else -1.0) + 0.05 * sin(gone * 1.3 + k), smoothstep(-0.6, 0.0, gone) * smoothstep(long + 0.4, long - 0.3, gone)); n += 1


## Pushed aside by whoever is nearest, and swinging back.
func _part(folk: Array, dt: float) -> void:
	if not _strips.visible: return
	var all: Array[Vector3] = []; for p: Vector3 in folk: if absf(p.x - _strips.position.x) < 0.9 and absf(p.z - _strips.position.z) < 1.4: all.append(p)
	for w in _through: if w.w > 0.05 and w.x < _strips.position.x + 0.9: all.append(Vector3(w.x, 0, w.z))
	for k in STRIPS:
		var mine := _strip[k].position; var pull := Vector2.ZERO; var hard := SWINGS * SWINGS
		for p in all:
			var d := p - _strips.position; var off := mine.z - d.z; if absf(off) > 0.42: continue
			var to := clampf(d.x + 0.34, 0.0, 0.85) * smoothstep(0.42, 0.20, absf(off)) * smoothstep(0.85, 0.55, d.x); if to > pull.x: pull = Vector2(to, (0.16 if off >= 0.0 else -0.16) * minf(1.0, to * 3.0)); hard = 60.0
		var t := minf(dt, 0.05); _speed[k] += ((pull - _swing[k]) * hard - _speed[k] * (STOPS if hard < 50.0 else 11.0)) * t; _swing[k] += _speed[k] * t
	# None goes through the next: one of the row behind takes those before it along, and is stopped by them when it swings back.
	for k in range(0, STRIPS, 2):
		for j: int in [k - 1, k + 1]:
			if j < 0 or j >= STRIPS: continue
			var by := _swing[k].x - _swing[j].x - 0.012; if by <= 0.0: continue
			if _swing[k].x > 0.0: _swing[j].x += by; _speed[j].x = maxf(_speed[j].x, _speed[k].x)
			else: _swing[k].x -= by; _speed[k].x = minf(_speed[k].x, _speed[j].x)
	for k in STRIPS:
		var mine := _strip[k].position; var s := _swing[k]; var turned := absf(_strip[k].rotation.y) > 1.0
		_strip[k].set_instance_shader_parameter("swung", -s if turned else s); _rods[k].position = mine + Vector3(s.x, -HANGS + 0.035 + s.length_squared() * 0.30, s.y); _rods[k].rotation.z = atan(s.x * 1.6 / HANGS)


func hang(yes: bool) -> void: _strips.visible = yes
