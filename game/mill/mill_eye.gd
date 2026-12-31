class_name MillEye
extends CanvasLayer
## What the player sees by: a machine's camera, old and good. The lens and the sensor are one pass over the picture and under every word on it
## (eye.gdshader). What a bright light does to it is the engine's own work, told how: the glow round it goes by the dust and scratches on the
## front glass, and the iris takes a moment over a change of light.

## Under this lies the ice on the glass, and over it every word: see MillHud.
const LAYER := 2
## How bright the whole picture has to be on average before the iris starts to close, and where it stops: from open to two thirds of open and no
## further. It never opens wider than the place was lit for, so the dark stays dark.
const OPEN := 0.050
const SHUT := 0.074
## The engine counts a hundred of its sensitivity as this much light.
const A_HUNDRED := 0.125
## How quickly it follows, in shares of the way to the light there is each second. It is stopped long before it gets there, so this is slower than it
## sounds: half a second over a floodlight, a second or two over a lit hall.
const QUICK := 0.4
## What the iris is given back where a place is known to be bright, so that once it has settled things look as they were lit to.
const GIVES := Vector2(1.17, 1.45)
## The noise is new this often, however fast the pictures come.
const RATE := 60.0
## Different bodies, different eyes, and the lance's own: bulge, colours parting, corners, noise.
const EYES := {
	"walker": [0.050, 0.0011, 0.24, 0.020],
	"climber": [0.095, 0.0016, 0.32, 0.026],
	"lance": [0.012, 0.0005, 0.42, 0.030],
}

## The glow the engine puts round what is too bright, as the halls have it and as this has it: how much in all, from how bright, and how much of
## each width, narrow to wide. Most of it lies close round the lamp, and a little goes a long way over the glass.
const HALO := {"glow_intensity": [0.38, 1.00], "glow_hdr_threshold": [1.4, 0.95]}
const WIDTHS: Array[float] = [0.9, 1.4, 1.0, 0.5, 0.30, 0.22, 0.09]

## A camera takes white for white: under the hall's lamps, all of one yellow, it gives red a little less and blue a little more, and what was painted
## grey, green and cream can be told apart. How much, as the curve each is bent by, and in how many steps it finds its way there.
const WHITE := Vector3(0.92, 1.0, 1.15)
const STEPS := 12
## In open sunlight nothing hangs in the way and nothing is grey: what lies full in it all but burns out. How far what is bright is pushed up, and
## between which tones that sets in.
const GLARE := 0.55
const SETS_IN := Vector2(0.55, 0.90)

var much := 1.0
var _balance: Dictionary[Vector2i, GradientTexture1D] = {}
var _step := Vector2i(-1, -1)
var _plain: Array[float] = []
var _glass := ColorRect.new()
var _lens := ShaderMaterial.new()
var _iris := CameraAttributesPractical.new()
var _world: WorldEnvironment
var _which := ""
var _beat := 0.0


func setup(world: WorldEnvironment) -> void:
	_world = world; layer = LAYER; _lens.shader = preload("res://mill/eye.gdshader"); _glass.material = _lens; _glass.set_anchors_preset(Control.PRESET_FULL_RECT); _glass.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(_glass)
	_iris.auto_exposure_enabled = true; _iris.auto_exposure_scale = OPEN; _iris.auto_exposure_speed = QUICK; _iris.auto_exposure_min_sensitivity = OPEN / A_HUNDRED * 100.0; _iris.auto_exposure_max_sensitivity = SHUT / A_HUNDRED * 100.0


## How much of it there is, 0 to 1, and how well it is drawn. At nothing the picture is left exactly as it was.
func tune(share: float, quality: int) -> void:
	much = share; visible = much > 0.0; _lens.set_shader_parameter("much", much); _lens.set_shader_parameter("fine", quality > 0); _which = ""
	var e := _world.environment; if _plain.is_empty(): for k in WIDTHS.size(): _plain.append(e.get_glow_level(k))
	for k in WIDTHS.size(): e.set_glow_level(k, lerpf(_plain[k], WIDTHS[k], much))
	for what: String in HALO: e.set(what, lerpf(HALO[what][0], HALO[what][1], much))
	e.glow_map = preload("res://mill/eye_glass.hdr") if visible else null; e.glow_map_strength = much
	_world.camera_attributes = _iris if visible else null


## How far the light a place is set for is to be raised, for the iris to take back down.
func gives(lit: float, crew: float) -> float: return lerpf(1.0, lerpf(lerpf(1.0, GIVES.x, lit), GIVES.y, crew), much)


## How far it has made up its mind that the light here is yellow, 0 to 1.
func balances(white: float, glare: float) -> void:
	var k := Vector2i(roundi(white * STEPS), roundi(glare * STEPS)); if k == _step: return
	if not _balance.has(k): _balance[k] = _curve(Vector3.ONE.lerp(WHITE, k.x / float(STEPS)), GLARE * k.y / STEPS)
	_step = k; _world.environment.adjustment_color_correction = _balance[k] if k != Vector2i.ZERO else null


static func _curve(by: Vector3, glare: float) -> GradientTexture1D:
	var g := Gradient.new(); var at := PackedFloat32Array(); var to := PackedColorArray()
	for k in 33:
		var x := k / 32.0; var up := x + glare * (1.0 - x) * smoothstep(SETS_IN.x, SETS_IN.y, x)
		at.append(x); to.append(Color(pow(up, 1.0 / by.x), pow(up, 1.0 / by.y), pow(up, 1.0 / by.z)))
	g.offsets = at; g.colors = to; var t := GradientTexture1D.new(); t.width = 256; t.gradient = g; return t


func show_as(which: String, dt: float) -> void:
	if not visible: return
	_beat += dt * RATE; _lens.set_shader_parameter("beat", int(_beat) & 0xFFFFFF)
	if which == _which: return
	_which = which; var e: Array = EYES[which]; for k in 4: _lens.set_shader_parameter(["bulge", "parts", "dims", "noise"][k], e[k])
