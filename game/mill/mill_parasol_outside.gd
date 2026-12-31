class_name MillParasolOutside
extends Node3D
## What hangs behind the Parasol's deck, and the burning edge of her shade, as whoever is not on her deck sees them. In her own metres, from the foot
## of the stem, up being towards the sun. Made by tools/blender/parasol_hull.py, painted by tools/parasol_skin.py; the light on it is told here, for it
## is not the engine's: she is in her own shadow, and is lit by what gets round and through it.

const PATH := "res://assets/models/parasol_hull/parasol_hull.glb"
const SKIN := "res://assets/textures/parasol_hull/"
## Her deck as tools/parasol_plan.py has it from afar: where the road goes, and what the light and the boots did.
const FAR := "res://assets/models/parasol_ground/far.png"
## Her own shaders work out what the shaft does, so the lamp that is the shaft for all that is on the deck passes her by. And what the engine lights on
## the deck, as long as it is seen from here: her own shaft lights it, and not the ship's sun.
const LAYER := 1 << 15
const LEE := 1 << 18
const SMALL := "Small"
const FINE := "Fine"
## What stands for what others draw when somebody is on her deck.
const COPY := "Copy"
## How far off the small pieces and the thin ones are still drawn.
const SMALL_SEEN := 900.0
const FINE_SEEN := 450.0
## Paint: colour as light has it, how it shines, how much of it is metal, and what else is told to its shader.
const PAINTS := {
	"quilt": [Color(0.74, 0.73, 0.69), 0.34, 0.0, {"quilted": 1.0, "cell": Vector2(1.25, 1.14), "plate": Vector2(5.0, 4.56), "seam": 0.05, "tilt": 0.03, "rubs": 0.0, "burns": Color(0.62, 0.44, 0.27)}],
	"hull": [Color(0.60, 0.595, 0.56), 0.45, 0.0, {"plate": Vector2(9.2, 3.4), "cell": Vector2(1.15, 3.4), "bow": 0.05, "tilt": 0.0, "uneven": 0.35, "burns": Color(0.74, 0.60, 0.42)}],
	"under": [Color(0.115, 0.118, 0.116), 0.40, 0.2, {"plate": Vector2(6.0, 2.5), "bow": 0.07}],
	"frame": [Color(0.145, 0.146, 0.142), 0.44, 0.3, {"bow": 0.0}],
	"strut": [Color(0.36, 0.36, 0.345), 0.45, 0.1, {"blotch": 0.12}],
	"steel": [Color(0.42, 0.415, 0.40), 0.62, 0.85, {"bow": 0.0}],
	"tank": [Color(0.55, 0.545, 0.525), 0.50, 0.40, {"plate": Vector2(3.6, 4.6), "bow": 0.02, "tilt": 0.03, "crumple": 0.5}],
	"bell": [Color(0.24, 0.215, 0.20), 0.55, 0.7, {"plate": Vector2(9.0, 80.0), "bow": 0.0, "ribs": 0.42}],
	"door": [Color(0.135, 0.170, 0.172), 0.42, 0.0, {"blotch": 0.16}],
	"bare": [Color(0.50, 0.49, 0.47), 0.60, 0.55, {"blotch": 0.14}],
	"pipe": [Color(0.36, 0.355, 0.34), 0.55, 0.5, {"plate": Vector2(6.0, 90.0), "bow": 0.0}],
	"lag": [Color(0.55, 0.535, 0.49), 0.2, 0.0, {"bow": 0.0}],
	"fin": [Color(0.030, 0.030, 0.033), 0.36, 0.0, {"plate": Vector2(12.6, 2.1), "cell": Vector2(4.2, 2.1), "ribs": 0.14, "bow": 0.02, "rubs": 0.0, "burns": Color(2.2, 1.9, 1.5)}],
	"black": [Color(0.014, 0.014, 0.015), 0.25, 0.0, {"rubs": 0.0}],
	"slat": [Color(0.72, 0.715, 0.70), 0.80, 0.95, {}],
	"grip": [Color(0.40, 0.030, 0.018), 0.45, 0.0, {"handled": 0.6}],
	"cloth": [Color(0.150, 0.160, 0.155), 0.06, 0.0, {"blotch": 0.12}],
	"webbing": [Color(0.42, 0.385, 0.31), 0.10, 0.0, {"blotch": 0.12}],
	"paddle": [Color(0.62, 0.60, 0.54), 0.5, 0.0, {}],
	"board": [Color(0.24, 0.235, 0.22), 0.35, 0.2, {}],
	"strap": [Color(0.20, 0.185, 0.155), 0.15, 0.0, {}],
	"rubber": [Color(0.026, 0.026, 0.026), 0.25, 0.0, {}],
	"hose": [Color(0.27, 0.262, 0.245), 0.4, 0.3, {"ribs": 0.05}],
	"rope": [Color(0.46, 0.43, 0.36), 0.15, 0.0, {}],
	"rail": [Color(0.46, 0.45, 0.42), 0.5, 0.4, {"handled": 0.5}],
	"glass": [Color(0.010, 0.012, 0.013), 0.88, 0.0, {}],
	"deck": [Color(0.60, 0.585, 0.545), 0.12, 0.0, {"quilted": 1.0, "ground": 1.0, "cell": Vector2(0.6, 0.6), "plate": Vector2(2.4, 2.4), "seam": 0.03, "tilt": 0.02, "rubs": 0.0, "burns": Color(0.42, 0.235, 0.115)}],
	"pale": [Color(0.60, 0.585, 0.545), 0.12, 0.0, {"quilted": 1.0, "ground": 1.0, "cell": Vector2(0.6, 0.6), "plate": Vector2(2.4, 2.4), "seam": 0.03, "tilt": 0.02, "rubs": 0.0, "burns": Color(0.42, 0.235, 0.115)}],
	"cape": [Color(0.58, 0.56, 0.52), 0.38, 0.35, {"quilted": 0.0, "plate": Vector2(14.0, 3.0), "seam": 0.02, "bow": 0.10, "cell": Vector2(1.7, 1.1), "frames": 0.0, "crumple": 3.0, "rubs": 0.0, "slack": 0.32, "burns": Color(0.50, 0.29, 0.14)}],
}
## Her one lamp: where it is and which way it shines, in the model, and how bright its glass is and the point of it from far off.
const LAMP_AT := Vector3(4.89, -2.03, -27.73)
const LAMP_TO := Vector3(-0.327, -0.725, 0.538)
const LAMP_COLOUR := Color(1.0, 0.74, 0.45)
const GLASS := 6.0
const POINT := 9.0
## The sun as the lamp in the shaft has it on her deck, and how much of that is thrown about: off the shade when all of the light lies on what is
## hers, and when none does; and off the ship behind, when it lies on her stern.
const SUN := 9.0
const SHADE := 2.5
const NEVER := 0.40
const STERN := 0.65
const ALWAYS := 0.35
## An eye that has a lamp's light on something near stops down for that, and all that is lit by less goes dark round it: how much of it is left, and
## between how near and how far off her that is. Then too the lamp's shadows of her handholds are worth drawing.
const HELD := 0.30
const HOLDS := Vector2(9.0, 34.0)
## All of her behind the deck, about.
const BULK := AABB(Vector3(-32, -36, -52), Vector3(80, 34, 108))
## The rim: how wide the front skin's hem stands out past the others, at the most and the least, and how much brighter it is by the tear, where that
## skin has let go of the rest. Then how many pieces it is drawn in.
const HEM := Vector2(0.16, 0.27)
const BY_TEAR := 2.4
const SPREAD := 0.30
const PIECES := 720
## Where the hem has come right away and hangs out in the sun: about where round the rim, how wide, how long, and how far it has curled back.
const LOOSE: Array = [[0.02, 0.17, 2.0, 0.9], [-0.42, 0.12, 1.4, 1.2], [1.9, 0.14, 1.5, 0.8], [-2.6, 0.10, 1.1, 0.4], [-1.05, 0.15, 1.7, 0.6]]
## Where two widths of film have come apart along a seam: how far out, about where round, and over how many metres.
const SEAMS: Array = [[33.0, 0.62, 13.0], [45.0, -0.55, 9.0], [51.0, 2.3, 16.0], [27.0, -2.2, 6.0]]

