class_name DroidModel
extends Node3D
## A droid's body from tools/blender/droids.py, with its joints. Pose it, or let it walk.

const PATH := "res://assets/models/droids/droids.glb"
## Drawings with skins of their own, tools/blender/repair.py and hauler.py. They take the place of the older pieces of the same name.
const SETS: Array[String] = ["repair", "hauler"]
## The lives droids of one make have led. A piece called M1_Shin_House is put on over M1_Shin, on the same joint, for whoever has led that one; and
## where halls/skins.json has a paint m1_pale_house, it is that and not m1_pale that they wear.
const MAST := "Mast"
const HOUSE := "House"
const ICE := "Ice"
## H-4's rams while it has none of its own: a smaller droid's, so many times bigger.
const BORROWED := 2.7
static var _pieces := {}
## piece -> the Fitted it came from
static var _worn := {}
var kind := "repair"
var lives: Array[String] = []
var head: Node3D
var legs: Array[Dictionary] = []
var arms: Array[Dictionary] = []
var wheels: Array[Node3D] = []
var _lit: Array[Array] = []


static func make(what: String, led: Array[String] = [MAST]) -> DroidModel:
	var d := DroidModel.new(); d.kind = what; d.lives = led; ready_pieces()
	if what == "repair": d._repair()
	else: d._hauler()
	return d


static func ready_pieces() -> void:
	if not _pieces.is_empty(): return
	var from := (load(PATH) as PackedScene).instantiate()
	for n in from.find_children("*", "MeshInstance3D", true, false): _pieces[String(n.name)] = (n as MeshInstance3D).mesh
	from.free()
	for n in SETS: if ResourceLoader.exists("res://assets/models/%s/%s.glb" % [n, n]): dress(Fitted.new(n, n), _pieces, _worn)


## Let every piece of `place` take the place of the one of its name.
static func dress(place: Fitted, all: Dictionary, worn: Dictionary) -> void:
	for n: String in place.pieces: all[n] = place.pieces[n]; worn[n] = place


## Hand the hall one of these pieces under another name.
static func lend(hall: Hall, name: String, called: String) -> void:
	ready_pieces(); hall.pieces[called] = _pieces[name]
	if _worn.has(name): (_worn[name] as Fitted).also(called, name); hall.dressed[called] = _worn[name]


## No two of the player's kind of fingers are alike: which link each of a hand's three has, and which end those and its thumb. Right, then left.
const ENDS: Array = [["", "Long", "New", "Cut"], ["Cut", "Long", "", "New"]]
const LINKS: Array = [["Worn", "Bare", ""], ["", "Worn", "Bare"]]
## The piece for finger `k`'s first bone or its end, or the common one where no other has been drawn.
static func bone(k: int, end: bool, right: bool) -> String:
	var own := "M1_Tip" + str(ENDS[0 if right else 1][k]) if end else "M1_FingerThumb" if k == 3 else "M1_Finger" + str(LINKS[0 if right else 1][k])
	return own if _pieces.has(own) else "M1_Tip" if end else "M1_Finger"


## One painted piece, not yet put anywhere. Lit surfaces are noted in `lit` as [piece, surface, lamp].
static func piece(name: String, filth := 0.45, lit: Array[Array] = [], led: Array[String] = []) -> MeshInstance3D: return painted(_pieces[name], name, filth, lit, _worn.get(name), led)


static func painted(mesh: Mesh, name: String, filth: float, lit: Array[Array], from: Fitted, led: Array[String] = [], alight := true) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.set_meta("piece", name); var own: Array[Material] = []
	for k in mesh.get_surface_count():
		var what := mesh.surface_get_material(k).resource_name; var lamps := Hall.LAMPS.has(what); own.append(lamp(what, alight) if lamps else _paint(name, what, filth, from, led)); m.set_surface_override_material(k, own[k])
		if lamps: lit.append([m, k, what])
	m.set_meta("own", own)
	# The backs nobody sees are gone from it, and light that comes from behind must be stopped by what is left.
	if from: m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED; m.set_instance_shader_parameter("which", float(absi(hash(name)) % 97))
	return m


