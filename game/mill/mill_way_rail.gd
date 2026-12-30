class_name MillWayRail
extends RefCounted
## The rail along the edge of the deck, where the boat's cloth has to come through it. One post there goes down through its foot, and the two cables
## that run through it lie slack on the deck, until she has gone. On all other days nothing here is seen, and the deck is as it was drawn
## (tools/blender/rock_side.py, `apron`): what moves is cut out of that the first time it is wanted.

const PIECE := "ApronDoor"
## In the deck's own axes: the post that goes down, those to either side of it, how far out they stand, and how high the cables go through them.
const POST := 1.0
const BESIDE := Vector2(-1.0, 3.0)
const OUT := 5.71
const HIGH: Array[float] = [0.56, 1.04]
const SINKS := 0.845
## How near she is when it starts, and when it is down.
const BY := Vector2(0.955, 0.992)
## The next bay's cables cross her line: from which post to which, and how much room the line wants between them.
const CROSSED := Vector2(-1.0, -3.0)
const ROOM := 0.13
const THICK := 0.013
const BITS := 24

var _deck: MeshInstance3D
var _whole: Mesh
var _rest: ArrayMesh
var _post := MeshInstance3D.new()
var _cables := MeshInstance3D.new()
var _pushed := MeshInstance3D.new()
var _line := Vector2.INF
var _steel := StandardMaterial3D.new()
var _paints: Array[Material] = []
var _down := 0.0


func _init(deck: MeshInstance3D) -> void: _deck = deck; _whole = deck.mesh; _steel.albedo_color = Color(0.42, 0.42, 0.40); _steel.metallic = 0.6; _steel.roughness = 0.5; for m: MeshInstance3D in [_post, _cables, _pushed]: m.visible = false; m.layers = deck.layers; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; deck.add_child(m)


static func how_far(berth: float) -> float: return smoothstep(BY.x, BY.y, berth)


## How far out from the ship the cables hang.
func out() -> float: return (_deck.global_transform * Vector3(0, 0, OUT)).x


## Where her line goes through between the next bay's cables. INF: she lies out there on it as on all other days.
func crossed(place: Vector3) -> void:
	var line := Vector2.INF; if place.is_finite(): var p := _deck.global_transform.affine_inverse() * place; line = Vector2(p.x, p.y)
	if line.is_equal_approx(_line) or (line.is_finite() and _line.is_finite() and line.distance_to(_line) < 0.004): return
	_line = line; _shows(); if line.is_finite(): _push()


## Says whether it began to move, or came to rest.
func lies(down: float) -> bool:
	if is_equal_approx(down, _down): return false
	var starts := _down in [0.0, 1.0] or down in [0.0, 1.0]; _down = down; _shows(); _post.position.y = -SINKS * down; if _post.visible: _lay()
	return starts


## The deck as it was drawn, unless something of it is not where it was.
func _shows() -> void:
	var now := _down > 0.0 or _line.is_finite(); if now and _rest == null: _cut()
	if now == _post.visible: return
	_deck.mesh = _rest if now else _whole; for m: MeshInstance3D in [_post, _cables, _pushed]: m.visible = now
	for k in _whole.get_surface_count(): _deck.set_surface_override_material(k, _paints[k] if k < _paints.size() else null)
	if now: _lay(); _push()


## The deck without them, and the post by itself.
func _cut() -> void:
	_rest = ArrayMesh.new(); var alone := ArrayMesh.new(); var its: Array[Material] = []
	for k in _whole.get_surface_count():
		_paints.append(_deck.get_surface_override_material(k)); var a := _whole.surface_get_arrays(k); var at: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var every: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var stays := PackedInt32Array(); var post := PackedInt32Array()
		for t in range(0, every.size(), 3):
			var mid := (at[every[t]] + at[every[t + 1]] + at[every[t + 2]]) / 3.0; var to := stays
			if absf(mid.z - OUT) < 0.12 and mid.y > 0.25 and mid.x > CROSSED.y + 0.055 and mid.x < BESIDE.y - 0.055 and absf(mid.x - BESIDE.x) > 0.055:
				if absf(mid.x - POST) > 0.064: continue
				to = post
			for j in 3: to.append(every[t + j])
		# Nothing may be empty, and every surface keeps its number, or the paints would change places.
		if stays.is_empty(): stays = PackedInt32Array([0, 0, 0])
		a[Mesh.ARRAY_INDEX] = stays; _rest.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, _whole.surface_get_format(k) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); _rest.surface_set_material(k, _whole.surface_get_material(k))
		if post.is_empty(): continue
		a[Mesh.ARRAY_INDEX] = post; alone.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); its.append(_paints[k])
	_post.mesh = alone; for k in its.size(): _post.set_surface_override_material(k, its[k])


