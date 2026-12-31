class_name MillLine
extends Node3D
## The line that is carried, as it is seen and heard: its reel, the jib, the line itself wherever it runs, and the foot on its end.
## What is so of it is MillReel's business.

## How many rings the line is bent at.
const RINGS := 96
const SIDES := 7
## How far it hangs in curves for each metre of it while there is slack in it, and how slowly those move.
const LOOSE := 0.045
const SWAYS := 0.23
## The middle of the drum from the reel's foot, and how big round it is with the line on it.
const DRUM := Vector3(0, 0.76, 0)
const ROUND := 0.29
## Where the line is bound to the foot, in the foot's own space.
const SPLICE := Vector3(0, 0.39, 0)

var game: MillGame
var _foot: MeshInstance3D
var _drum: MeshInstance3D
var _wound := -1.0
var _run := MeshInstance3D.new()
var _skin := ShaderMaterial.new()
var _state := [-1, false]
var _bow := Vector3.ZERO
var _clock := 0.0
var _hums := 0.0


func setup(g: MillGame) -> void:
	game = g; MillSolid.like(_put("Reel", MillReel.AT)); _put("Jib", MillReel.AT); _put("LinePlate", MillReel.AT + Vector3(0.036, 1.36, 0)).rotation_degrees.y = -90.0 # which is held as a line is, and not bumped into: who pushes off from it goes clear
	_drum = _put("Drum", MillReel.AT + DRUM, true); _foot = _put("Foot", MillReel.GRIP, true); _skin.shader = preload("res://mill/carried.gdshader"); _run.mesh = _tube(); _run.material_override = _skin; _run.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _run.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_run.custom_aabb = AABB(MillReel.EYE - Vector3.ONE * (MillReel.LONG + 6.0), Vector3.ONE * (MillReel.LONG + 6.0) * 2.0); add_child(_run)
	var l := OmniLight3D.new(); l.light_color = Color(1.0, 0.62, 0.32); l.light_energy = 0.45; l.omni_range = 5.0; l.position = MillReel.EYE + Vector3(-0.5, 0.45, 0); l.light_specular = 0.2; add_child(l)
	var w := SpotLight3D.new(); w.light_color = Color(1.0, 0.80, 0.58); w.light_energy = 1.6; w.spot_range = 4.5; w.spot_angle = 62; w.spot_attenuation = 1.2; w.position = MillReel.AT + Vector3(-0.10, 1.80, 0); w.rotation_degrees = Vector3(-76, 90, 0); w.light_specular = 0.3; add_child(w)
	var s := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(2, 2); s.mesh = q; var m := ShaderMaterial.new(); m.shader = preload("res://mill/glint.gdshader"); s.material_override = m; s.position = MillReel.EYE + Vector3(-0.36, 0.09, 0); s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; s.extra_cull_margin = 4.0; add_child(s); _state = [g.sim.reel.by, g.sim.reel.fast]; show_as(0.0)


func _put(name: String, at: Vector3, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, 0.0, moves); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = MillRock.SHADE; m.reparent(self, false); return MillRock.dress(m)


static func _tube() -> ArrayMesh:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in RINGS + 1: for j in SIDES + 1: s.set_uv(Vector2(float(j) / SIDES, float(k) / RINGS)); s.set_normal(Vector3.UP); s.add_vertex(Vector3(j, 0, k))
	for k in RINGS: for j in SIDES: var a := k * (SIDES + 1) + j; var up := SIDES + 1; for n: int in [a, a + 1, a + up, a + 1, a + up + 1, a + up]: s.add_index(n)
	return s.commit()


func step(_dt: float) -> void: pass


## It has gone out to fetch somebody.
func _sent() -> bool: return game.floats.jets.brought == MillJets.LINE and game.sim.reel.is_home()
## Where the end of it is just now.
func _end() -> Vector3:
	var r := game.sim.reel; if _sent(): return game.floats.middle()
	if r.by < 0: return r.end
	return game.floats.middle() if game.floats.tied() else game.net.mate.waist() if game.net != null else r.hand