static var _pieces: Array[Mesh] = []
static var _names: Array[String] = []

var turns := Node3D.new()
var _skins := {}
var _copies: Array[Node3D] = []
## What throws a shadow by a lamp that is near.
var _throws: Array[GeometryInstance3D] = []
var _lit := false
var _tear: MeshInstance3D
var _laced := -1.0
var _holed := -1


func _init() -> void:
	if _pieces.is_empty():
		var from := (load(PATH) as PackedScene).instantiate()
		for n in from.find_children("*", "MeshInstance3D", true, false): _pieces.append((n as MeshInstance3D).mesh); _names.append(String(n.name))
		from.free()
	for k in _pieces.size(): _piece(_names[k], _pieces[k])
	add_child(turns); var rim := _hang(_ribbon(_rim()), 0.0).material_override as ShaderMaterial; rim.set_shader_parameter("over", 6.0); rim.set_shader_parameter("ahead", 1.0); _hang(_ribbon(_parted()), -0.05, 2.0); _tear = _hang(ArrayMesh.new(), 0.1, 5.0, Vector2(70, 220)); _tear.custom_aabb = AABB(Vector3(-60, -1, -60), Vector3(120, 2, 120)); _loose()


func _plain(m: GeometryInstance3D) -> void: m.layers = LAYER; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED


func _piece(what: String, mesh: Mesh) -> void:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.name = what; _plain(m); var kind := SMALL if what.ends_with(SMALL) else FINE if what.ends_with(FINE) else ""
	for k in mesh.get_surface_count(): m.set_surface_override_material(k, _skin(mesh.surface_get_material(k).resource_name, kind))
	if kind != "": m.visibility_range_end = SMALL_SEEN if kind == SMALL else FINE_SEEN; m.visibility_range_end_margin = 20.0
	if what.begins_with("Glint"): m.extra_cull_margin = 40.0
	if what.begins_with(COPY) or what.begins_with("Glint"): _copies.append(m)
	add_child(m); if what.begins_with(COPY) or what.begins_with("Glint") or what.begins_with("Signs"): return
	if kind != FINE: _throws.append(m); return
	# What is drawn thinner than a dot is let through, and what is let through throws nothing: the same again throws it.
	var solid := MeshInstance3D.new(); solid.mesh = mesh; solid.layers = LAYER; solid.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; solid.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; solid.material_override = StandardMaterial3D.new(); solid.visible = false; add_child(solid); _throws.append(solid)


## Somebody's lamp is near enough to her for that.
func _near(yes: bool) -> void:
	if yes == _lit: return
	_lit = yes; for m in _throws: if m.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY: m.visible = yes
	for m in _throws: if m.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY: m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if yes else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _skin(what: String, kind: String) -> Material:
	var key := what + kind; if _skins.has(key): return _skins[key]
	var m := ShaderMaterial.new(); _skins[key] = m
	if what.begins_with("glint"): m.shader = load("res://kit/harrow_glint.gdshader"); m.set_shader_parameter("colour", LAMP_COLOUR); m.set_shader_parameter("strong", POINT); return m
	if what == "lamp": var l := StandardMaterial3D.new(); l.albedo_color = Color(0.3, 0.3, 0.28); l.emission_enabled = true; l.emission = LAMP_COLOUR; l.emission_energy_multiplier = GLASS; _skins[key] = l; return l
	var set := func(p: String, v: Variant) -> void: m.set_shader_parameter(p, v)
	for t: Array in [["in_", MillGlare.IN], ["out_", MillGlare.OUT], ["wide", MillGlare.WIDE], ["hole", MillGlare.HOLE], ["high", MillGlare.HIGH], ["blurs", MillGlare.BLURS], ["sun", SUN], ["lamp_at", LAMP_AT], ["lamp_to", LAMP_TO.normalized()]]: set.call(t[0], t[1])
	if what == "marks": m.shader = load("res://kit/parasol_hull_marks.gdshader"); set.call("marks", load(SKIN + "marks.png")); set.call("paint", Color(0.055, 0.062, 0.068).linear_to_srgb()); return m
	var s: Array = PAINTS[what]; m.shader = load("res://kit/%s.gdshader" % ("parasol_film" if what == "cape" else "parasol_hull" + {"": "", SMALL: "_small", FINE: "_fine"}[kind]))
	set.call("paint", (s[0] as Color).linear_to_srgb()); set.call("gloss", s[1]); set.call("metal", s[2])
	if s[3].has("burns"): var b: Color = s[3].burns; set.call("burns", Vector3(b.r, b.g, b.b))
	if kind == FINE: return m
	set.call("scan", load(Harrow.SKIN + "scan.jpg")); set.call("nor", load("res://assets/textures/blue_metal_plate/nor.jpg")); set.call("grime", Hall._dirt())
	if s[3].has("ground"): set.call("from_afar", load(FAR))
	if kind == "": set.call("page", Pages.read(SKIN + "page.webp")); set.call("lamplight", Pages.read(SKIN + "light.webp"))
	for p: String in s[3]: if p != "burns": set.call(p, s[3][p])
	return m