## Each cable from the post on either side down to where its hole in the middle one is now: it hangs, and what is too long of it lies on the deck.
func _lay() -> void:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var from := 0
	for y in HIGH: for x: float in [BESIDE.x, BESIDE.y]:
		# The upper one still goes through the post's head, that stands on its foot now; the lower one is let out of its hole and lies along beside the foot.
		var a := Vector3(x + signf(POST - x) * 0.05, y, OUT); var top := y > 0.8; var b := Vector3(POST, y - SINKS * _down if top else lerpf(y, 0.018, _down), OUT - (0.0 if top else 0.15 * _down)); var path: Array[Vector3] = []; var wide := absf(b.x - a.x); var falls := 0.24 + 0.34 * y if x < 0.0 else 0.42 + 0.60 * y
		for k in BITS + 1:
			var t := float(k) / BITS; var u := t * wide; var hung := a.lerp(b, t) - Vector3(0, 0.09 * sin(PI * t), 0); var f := smoothstep(0.0, falls, u); var low := lerpf(y, 0.018, f * f * (3.0 - 2.0 * f)); if top: low = maxf(low, lerpf(0.018, b.y, smoothstep(0.42, 0.04, wide - u)))
			path.append(hung.lerp(Vector3(a.x + signf(b.x - a.x) * u, low, lerpf(OUT, b.z, smoothstep(0.0, 0.7, t)) - 0.07 * y * sin(PI * t)), smoothstep(0.15, 1.0, _down)))
		# A cable as thick as a finger does not kink.
		for n in 10: for k in range(1, BITS): path[k] = path[k].lerp((path[k - 1] + path[k + 1]) * 0.5, 0.6 * _down)
		from = _draw(s, path, from)
	_cables.mesh = s.commit(); _cables.material_override = _steel


## Her line is as thick as an arm and taut, and they are thin and slack: the upper one is lifted over it, and the lower one pressed down under it.
func _push() -> void:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var from := 0; var there := clampf((_line.x - CROSSED.x) / (CROSSED.y - CROSSED.x), 0.1, 0.9) if _line.is_finite() else 0.5
	for y in HIGH:
		var path: Array[Vector3] = []; var free := y - 0.09 * sin(PI * there); var by := 0.0
		if _line.is_finite(): by = maxf(0.0, _line.y + ROOM - free) if y > 0.8 else minf(0.0, _line.y - ROOM - free)
		for k in BITS + 1: var t := float(k) / BITS; path.append(Vector3(lerpf(CROSSED.x - 0.05, CROSSED.y + 0.05, t), y - 0.09 * sin(PI * t) + by * minf(t / there, (1.0 - t) / (1.0 - there)), OUT))
		for n in 2: for k in range(1, BITS): path[k] = path[k].lerp((path[k - 1] + path[k + 1]) * 0.5, 0.6)
		from = _draw(s, path, from)
	_pushed.mesh = s.commit(); _pushed.material_override = _steel


func _draw(s: SurfaceTool, path: Array[Vector3], from: int) -> int:
	for k in path.size():
		var d := (path[mini(k + 1, path.size() - 1)] - path[maxi(k - 1, 0)]).normalized(); var side := Vector3.BACK; var up := side.cross(d)
		for j in 7: var r := TAU * j / 6.0; var n := side * cos(r) + up * sin(r); s.set_normal(n); s.set_tangent(Plane(d, 1.0)); s.set_uv(Vector2(j / 6.0, 0.13 * k)); s.set_uv2(Vector2(0.5, 0.5)); s.set_color(Color(0, 0, 0.5)); s.add_vertex(path[k] + n * THICK)
	for k in BITS: for j in 6: for n: int in [0, 1, 7, 1, 8, 7]: s.add_index(from + k * 7 + j + n)
	return from + 7 * (BITS + 1)
