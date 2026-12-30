class_name MillShade
extends RefCounted
## The back of the Parasol's shade: five skins of film, what they are hung from, the lips of the tear, and the lacing with its needle. All of it
## follows what MillGlare says is torn, laced and cut, and none of it throws a shadow: the shaft is a lamp with a slide in it.

const SKINS := 5
## How far each skin hangs in front of the one behind it, and which of them have lips long enough to be seen.
const APART: Array[float] = [0.0, 0.26, 0.55, 0.90, 1.30]
const LIPPED: Array[int] = [0, 1, 2, 4]
const BOOMS := 15
const LENGTHS := 29
const FROM := 1.0
const UNDER := 0.22
## A lip is this many points round the tear, or round a hole, and so many out along its curl.
const ROUND := 720
const ROUND_HOLE := 72
const CURL := 7

var _needle: MeshInstance3D
var _paints: Array[ShaderMaterial] = []
var _hub: Node3D
var _all: Array[Node3D] = []
var _hidden := false


func _init(hub: Node3D, paint: ShaderMaterial, skins: Fitted) -> void:
	_hub = hub; _paints.append(paint); var film := PlaneMesh.new(); film.size = Vector2.ONE * MillGlare.OVER * 2.0
	for k in SKINS: var m := _hang(film, paint, APART[k]); m.set_instance_shader_parameter("layer", float(k))
	var lip := _lip(ROUND); var ring := _lip(ROUND_HOLE)
	for k: int in LIPPED:
		_hang(lip, _lip_paint(k, false), APART[k]); if k == 1: continue
		var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; many.mesh = ring; many.instance_count = MillGlare.HOLES; for i in MillGlare.HOLES: many.set_instance_transform(i, Transform3D.IDENTITY)
		var all := _many(many, APART[k]); all.material_override = _lip_paint(k, true)
	for p in _paints: fits(p)
	var booms := MultiMesh.new(); booms.transform_format = MultiMesh.TRANSFORM_3D; booms.mesh = dressed("BoomLength", skins); booms.instance_count = BOOMS * LENGTHS; var long := (MillGlare.OVER - 0.3 - FROM) / LENGTHS
	for b in BOOMS: for k in LENGTHS: booms.set_instance_transform(b * LENGTHS + k, Transform3D(Basis(Vector3.UP, -(b + 0.5) * TAU / BOOMS), Vector3.ZERO) * Transform3D(Basis.from_scale(Vector3(long / 2.0, 1, 1)), Vector3(FROM + k * long, -UNDER, 0)))
	_many(booms, 0.0); _needle = skins.put("Needle"); _hub.add_child(_needle); _plain(_needle)


## A piece out of a set with its paints on the mesh itself, for what is drawn many times over.
static func dressed(piece: String, skins: Fitted) -> Mesh:
	var from := skins.put(piece); var mesh := from.mesh.duplicate() as Mesh; for k in mesh.get_surface_count(): mesh.surface_set_material(k, from.get_surface_override_material(k))
	from.free(); return mesh


func _plain(m: GeometryInstance3D) -> void: m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = MillParasolDeck.LAYER
func _hang(mesh: Mesh, paint: Material, up: float) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.position.y = MillGlare.HIGH + up; m.material_override = paint; _plain(m); m.custom_aabb = AABB(Vector3(-MillGlare.OVER, -1.5, -MillGlare.OVER), Vector3(MillGlare.OVER * 2.0, 2.0, MillGlare.OVER * 2.0)); _hub.add_child(m); _all.append(m); return m
func _many(many: MultiMesh, up: float) -> MultiMeshInstance3D: var m := MultiMeshInstance3D.new(); m.multimesh = many; m.position.y = MillGlare.HIGH + up; _plain(m); m.custom_aabb = AABB(Vector3(-MillGlare.OVER, -1.5, -MillGlare.OVER), Vector3(MillGlare.OVER * 2.0, 2.0, MillGlare.OVER * 2.0)); _hub.add_child(m); _all.append(m); return m
func _lip_paint(layer: int, cut: bool) -> ShaderMaterial: var p := ShaderMaterial.new(); p.shader = load("res://kit/shade_lip.gdshader"); p.set_shader_parameter("layer", float(layer)); p.set_shader_parameter("cut", cut); _paints.append(p); return p
func _tell(what: String, value: Variant) -> void: for p in _paints: p.set_shader_parameter(what, value)


## A strip closed on itself, that the shader lays along an edge.
static func _lip(round_: int) -> ArrayMesh:
	var at := PackedVector3Array(); var uv := PackedVector2Array(); var by := PackedInt32Array(); var up := PackedVector3Array()
	for i in round_ + 1: for j in CURL: at.append(Vector3(float(i) / round_, 0, float(j))); uv.append(Vector2(float(i) / round_, float(j) / (CURL - 1))); up.append(Vector3.UP)
	for i in round_: for j in CURL - 1: var a := i * CURL + j; by.append_array([a, a + 1, a + CURL, a + 1, a + CURL + 1, a + CURL])
	var all := []; all.resize(Mesh.ARRAY_MAX); all[Mesh.ARRAY_VERTEX] = at; all[Mesh.ARRAY_TEX_UV] = uv; all[Mesh.ARRAY_NORMAL] = up; all[Mesh.ARRAY_INDEX] = by; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all); return m


## What never changes about her shade, and what does, for a paint that has it in it.
static func fits(p: ShaderMaterial) -> void:
	if p.shader == null: p.shader = load("res://kit/shade.gdshader")
	for t: Array in [["over", MillGlare.OVER], ["in_", MillGlare.IN], ["out_", MillGlare.OUT], ["wide", MillGlare.WIDE], ["hole", MillGlare.HOLE], ["bright", MillParasolRoom.BRIGHT]]: p.set_shader_parameter(t[0], t[1])
static func now(p: ShaderMaterial, g: MillGlare) -> void:
	var all := PackedVector2Array(g.holes); all.resize(MillGlare.HOLES); p.set_shader_parameter("laced", g.laced); p.set_shader_parameter("holes", all); p.set_shader_parameter("many", g.holes.size()); p.set_shader_parameter("turned", g.turn)


## What is torn, laced and cut has changed.
func is_now(g: MillGlare) -> void:
	for p in _paints: now(p, g)
	_needle.visible = g.laced < 1.0 and not _hidden; _needle.position = Vector3(lerpf(MillGlare.IN, MillGlare.OUT, g.laced) + 0.35, MillGlare.HIGH - 0.10, 0.02); _needle.rotation_degrees = Vector3(24, 18, -38)


## Somebody else draws it just now.
func hide_as(yes: bool) -> void:
	_hidden = yes; for m in _all: m.visible = not yes
	if yes: _needle.visible = false


func turns(angle: float) -> void: _tell("turned", angle)