## --- the edge of her shade

func _hang(mesh: Mesh, up: float, strong := 8.0, near := Vector2.ZERO) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.position.y = MillGlare.HIGH + up; var p := ShaderMaterial.new(); p.shader = load("res://kit/parasol_edge.gdshader"); p.set_shader_parameter("strong", strong); p.set_shader_parameter("near", near); m.material_override = p; m.extra_cull_margin = 4.0; _plain(m); turns.add_child(m); return m


## Ribbons along some lines: each a list of [where, how wide, how bright], one after another.
static func _ribbon(lines: Array) -> ArrayMesh:
	var at := PackedVector3Array(); var run := PackedVector3Array(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); var by := PackedInt32Array()
	for l: Array in lines:
		var along := 0.0
		for i in l.size():
			var way: Vector3 = ((l[mini(i + 1, l.size() - 1)][0] as Vector3) - (l[maxi(i - 1, 0)][0] as Vector3)).normalized(); if i > 0: along += (l[i][0] as Vector3).distance_to(l[i - 1][0])
			if i > 0: var a := at.size(); by.append_array([a - 2, a - 1, a, a - 1, a + 1, a])
			for s in 2: at.append(l[i][0]); run.append(way); uv.append(Vector2(along, s * 2 - 1)); uv2.append(Vector2(l[i][1], l[i][2]))
	var m := ArrayMesh.new(); if at.is_empty(): return m
	var all := []; all.resize(Mesh.ARRAY_MAX); all[Mesh.ARRAY_VERTEX] = at; all[Mesh.ARRAY_NORMAL] = run; all[Mesh.ARRAY_TEX_UV] = uv; all[Mesh.ARRAY_TEX_UV2] = uv2; all[Mesh.ARRAY_INDEX] = by; m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all); return m


static func _noise(often: float) -> FastNoiseLite: var n := FastNoiseLite.new(); n.seed = 7; n.frequency = often; n.fractal_octaves = 3; return n