func show_as(dt: float) -> void:
	_clock += dt; var r := game.sim.reel; var now := [r.by, r.fast]; var end := _end(); var home := r.is_home() and not _sent()
	if now != _state: game.air.at("clank%d" % randi_range(1, 3) if r.fast else "servo", end if r.fast or home else MillReel.GRIP, 0.5, 1.3 if r.fast else 0.8, 14.0); _state = now
	_foot.visible = r.by < 0; var at := game.rock.ground.position; game.rock.skin.set_shader_parameter("bitten", Vector4(end.x - at.x, end.y - at.y, end.z - at.z, 1.0 if r.fast else 0.0))
	if home: _foot.transform = Transform3D(Basis(Vector3.BACK, PI), MillReel.GRIP + Vector3(-0.02, 0.04, 0)); _bow = Vector3(0, -0.25, 0); _lay(MillReel.EYE, _foot.transform * SPLICE, dt); return
	var mine := game.floats.tied(); var held := game.floats.rope if mine and game.floats.on >= 0.0 and game.floats.rope not in [MillTender.ROPE, MillReel.JIB] else null
	var from := MillReel.EYE; var to := held.b if held != null else (_sits(end) if r.fast else end); var far := from.distance_to(to); var want := Vector3.ZERO
	if r.fast: want = Vector3(0, -MillReel.SLACK * far, 0)
	elif held == null and end.x < 32.0: want = Vector3(0, -0.05 * far, 0) # over the deck it has weight
	elif held == null: want = Vector3(sin(_clock * SWAYS), cos(_clock * SWAYS * 0.7), sin(_clock * SWAYS * 0.4 + 1.0)) * LOOSE * far * clampf((MillReel.LONG - far) / 20.0, 0.0, 1.0)
	_bow = _bow.lerp(want, 1.0 - exp(-dt * (2.5 if held == null else 8.0))) if dt > 0.0 else want
	_lay(from, to, dt)
	if r.fast: _foot.transform = _sat
	elif r.by < 0: _foot.transform = Transform3D(Basis(Quaternion(Vector3.UP, (from - end).normalized())) if far > 0.05 else Basis.IDENTITY, end)
	# It is felt running out, or home.
	_hums -= dt; if (r.by >= 0 and not r.fast or r.by < 0 and not r.fast) and _hums <= 0.0 and end.distance_to(_was) > 0.5: _hums = 0.8; game.air.at("click", MillReel.AT + Vector3(0, 0.8, 0), 0.25, 0.7, 12.0); _was = end


var _was := MillReel.EYE


## The foot where it has taken hold, worked out once for each place: its toes sunk to where they broke in. Where its ring is.
var _sat := Transform3D.IDENTITY
var _at := Vector3.INF
var _firm := false
func _sits(end: Vector3) -> Vector3:
	var firm := game.rock.solid_at(end); if end != _at or firm != _firm: _at = end; _firm = firm; var l := game.rock.lie(end, 0.30); _sat = Transform3D(Basis(Quaternion(Vector3.UP, l[1])) if l[1].y > -0.999 else Basis(Vector3.RIGHT, PI), l[0] - l[1] * 0.012)
	return _sat * SPLICE


## Draw it from here to there, and turn the drum by as much as has run off it.
func _lay(from: Vector3, to: Vector3, dt: float) -> void:
	var far := from.distance_to(to); _skin.set_shader_parameter("from", from); _skin.set_shader_parameter("to", to); _skin.set_shader_parameter("bow", _bow); _skin.set_shader_parameter("metres", far)
	if _wound < 0.0: _wound = far
	var now := move_toward(_wound, far, 14.0 * dt); _drum.rotation.z = wrapf(_drum.rotation.z - (now - _wound) / ROUND, -PI, PI); _wound = now
