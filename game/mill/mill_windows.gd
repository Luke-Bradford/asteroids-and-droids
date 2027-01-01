class_name MillWindows
extends Node3D
## The cold windows: two strips of glass that frost as high as their line is cold, and the grips that share the cold out.
## tools/blender/stations.py has the same numbers. Places are on the machine: x along the wall, y up, z out of it.

const LEAN := 4.9
const GLASS_AT := 1.90
const GLASS := Vector2(0.40, 1.30)
const GRIP_AT := 0.95
## How far a grip comes out, and where its bar is from the wall when it is home.
const DRAWS := 0.27
const BAR := 0.115
## Where the third line split, and the way it blows.
const SPLIT := Vector3(1.0, 1.87, 0.06)
const JET := Vector3(-0.10, 0.42, 0.90)
## Frost at ten would stand this much of the way up the glass.
const TALL := 0.11
## Seconds away, and how far, before something comes to look at itself.
const AWAY := 25.0
const FAR := 16.0
## Seconds a print takes to fill in again.
const FILLS := 26.0
## Both frosts within their scratches: so long after, it is as good as done, and the machine says so with all it has.
const HOLDS := 1.4
var _held := 0.0
var _good := 0.0
signal held

var hall: MillHall
var grips: Array[MeshInstance3D] = []
var panes: Array[ShaderMaterial] = []
var _out: Array[float] = [0.0, 0.0, 0.0]
var _live := 0.0
var _hand := 0.0
var _gone := 0.0


## A place on the front of the wall, `out` from it.
static func face(x: float, y: float, out := 0.0) -> Transform3D:
	var b := Basis(Vector3.RIGHT, deg_to_rad(-LEAN)); return Transform3D(b, Vector3(x, y, 0.02 - (y - 0.60) * tan(deg_to_rad(LEAN))) + b.z * out)
static func _placed(t: Transform3D) -> Transform3D: var b := MillMap.basis_of("coolant"); return Transform3D(b * t.basis, MillMap.place("coolant", t.origin))


func build(on: MillHall) -> void:
	hall = on
	for k in 3:
		var g := hall.put("Grip", Vector3.ZERO, 0, true); g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; g.transform = _placed(face(k - 1.0, GRIP_AT)); grips.append(g)
	for k in 2:
		var q := QuadMesh.new(); q.size = GLASS + Vector2(0.02, 0.02); var m := ShaderMaterial.new(); m.shader = load("res://mill/window.gdshader"); m.set_shader_parameter("grain", Hall._dirt()); m.set_shader_parameter("feathers", load("res://mill/frost.png")); m.set_shader_parameter("size", q.size); m.set_shader_parameter("odd", k * 0.37 + 0.11); m.set_shader_parameter("mark", MillSim.MARKS[k] * TALL)
		var pane := MeshInstance3D.new(); pane.mesh = q; pane.material_override = m; pane.transform = _placed(face(k - 1.0, GLASS_AT, 0.012)); pane.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; pane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(pane); panes.append(m)
	# Where the split line emptied itself, once, over the deck.
	var fan := QuadMesh.new(); fan.size = Vector2(1.5, 1.9); fan.orientation = PlaneMesh.FACE_Y; var s := StandardMaterial3D.new(); s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.albedo_color = Color(0.55, 0.56, 0.55, 0.34); s.albedo_texture = MillView._puff(); s.roughness = 1.0; var f := MeshInstance3D.new(); f.mesh = fan; f.material_override = s; f.position = MillMap.place("coolant", Vector3(0.95, 0.014, 1.0)); f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(f)


## The middle of a grip's bar, in the hall.
func bar_at(k: int) -> Vector3: return grips[k].to_global(Vector3(0, 0, BAR))


func follow(sim: MillSim, ear: Vector3, clock: float, dt: float) -> void:
	_live = move_toward(_live, 1.0 if sim.live("coolant") else 0.0, dt * 1.2)
	for k in 3: _out[k] = lerpf(_out[k], sim.valves[k] / MillSim.PULLS * DRAWS, minf(1.0, dt * 14.0)); grips[k].visible = k > 0 or sim.lacks("coolant") == ""; grips[k].transform = _placed(face(k - 1.0, GRIP_AT, _out[k]))
	for k in 2:
		# A pump that sticks makes the frost shiver.
		var h := sim.frost[k] + (sin(clock * 21.0 + k) * 0.4 * sim.stuck("coolant") if sim.frost[k] > 0.2 else 0.0); panes[k].set_shader_parameter("level", h * TALL); panes[k].set_shader_parameter("live", _live)
	var was := _held; _held = minf(_held + dt, HOLDS) if sim.cool() else 0.0; if was < HOLDS and _held >= HOLDS and clock > 4.0: held.emit()
	_good = move_toward(_good, 1.0 if _held >= HOLDS else 0.0, dt * 1.4); for m in panes: m.set_shader_parameter("good", _good)
	_touched(sim, ear, dt)


## Once, when the hall has been lit and you come back from far off, somebody has put a hand to the glass.
func _touched(sim: MillSim, ear: Vector3, dt: float) -> void:
	var off := ear.distance_to(MillMap.MACHINES.coolant.at); _gone = _gone + dt if off > FAR and sim.cool() else 0.0
	if _gone > AWAY and sim.flags.has("hall") and not sim.flags.has("hand"): sim.flags.hand = true; _hand = 1.0
	if off < 6.0 and _hand > 0.0: _hand = maxf(0.0, _hand - dt / FILLS)
	panes[0].set_shader_parameter("hand", _hand)