static func _paint(name: String, what: String, filth: float, from: Fitted, led: Array[String]) -> Material:
	if from == null: return Hall.paint(what, true, filth)
	for l in led: if from.knows(what + "_" + l.to_lower()): return from.clad(name, what + "_" + l.to_lower())
	var skin := from.clad(name, what); return skin if skin else Hall.paint(what, true, filth)


## What a coat does not go over: what bends, bites or looks out.
const BARE: Array[String] = ["Finger", "Tip", "Cutter", "Head", "Hose", "Lens"]
## Nor over any paint with one of these in its name.
const SOFT: Array[String] = ["rubber", "glass"]
## Put bright film over all the plates under `on`, or take it off again.
static func coat(on: Node, worn: bool) -> void:
	for m: MeshInstance3D in on.find_children("*", "MeshInstance3D", true, false):
		if not m.has_meta("piece") or BARE.any(func(b: String) -> bool: return b in (m.get_meta("piece") as String)): continue
		for k in m.mesh.get_surface_count(): var what := m.mesh.surface_get_material(k).resource_name; if not Hall.LAMPS.has(what) and not SOFT.any(func(b: String) -> bool: return b in what): m.set_surface_override_material(k, Hall.foil() if worn else (m.get_meta("own") as Array)[k])


## A droid's lamps are small and close by: the bright ones burn at a third of what a hall lamp does.
static func lamp(what: String, on: bool) -> StandardMaterial3D:
	var m := Hall.lamp(what, on)
	if what in ["beam", "lamp"]: m.emission_energy_multiplier *= 0.35
	return m


## How many of each piece it has already, less one.
var _alike := {}
func _part(name: String, on: Node3D, at := Vector3.ZERO, flip := false) -> MeshInstance3D:
	var m := piece(name, 0.45, _lit, lives); m.position = at
	if flip: m.scale.x = -1.0
	# Four legs, six wheels, two arms: each was knocked in places of its own.
	_alike[name] = _alike.get(name, -1) + 1; if _worn.has(name) and _alike[name] > 0: m.set_instance_shader_parameter("which", float((absi(hash(name)) + _alike[name] * 37) % 97))
	for l in lives:
		if not _pieces.has(name + "_" + l): continue
		var o := piece(name + "_" + l, 0.45, _lit, lives); m.add_child(o)
		if name == "M1_Shin": o.rotation.y = _alike[name] * 1.9  # no two of its slippers were tied alike
	on.add_child(m); return m