## All the way round: the front skin stands a little past the others, and the light comes through its hem. Where it is folded under there is less of it.
static func _rim() -> Array:
	var n := _noise(0.035); var line := []
	for i in PIECES + 1:
		var a := TAU * i / PIECES; var at := Vector3(cos(a), 0, sin(a)) * (MillGlare.OVER + 0.05); var much := clampf(n.get_noise_3dv(at) * 1.3 + 0.5, 0.0, 1.0); var off := absf(wrapf(a, -PI, PI)); var near := exp(-pow(off / SPREAD, 2.0))
		line.append([at + Vector3(0, n.get_noise_3dv(at * 2.0 + Vector3(90, 0, 0)) * 0.25, 0), lerpf(HEM.x, HEM.y, much) * (1.0 + near * 0.6), lerpf(0.85, 1.0, much) * (1.0 + near * BY_TEAR)])
	return [line]


## Slits where two widths of film have come apart, in all five skins at one place: a few in a row, for the thread went and then the next stitch.
static func _parted() -> Array:
	var n := _noise(0.21); var lines := []
	for s: Array in SEAMS:
		var line := []; var steps := roundi(s[2] / 0.3)
		for i in steps + 1:
			var u := i / float(steps); var a: float = s[1] + (u - 0.5) * s[2] / s[0]; var at := Vector3(cos(a), 0, sin(a)) * (s[0] as float)
			line.append([at, 0.022, clampf((n.get_noise_3dv(at) + 0.02) * 5.0, 0.0, 1.0) * sin(u * PI)])
		lines.append(line)
	return lines


## The outline of what is torn, and of every hole that has been cut.
static func _torn(g: MillGlare) -> Array:
	var lines := []; var from := lerpf(MillGlare.IN, MillGlare.OUT, g.laced); var n := _noise(0.09)
	if g.laced < 0.99:
		var pts: Array[Vector2] = []; for i in 25: pts.append(Vector2.from_angle(lerpf(-MillGlare.WIDE, MillGlare.WIDE, i / 24.0)) * MillGlare.OUT)
		for i in range(1, 49): pts.append(Vector2.from_angle(MillGlare.WIDE) * lerpf(MillGlare.OUT, from, i / 48.0))
		for i in range(1, 9): pts.append(Vector2.from_angle(lerpf(MillGlare.WIDE, -MillGlare.WIDE, i / 8.0)) * from)
		for i in range(1, 49): pts.append(Vector2.from_angle(-MillGlare.WIDE) * lerpf(from, MillGlare.OUT, i / 48.0))
		var line := []; for p in pts: var by := n.get_noise_2dv(p); var q := p * (1.0 + by * 0.015) + p.orthogonal().normalized() * n.get_noise_2dv(p * 2.0 + Vector2(70, 0)) * 0.8; line.append([Vector3(q.x, 0, q.y), maxf(0.03, 0.18 + 0.5 * by), clampf(0.55 + by * 1.6, 0.08, 1.0)])
		lines.append(line)
	for h in g.holes:
		var ring := []; for i in 25: var p := h + Vector2.from_angle(i * TAU / 24.0) * MillGlare.HOLE; ring.append([Vector3(p.x, 0, p.y), 0.08, 1.0])
		lines.append(ring)
	return lines


