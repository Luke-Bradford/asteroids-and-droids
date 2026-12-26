class_name MillBoats
extends Node3D
## The boats left on the rocks, to look at. Those on a rock the ship is beside are things like any other. The rest are only seen,
## a long way off, by the lamp on each. See MillPick.

## Seconds from one blink to the next, and how much of that it is lit.
const EVERY := 2.6
const LIT := 0.35
## Metres off beyond which a lamp is drawn bigger, so that it is still a speck and not nothing.
const SPECK := 55.0
const LOOKS := 0.3

static var _bulb: SphereMesh
static var _shines: StandardMaterial3D

var game: MillGame
## What stands on each rock the ship is not beside: {rock: node}, and which things those were.
var _on := {}
var _of := {}
var _wait := 0.0


func setup(g: MillGame) -> void: game = g; look()


## See that what lies on every rock is there to be seen, and nothing that no longer does.
func look() -> void:
	var now := {}
	for id: int in game.sim.items:
		var k := MillPick.rock_of(game.sim.items[id].where)
		if k >= 0: now[k] = now.get(k, []) + [id]
	for k: int in _on.keys(): if now.get(k, []) != _of[k]: (_on[k] as Node).queue_free(); _on.erase(k); _of.erase(k)
	for k: int in now: if not _on.has(k): _on[k] = _built(now[k]); _of[k] = now[k]
	_follow()


func _built(ids: Array) -> Node3D:
	var on := Node3D.new(); add_child(on)
	for id: int in ids:
		var i: Dictionary = game.sim.items[id]; var m: MeshInstance3D
		if i.has("steel"): m = MeshInstance3D.new(); m.mesh = SteelMesh.build(i.steel); on.add_child(m); lamps(m, i.steel); for s in m.mesh.get_surface_count(): m.set_surface_override_material(s, Hall.paint(m.mesh.surface_get_material(s).resource_name, true, 0.25, false))
		else: m = game.view.hall.put(i.kind, Vector3.ZERO, 0, true); m.reparent(on, false)
		m.transform = Transform3D(Basis(i.turn as Quaternion), i.at); m.layers = MillRock.ADRIFT; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	return on


## The lamps on a piece of steel that are still lit: one at the far end of each mast that has not lost it.
static func lamps(on: Node3D, steel: Dictionary) -> void:
	for p: Dictionary in steel.parts:
		if p.p != "mast" or not p.full or p.run + p.l * 0.5 < MillPick.MAST * 0.5 - 0.05: continue
		if _bulb == null:
			_bulb = SphereMesh.new(); _bulb.radius = 0.055; _bulb.height = 0.11; _shines = StandardMaterial3D.new(); _shines.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; _shines.albedo_color = Color(6.0, 0.9, 0.35)
		var b := MeshInstance3D.new(); b.mesh = _bulb; b.material_override = _shines; b.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; b.position = p.at + p.turn * Vector3(p.l * 0.5 + 0.07, 0, 0); b.add_to_group("boat_lamps"); on.add_child(b)
		var l := OmniLight3D.new(); l.light_color = Color(1.0, 0.28, 0.12); l.omni_range = 2.6; l.light_energy = 2.0; l.position = p.turn * Vector3(0.12, 0, 0); l.distance_fade_enabled = true; l.distance_fade_begin = 120.0; l.distance_fade_length = 30.0; b.add_child(l)


func _follow() -> void: for k: int in _on: (_on[k] as Node3D).transform = game.rock.lies(k)


## Each drawn frame.
func show_as(dt: float) -> void:
	_wait -= dt; if _wait <= 0.0: _wait = LOOKS; look()
	_follow(); var eye := game.camera.global_position
	for b: MeshInstance3D in get_tree().get_nodes_in_group("boat_lamps"):
		# No two in time.
		b.visible = fmod(game._clock + float(b.get_instance_id() % 1000) * 0.0026, EVERY) < LIT; if b.visible: b.scale = Vector3.ONE * maxf(1.0, eye.distance_to(b.global_position) / SPECK)