func _repair() -> void:
	var body := Node3D.new(); body.name = "Body"; body.position.y = 0.615; add_child(body); _part("M1_Body", body); head = _part("M1_Head", body, Vector3(0.0, 0.18, -0.42)); _name("M-1", body, Vector3(-0.2235, 0.075, 0.10), -90, 0.05, Color(0.035, 0.036, 0.037, 0.88))
	for z: float in [-0.40, 0.40]:
		for s: float in [-1.0, 1.0]:
			var l := "" if s > 0.0 else "L"; var hip := Node3D.new(); hip.position = Vector3(s * 0.17, -0.03, z); body.add_child(hip); _part("M1_Hip" + l, hip, Vector3(s * 0.05, 0, 0))
			var thigh := Node3D.new(); thigh.position = Vector3(s * 0.20, 0, 0); hip.add_child(thigh); _part("M1_Thigh" + l, thigh); if _pieces.has("M1_Guard%d" % legs.size()): _part("M1_Guard%d" % legs.size(), thigh)
			var shin := Node3D.new(); shin.position = Vector3(0, -0.30, 0); thigh.add_child(shin); _part("M1_Shin", shin)
			legs.append({"hip": hip, "thigh": thigh, "shin": shin, "front": z < 0})
			var d := Decal.new(); d.texture_albedo = _under(); d.size = Vector3(0.155, 0.10, 0.155); d.normal_fade = 0.7; d.upper_fade = 0.02; d.lower_fade = 0.6; d.cull_mask = 1 | Hall.UNDERFOOT; d.distance_fade_enabled = true; d.distance_fade_begin = 16.0; d.distance_fade_length = 5.0; add_child(d); _shades.append(d)
	# The same arms the player sees, a little smaller.
	for s: float in [-1.0, 1.0]:
		var l := "" if s > 0.0 else "L"; var upper := Node3D.new(); upper.position = Vector3(s * 0.155, 0.03, -0.52); upper.scale = Vector3.ONE * 0.86; body.add_child(upper); _part("M1_Arm" + l, upper); var fore := Node3D.new(); fore.position = Vector3(0, 0, -MillArms.UPPER); upper.add_child(fore)
		_part("M1_Fore" + l, fore); _part("M1_Ram1", fore, Vector3(0, 0, -0.02)); _part("M1_Collar" + l, fore, Vector3(0, 0, -0.318)); _part("M1_Wrist", fore, Vector3(0, 0, -0.328)); if _pieces.has("M1_Hose" + l): _part("M1_Hose" + l, fore)
		var palm := Node3D.new(); palm.position = Vector3(0, 0, -MillArms.FORE); palm.rotation = Vector3(-0.5, 0, s * -1.1); fore.add_child(palm); _part("M1_Palm" + l, palm); arms.append({"upper": upper, "fore": fore, "palm": palm})
		for k in MillArms.FINGERS:
			var bones := MillArms.finger(k, 0.45); var flip := Basis.from_scale(Vector3(s, 1, 1))
			for b in 2: _part(bone(k, b == 1, s > 0.0), palm).transform = Transform3D(flip * bones[b].basis * flip, flip * bones[b].origin)
	pose(0.0, 0.0)


## The dark where a foot presses on the floor, as MillItem has it under what lies there: no lamp is near enough to draw it.
static var _dim: Texture2D
var _shades: Array[Decal] = []
static func _under() -> Texture2D:
	if _dim == null:
		var g := GradientTexture2D.new(); g.width = 64; g.height = 64; g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(0.5, 0.5); g.fill_to = Vector2(1.0, 0.5); g.gradient = Gradient.new()
		g.gradient.offsets = PackedFloat32Array([0.0, 0.42, 1.0]); g.gradient.colors = PackedColorArray([Color(0.004, 0.004, 0.005, 0.9), Color(0.004, 0.004, 0.005, 0.85), Color(0.004, 0.004, 0.005, 0.0)]); _dim = g
	return _dim


func _process(_dt: float) -> void:
	for k in _shades.size():
		var foot := global_transform.affine_inverse() * ((legs[k].shin as Node3D).global_transform * Vector3(0, -0.38, 0)); _shades[k].position = Vector3(foot.x, 0.0, foot.z); _shades[k].modulate.a = 1.0 - smoothstep(0.04, 0.12, foot.y)


# --- the hauler --------------------------------------------------------------------------------

const SHOULDER := Vector3(0.98, 1.08, -1.04)
const ARM := 0.72
const FOREARM := 0.605
const HAND := 0.30
const HUB := 0.42
## Everything that rides on the springs. Wheels and their swing arms stay with the ground.
var rig: Node3D
var eye: MeshInstance3D
var ears: Array[MeshInstance3D] = []
var pulse: MeshInstance3D
## Each wheel stands in a node that steers; the wheel itself turns in that.
var steers: Array[Node3D] = []
var _links: Array[MeshInstance3D] = []
var _body: MeshInstance3D
## The bed tips back on its hinge, and the gate at its end falls open. Both stand at their hinges.
const HINGE := Vector3(0, 0.90, 1.50)
const GATE := Vector3(0, 0.885, 1.585)
var bed: MeshInstance3D
var gate: MeshInstance3D
var _rams: Array[MeshInstance3D] = []