## The hem that has let go: a skirt all round, no longer than a hand but where LOOSE has it, and there curled back out of the sun's way.
func _loose() -> void:
	var t := SurfaceTool.new(); t.begin(Mesh.PRIMITIVE_TRIANGLES); var n := _noise(0.12); var rows := 8
	for l: Array in LOOSE:
		var a0: float = l[0]; var w: float = l[1]; var steps := maxi(10, roundi(w * MillGlare.OVER * 2.0 / 0.55))
		for i in steps + 1:
			var u := i / float(steps) * 2.0 - 1.0; var a := a0 + u * w; var o := Vector3(cos(a), 0, sin(a)); var long: float = l[2] * sqrt(maxf(0.0, 1.0 - u * u)) * (0.75 + 0.6 * n.get_noise_1d(a * 60.0)); var at := o * (MillGlare.OVER - 0.1); var bend := 0.0
			for j in rows + 1:
				var v := j / float(rows); t.set_uv(Vector2(a * MillGlare.OVER, v)); t.set_uv2(Vector2(long, 0)); t.add_vertex(at + Vector3(0, n.get_noise_3d(a * 90.0, v * 14.0, 3.0) * 0.5 * v, 0))
				bend = lerpf(0.15, 0.15 + l[3] * 1.5, v) + n.get_noise_2d(a * 50.0, v * 9.0) * 0.8 * v; at += (o * cos(bend) + Vector3.DOWN * sin(bend)) * long / rows
	var at_ := 0
	for l: Array in LOOSE:
		var steps := maxi(10, roundi(l[1] * MillGlare.OVER * 2.0 / 0.55))
		for i in steps: for j in rows: var a := at_ + i * (rows + 1) + j; var b := a + rows + 1; for q in [a, b, a + 1, a + 1, b, b + 1]: t.add_index(q)
		at_ += (steps + 1) * (rows + 1)
	t.generate_normals(); var m := MeshInstance3D.new(); m.mesh = t.commit(); m.position.y = MillGlare.HIGH; var p := ShaderMaterial.new(); p.shader = load("res://kit/parasol_hem.gdshader"); p.set_shader_parameter("grime", Hall._dirt()); p.set_shader_parameter("sun", SUN); m.material_override = p; _plain(m); turns.add_child(m)


## --- what changes

## How much of the shaft lands on something of hers: her deck, or a ward. All that is thrown back up comes from there.
static func lands(turn: float) -> float:
	var much := 0.0
	for r: float in [24.0, 31.0, 38.0, 45.0]:
		var p := Vector2.from_angle(turn) * r; var on := minf(minf(p.x + 9.0, 44.0 - p.x), minf(p.y + 26.0, 22.0 - p.y)); much += smoothstep(-3.0, 3.0, on) * r
		if on < 3.0: for w: Vector2 in [Vector2(62, 40), Vector2(84, 45), Vector2(106, 45), Vector2(128, 35), Vector2(150, 35)]: much += (1.0 - smoothstep(-3.0, 3.0, on)) * r * 0.55 * smoothstep(0.24, 0.05, absf(angle_difference(turn, deg_to_rad(w.x)))) * smoothstep(w.y + 4.0, w.y - 2.0, r)
	return minf(1.0, much / 138.0)


## `on_stern`: how much of the sun the ship behind her has just now, against what it is at the most. `aboard`: somebody is on her deck, and what is
## up there is drawn by others, the shade as well. `real`: they draw the deck, for whoever comes over is near it, and the shade is still mine.
## `eye`: where it is, in her metres, and whether it has a lamp lit.
func show_as(g: MillGlare, on_stern: float, aboard: bool, real: bool, eye: Vector3, lamp: bool) -> void:
	var off := (eye - eye.clamp(BULK.position, BULK.end)).length(); _near(lamp and off < HOLDS.y and not aboard); var held := lerpf(HELD, 1.0, smoothstep(HOLDS.x, HOLDS.y, off)) if lamp else 1.0
	for c in _copies: c.visible = not aboard and not real
	turns.visible = not aboard; turns.rotation.y = -g.turn; var open := 1.0 - g.laced; var told := {"turned": g.turn, "laced": g.laced, "many": g.holes.size(), "shade": held * SHADE * lerpf(NEVER, 1.0, lands(g.turn)) * maxf(open, 0.1), "rim": 0.05 * held, "stern": held * STERN * lerpf(ALWAYS, 1.0, clampf(on_stern, 0.0, 1.0))}
	var new := g.laced != _laced or g.holes.size() != _holed; if new: _laced = g.laced; _holed = g.holes.size(); _tear.mesh = _ribbon(_torn(g)); var all := PackedVector2Array(g.holes); all.resize(MillGlare.HOLES); told.holes = all
	for m: Material in _skins.values(): if m is ShaderMaterial: for p: String in told: (m as ShaderMaterial).set_shader_parameter(p, told[p])