func _hauler() -> void:
	rig = Node3D.new(); rig.name = "Body"; add_child(rig); _body = _part("H4_Body", rig); bed = _part("H4_Bed", rig, HINGE); gate = _part("H4_Gate", bed, GATE - HINGE); pulse = _part("H4_Pulse", rig, Vector3(0, 1.205, -1.345)); head = Node3D.new(); head.position = Vector3(0, 1.36, -0.92); head.scale = Vector3.ONE * 1.18; head.rotation_order = EULER_ORDER_YXZ; rig.add_child(head); _part("H4_Head", head); eye = _part("H4_Eye", head, Vector3(0, 0.283, -0.294))
	for s: float in [-1.0, 1.0]: ears.append(_part("H4_Ear" if s > 0.0 else "H4_EarL", head, Vector3(s * 0.292, 0.285, -0.08))); _name("H-4", bed, Vector3(s * 0.682, 1.035, 0.60) - HINGE, s * 90, 0.15)
	for z: float in [-0.72, 0.36, 1.18]:
		for s: float in [-1.0, 1.0]:
			var hub := Node3D.new(); hub.position = Vector3(s * 0.80, HUB, z); add_child(hub); steers.append(hub); wheels.append(_part("H4_Tyre", hub)); wheels[-1].rotation.x = wheels.size() * 2.4; _links.append(_part("H4_Link", self))
	for s: float in [-1.0, 1.0]:
		var a := {"side": s, "upper": _part("H4_Arm", rig), "fore": _part("H4_Fore", rig), "hand": _part("H4_Hand", rig), "cyl": _part("H4_Cyl" if _pieces.has("H4_Cyl") else "M1_Cyl", rig), "rod": _part("H4_Rod" if _pieces.has("H4_Rod") else "M1_Rod", rig), "claws": []}
		for k in 3: a.claws.append([_part("H4_Claw", rig), _part("H4_Tip", rig)])
		arms.append(a); reach(arms.size() - 1, Vector3(s * 0.72, 0.46, -1.78), Vector3(-s * 0.15, -0.85, -0.5), 0.55)
	for s: float in [-0.24, 0.24]: for k in 3: _rams.append(_part("H4_Ram%d" % k, rig, Vector3(s, 0, 0)))
	tip(0.0); settle()


## Where a place on the bed is, in the body's own space, tipped so far.
static func tipped(by: float) -> Transform3D: return Transform3D(Basis(), HINGE) * Transform3D(Basis(Vector3.RIGHT, by), Vector3.ZERO) * Transform3D(Basis(), -HINGE)


## Tip the bed, in radians. The gate opens until it carries on the slope of the floor.
func tip(by: float) -> void:
	bed.rotation.x = by; gate.rotation.x = smoothstep(0.02, 0.45, by) * PI / 2
	for k in _rams.size():
		var x := _rams[k].position.x; var from := Vector3(x, 0.78, 0.42); var to := tipped(by) * Vector3(x, 0.88, -0.05); var way := to - from; var far := way.length(); var on := way / far
		_rams[k].transform = Transform3D(_bone(from, to, Vector3.RIGHT).basis, from + on * maxf(0.0, far - 0.42) * (k % 3) * 0.5)


## Put a hand's grip at `to` (in the body's own space), pointing along `way`, 0 open to 1 shut. The elbow stands up and out.
func reach(k: int, to: Vector3, way: Vector3, shut: float) -> void:
	var a := arms[k]; var s: float = a.side; var from := SHOULDER * Vector3(s, 1, 1); way = way.normalized(); var wrist := to - way * HAND; var line := wrist - from; var far := clampf(line.length(), 0.30, (ARM + FOREARM) * 0.985); var n := line.normalized()
	var along := (ARM * ARM - FOREARM * FOREARM + far * far) / (2.0 * far); var off := sqrt(maxf(0.0, ARM * ARM - along * along)); var out := Vector3(s * 1.0, 0.68, 0.20); out = (out - n * out.dot(n)).normalized(); var elbow := from + n * along + out * off; wrist = from + n * far
	var hinge := out.cross(-n).normalized(); var upper := _bone(from, elbow, hinge); var fore := _bone(elbow, wrist, hinge); (a.upper as Node3D).transform = upper; (a.fore as Node3D).transform = fore
	var one := upper * Vector3(0, -0.175, -0.23); var two := fore * Vector3(0, -0.150, -0.23); (a.cyl as Node3D).transform = _bone(one, two, hinge) * _ram("H4_Cyl", 0.8); (a.rod as Node3D).transform = _bone(two, one, hinge) * _ram("H4_Rod", 0.7)
	var hand := _bone(wrist, wrist + way, hinge); (a.hand as Node3D).transform = hand
	for c in 3:
		var root := hand * Transform3D(Basis(Vector3.BACK, c * TAU / 3.0), Vector3.ZERO) * Transform3D(Basis(Vector3.RIGHT, lerpf(0.62, -0.42, shut)), Vector3(0, 0.098, -0.118)); (a.claws[c][0] as Node3D).transform = root; (a.claws[c][1] as Node3D).transform = root * Transform3D(Basis(Vector3.RIGHT, -lerpf(0.35, 0.95, shut)), Vector3(0, 0, -0.17))


static func _bone(from: Vector3, to: Vector3, hinge: Vector3) -> Transform3D:
	var z := (from - to).normalized(); var x := hinge - z * hinge.dot(z); x = x.normalized() if x.length_squared() > 0.0001 else z.cross(Vector3.UP).normalized(); return Transform3D(Basis(x, z.cross(x), z), from)


## Its own ram is as big as it was drawn, and one that is borrowed is made bigger, and shorter for its thickness.
static func _ram(own: String, short: float) -> Transform3D: return Transform3D() if _pieces.has(own) else Transform3D(Basis.from_scale(BORROWED * Vector3(1, 1, short)), Vector3.ZERO)


## Swing the wheels' arms to wherever the body has sunk or leaned to.
func settle() -> void:
	for k in _links.size(): var hub := steers[k].position; var s := signf(hub.x); var from := rig.transform * Vector3(s * 0.575, 0.60, hub.z + 0.30); var to := Vector3(s * 0.60, hub.y, hub.z); var way := from - to; _links[k].transform = Transform3D(_bone(from, to, Vector3.RIGHT).basis.scaled_local(Vector3(1, 1, way.length() / 0.33)), from)


## One set of lamps on one piece, on or off.
func light(on: bool, part: Node, what: String) -> void:
	for e in _lit: if e[0] == part and e[2] == what: (e[0] as MeshInstance3D).set_surface_override_material(e[1], lamp(what, on))
func body_lamps(on: bool) -> void: light(on, _body, "beam")
func tail_lamps(on: bool) -> void: light(on, gate, "lamp")


func _name(text: String, on: Node3D, at: Vector3, yaw: float, high: float, hue := Color(0.80, 0.78, 0.70, 0.9)) -> void:
	var l := Label3D.new(); l.text = text; l.font = load("res://assets/fonts/B612Mono-Bold.ttf"); l.font_size = 96; l.pixel_size = high / 96.0; l.shaded = true; l.outline_size = 0; l.modulate = hue; l.double_sided = false; l.position = at; l.rotation_degrees.y = yaw; on.add_child(l)


## Eyes and lamps open, or shut.
func wake(on: bool) -> void:
	for e in _lit: (e[0] as MeshInstance3D).set_surface_override_material(e[1], lamp(e[2], on))


## Where it is in its stride, 0 to 1, and how hard it is walking.
func pose(stride: float, effort: float) -> void:
	for k in legs.size():
		var l := legs[k]; var t := fposmod(stride + (0.0 if k in [0, 3] else 0.5), 1.0) * TAU; var swing := sin(t) * 0.38 * effort; var lift := maxf(0.0, cos(t)) * 0.5 * effort; var fold: float = 1.0
		(l.hip as Node3D).rotation.z = 0.05 * (1 if k % 2 else -1); (l.thigh as Node3D).rotation.x = -0.62 * fold + swing - lift * 0.5; (l.shin as Node3D).rotation.x = 1.16 * fold + lift
	for k in arms.size(): (arms[k].upper as Node3D).rotation = Vector3(-1.15 - 0.1 * k + 0.12 * sin(stride * TAU + k * PI) * effort, 0, 0); (arms[k].fore as Node3D).rotation = Vector3(1.75 + 0.15 * k, 0, 0)
