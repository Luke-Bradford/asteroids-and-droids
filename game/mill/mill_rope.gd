class_name MillRope
extends Node3D
## One cable: a string of points that hang, drag, pile up and catch on things. An end is held at a place,
## or left to fall where it likes. The tube round them is bent in kit/cable.gdshader, from the points, and between the steps of the physics.

const THICK := 0.017
const LINK := 0.25
## How far behind the middle of a plug its sleeve lets the cable out.
const TAIL := 0.150
## How far in front of a socket the spare of a cable lies, at its nearest: machines have feet, and kerbs before them.
const CLEAR := 0.45
const SIDES := 12
## How many rings of the tube to a link, and the most points there can be: `MOST` in the shader.
const RINGS := 5
const MOST := 128
const PASSES := 26
## How hard the ground holds it lying and dragged, how open its tightest bend is, and how slow counts as still.
const GRIP := 0.9
const SLIDE := 0.2
const BEND := 1.72
## How hard it springs back from any bend at all.
const SPRING := 0.035
const STILL := 0.05
## A link stretched this many times its length comes free of what it is caught on.
const SLIP := 1.3
## Stretched this much, all of it is out and it pulls back. Less is only the drag of its own weight.
const TAUT := 1.05
## What one drawn tight gives once both its ends are in, as a share of its length, and how fast: it lies down in place of
## standing across a hall like a rod.
const GIVES := 0.26
const GIVING := 0.06
const HUES: Array[Color] = [Color(0.25, 0.85, 1.0), Color(1.0, 0.62, 0.12), Color(1.0, 0.16, 0.08)]

var length := 15.0
## Both its ends are in sockets, and nobody is pulling.
var eases := false
var _give := 0.0
## Where each end is held, or null while it is loose. A Transform3D: the nose points to its -z.
var held: Array = [null, null]
var plugs: Array[Node3D] = []
var at := PackedVector3Array()
var was := PackedVector3Array()
## The colour of the leads that have one of their own.
var tint := Color(0, 0, 0)
var skin := ShaderMaterial.new()
var _tube := MeshInstance3D.new()
## The dark under it, where it lies on something.
var _shade := MeshInstance3D.new()
var _dark := ShaderMaterial.new()
## Where everything was a step ago, and whether it has been drawn since it moved.
var _from := PackedVector3Array()
var _held_from: Array = [null, null]
var _drawn := false
var _still := 0.0
var _age := 0.0
## What each point lies on, and what it leans against: a place, and the way the surface faces.
var _floor := PackedVector3Array()
var _rise := PackedVector3Array()
var _side := PackedVector3Array()
var _face := PackedVector3Array()
## Loose things it lies among, each [id, middle, radius, foot, top]: it goes round them. And which of them it leans on too hard to do so, and which way.
var among: Array = []
var shoves := {}
var _run := 0.0
var _live := 0.0
var _amount := 0.0


## Laid from a to b. Spare length lies in a loose coil a step out from the first end, the way
## somebody would have dropped it. `out` and `far` are the ways the sockets at its two ends face: it comes to each from in front, not through
## the machine.
func setup(long: float, a: Vector3, b: Vector3, colour := Color(0, 0, 0), out := Vector3.ZERO, far := Vector3.ZERO) -> void:
	length = long; tint = colour; skin.shader = load("res://kit/cable.gdshader"); var n := clampi(int(long / LINK) + 1, 6, MOST)
	_tube.mesh = _pipe(n); _tube.material_override = skin; _tube.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_tube)
	_dark.shader = preload("res://kit/cable_shade.gdshader"); _shade.mesh = _pipe(n, 1); _shade.material_override = _dark; _shade.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_shade); _dark.set_shader_parameter("count", n)
	var line: Array[Vector3] = [a]; var way := b - a; way.y = 0.0; var ahead := out if out != Vector3.ZERO else (way.normalized() if way.length() > 0.1 else Vector3.RIGHT); var low := minf(a.y, b.y); var c := a + ahead * 0.75; c.y = low; var d := b + far * 0.75; var spare := long - a.distance_to(c) - c.distance_to(d) - d.distance_to(b)
	if spare > 1.2:
		var turns := maxf(1.0, roundf(spare / (TAU * 0.42))); var wide := spare / (TAU * turns); var toward := d - c; toward.y = 0.0; toward = toward.normalized() if toward.length() > 0.1 else ahead; var side := toward.cross(Vector3.UP); var count := int(turns * 16.0)
		# Out from the machine, on the side it is not, and far enough that the near edge of the widest turn lies clear of its foot.
		if out != Vector3.ZERO: side *= -1.0 if side.dot(ahead) < 0.0 else 1.0; c += ahead * maxf(0.0, CLEAR - 0.75 + wide * 1.12 * (1.0 - side.dot(ahead)))
		for k in count + 1: var t := k / 16.0; var w := wide * (1.0 + 0.12 * sin(t * 2.3)); line.append(c + side * w + (-side * cos(t * TAU) + toward * sin(t * TAU)) * w + Vector3(0, t * 0.035, 0))
	else:
		var side := way.cross(Vector3.UP).normalized() if way.length() > 0.1 else Vector3.RIGHT; var bow := sqrt(maxf(0.0, long * long - a.distance_squared_to(b))) * 0.6
		if side.dot(out + far) < 0.0: side = -side
		for k in range(1, 12): var t := k / 12.0; line.append(a.lerp(b, t) + side * sin(t * PI) * bow * 0.9)
	if spare > 1.2 and far != Vector3.ZERO: line.append(d)
	line.append(b); _strung(line, n)
	for e in 2:
		var p := Node3D.new(); add_child(p); plugs.append(p)
	skin.set_shader_parameter("count", n); skin.set_shader_parameter("link", long / (n - 1)); skin.set_shader_parameter("thick", THICK); _from = at.duplicate(); _show(1.0)


## The points of it, evenly along a line.
func _strung(line: Array[Vector3], n: int) -> void:
	var total := 0.0; at.clear(); was.clear()
	for k in line.size() - 1: total += line[k].distance_to(line[k + 1])
	var seg := 0; var gone := 0.0
	for k in n:
		var want := total * k / float(n - 1)
		while seg < line.size() - 2 and gone + line[seg].distance_to(line[seg + 1]) < want: gone += line[seg].distance_to(line[seg + 1]); seg += 1
		var p := line[seg].move_toward(line[seg + 1], want - gone); at.append(p); was.append(p)


## Laid by somebody who went round by these places with it, the spare of it coiled at the first of them.
func lay(by: Array[Vector3]) -> void:
	var n := at.size(); var line: Array[Vector3] = [at[0]]; var bare := at[0].distance_to(by[0]) + by[-1].distance_to(at[-1])
	for k in by.size() - 1: bare += by[k].distance_to(by[k + 1])
	var turns := floorf((length - bare) / (TAU * 0.36))
	if turns >= 1.0: var wide := (length - bare) / (TAU * turns); for k in int(turns * 16.0): var t := k / 16.0; line.append(by[0] + Vector3(1.0 - cos(t * TAU), 0, sin(t * TAU)) * wide * (1.0 + 0.10 * sin(t * 2.3)) + Vector3(0, t * 0.03, 0))
	line.append_array(by); line.append(at[-1]); _strung(line, n); _from = at.duplicate(); wake()


func wake() -> void: _still = 0.0; _age = 0.0; _drawn = false
func asleep() -> bool: return _still > 0.4


## How far the cable is stretched past its length. Above 1 it is pulling back.
func strain() -> float:
	var sum := 0.0
	for k in at.size() - 1: sum += at[k].distance_to(at[k + 1])
	return sum / long()


## How long it is just now.
func long() -> float: return length * (1.0 + _give)


## The way an end is being pulled, from that end.
func pull(end: int) -> Vector3: return (at[5] - at[0]).normalized() if end == 0 else (at[at.size() - 6] - at[at.size() - 1]).normalized()


func hold(end: int, where: Variant) -> void:
	if where != null and held[end] != null and (where as Transform3D).origin.distance_squared_to((held[end] as Transform3D).origin) < 0.000004: held[end] = where; return
	if where == null and held[end] == null: return
	held[end] = where; wake()


## Each step the points fall, find what they are lying on, and then links, bends and ground are
## settled together, so that none of them undoes another. Ground grips: a rubber lead stays put.
func step(dt: float, space: PhysicsDirectSpaceState3D) -> void:
	_held_from = held.duplicate() if _held_from == [null, null] else _held_from
	if asleep(): _from = at; _held_from = held.duplicate(); return
	_from = at.duplicate(); _drawn = false
	_age += dt; var n := at.size(); var hangs := 0
	if eases and _rise.size() == n: for k in n: hangs += int(_rise[k] == Vector3.ZERO)
	if not eases: _give = move_toward(_give, 0.0, GIVING * dt)
	elif hangs > n / 2 and _give < GIVES: _give = move_toward(_give, GIVES, GIVING * dt); _age = minf(_age, 1.0)
	var rest := long() / (n - 1); var fall := Vector3(0, -9.8 * dt * dt, 0); var from := at.duplicate(); var moved := 0.0
	# Rubber soaks up its own swing: the longer since it was touched, the quicker it settles.
	var keep := lerpf(0.98, 0.80, smoothstep(0.5, 2.6, _age)); var spring := SPRING * (1.0 - smoothstep(0.9, 2.2, _age)); var first := 1 if held[0] != null else 0; var last := n - 2 if held[1] != null else n - 1
	var ask := PhysicsRayQueryParameters3D.new(); ask.collision_mask = 1; _floor.resize(n); _rise.resize(n); _side.resize(n); _face.resize(n)
	for k in range(first, last + 1):
		at[k] += ((at[k] - was[k]) * keep).limit_length(0.35) + fall; _rise[k] = Vector3.ZERO; _face[k] = Vector3.ZERO
		ask.from = from[k] + Vector3(0, 0.03, 0); ask.to = from[k] - Vector3(0, THICK + 0.04, 0); var met := space.intersect_ray(ask)
		if not met.is_empty(): _floor[k] = met.position; _rise[k] = met.normal
		var go := at[k] - from[k]; go.y = 0.0
		if go.length_squared() > 0.000025:
			ask.from = from[k]; ask.to = at[k] + go.normalized() * THICK; met = space.intersect_ray(ask)
			if not met.is_empty() and met.normal.y < 0.7: _side[k] = met.position; _face[k] = met.normal
	for pass_no in PASSES:
		for e in 2:
			if held[e] == null: continue
			# The sleeve on a plug holds the first of the cable straight.
			var t: Transform3D = held[e]; at[(n - 1) * e] = t.origin; var way := 1 if e == 0 else -1
			for k: int in [1, 2]: var q := (n - 1) * e + k * way; at[q] = at[q].lerp(t.origin + t.basis.z * rest * k, 0.5 if k == 1 else 0.06)
		for j in n - 1:
			var k := j if pass_no % 2 == 0 else n - 2 - j; var d := at[k + 1] - at[k]; var far := d.length()
			if far > 0.0001: var fix := d * (0.5 * (far - rest) / far); at[k] += fix; at[k + 1] -= fix
		# It would sooner lie straight, and will not fold tighter than rubber can.
		for k in range(1, n - 1):
			var d := at[k + 1] - at[k - 1]; var far := d.length(); var lack := rest * BEND - far; var give := rest * 2.0 - far
			if give <= rest * 0.01: continue
			var fix := (d / far if far > 0.0001 else Vector3.RIGHT) * (maxf(lack, 0.0) * 0.25 + give * spring); at[k - 1] -= fix; at[k + 1] += fix
		for k in range(first, last + 1):
			if _rise[k] != Vector3.ZERO: at[k] = _rest_on(at[k], from[k], _floor[k], _rise[k])
			if _face[k] != Vector3.ZERO and not (pass_no > 3 and (_pulled(at, k - 1) or _pulled(at, k))): at[k] = _rest_on(at[k], from[k], _side[k], _face[k])
		if pass_no % 3 == 2: for post: Array in among: _round(post, rest, pass_no >= PASSES - 3)
	for e in 2: if held[e] != null: at[(n - 1) * e] = (held[e] as Transform3D).origin
	# Left alone for a while, it takes a set where it lies.
	var ease_off := 1.0 - smoothstep(2.2, 4.2, _age)
	for k in range(first, last + 1):
		var go := (at[k] - from[k]) * ease_off; at[k] = from[k] + go
		if go.length_squared() > 0.000016:
			ask.from = from[k]; ask.to = at[k] + go.normalized() * THICK; var met := space.intersect_ray(ask)
			# Caught on something and pulled hard: let it slip past, as a person would flick it free.
			if not met.is_empty() and (met.normal.y >= 0.7 or not (_pulled(from, k - 1) or _pulled(from, k))):
				var up: Vector3 = met.normal; var slide: Vector3 = at[k] - met.position; at[k] = met.position + up * THICK + (slide - up * slide.dot(up)) * 0.5
				if _rise[k] == Vector3.ZERO: _rise[k] = up
			go = at[k] - from[k]
		# What lies on something does not bounce off it.
		var on := _rise[k] if _rise[k] != Vector3.ZERO and (from[k] - _floor[k]).dot(_rise[k]) < THICK * 1.5 else _face[k]
		if on != Vector3.ZERO: go = (go - on * go.dot(on)) * 0.6
		was[k] = at[k] - go; moved = maxf(moved, at[k].distance_squared_to(from[k]))
	_still = _still + dt if moved < STILL * STILL * dt * dt else 0.0


## Is one of its ends held in there, or so near that it could not go round? A plug in a loose thing's own socket is not in its way.
func ends_on(mid: Vector3, r: float) -> bool: return range(2).any(func(e: int) -> bool: return held[e] != null and Vector2(at[(at.size() - 1) * e].x - mid.x, at[(at.size() - 1) * e].z - mid.z).length() < r + TAIL)
func pierced(post: Array) -> bool:
	var mid := Vector2(post[1].x, post[1].z)
	for k in at.size() - 1: if maxf(at[k].y, at[k + 1].y) > post[3] and minf(at[k].y, at[k + 1].y) < post[4] and Geometry2D.get_closest_point_to_segment(mid, Vector2(at[k].x, at[k].z), Vector2(at[k + 1].x, at[k + 1].z)).distance_to(mid) < float(post[2]) * 0.9: return true
	return false
## Every link kept outside something that stands there. Where that would take more cable than there is, the thing has to go.
func _round(post: Array, rest: float, told: bool) -> void:
	var mid := Vector2(post[1].x, post[1].z); var clear: float = post[2] + THICK; var near := clear + rest
	for k in at.size() - 1:
		var a := Vector2(at[k].x, at[k].z); if absf(a.x - mid.x) > near or absf(a.y - mid.y) > near: continue
		var b := Vector2(at[k + 1].x, at[k + 1].z); var s := Geometry2D.get_closest_point_to_segment(mid, a, b); var t := a.distance_to(s) / maxf(0.0001, a.distance_to(b)); var high := lerpf(at[k].y, at[k + 1].y, t); var off := s - mid; var far := off.length()
		if far >= clear or high < post[3] or high > post[4] + THICK: continue
		var out := off / far if far > 0.001 else (b - a).orthogonal().normalized(); var by := Vector3(out.x, 0, out.y) * (clear - far); at[k] += by * (1.0 - t); at[k + 1] += by * t
		if told and at[k].distance_to(at[k + 1]) > rest * TAUT: shoves[post[0]] = -Vector3(out.x, 0, out.y)


## A point kept outside a surface, and gripped by it.
func _rest_on(p: Vector3, from: Vector3, on: Vector3, up: Vector3) -> Vector3:
	var deep := THICK - (p - on).dot(up)
	if deep < 0.0: return p
	p += up * deep; var slid := p - from; slid -= up * slid.dot(up); var far := slid.length(); var grip := (GRIP if _age > 0.2 else SLIDE) * (deep + 0.0008)
	return p - slid if far <= grip else p - slid * (grip / far)


## Is the link after this point stretched far past its length?
func _pulled(line: PackedVector3Array, k: int) -> bool: return k >= 0 and k < line.size() - 1 and line[k].distance_to(line[k + 1]) > long() / (at.size() - 1) * SLIP


## A straight tube with nothing in it but how far along and how far round: the shader does the rest.
static func _pipe(n: int, round_ := SIDES) -> ArrayMesh:
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array(); var m := (n - 1) * RINGS + 1
	for k in m:
		for s in round_ + 1: v.append(Vector3(0, 0, k * 0.01)); uv.append(Vector2(s / float(round_), k / float(RINGS)))
		if k > 0:
			for s in round_: var b := (k - 1) * (round_ + 1) + s; var c := b + round_ + 1; ix.append_array([b, c, b + 1, b + 1, c, c + 1])
	var nm := PackedVector3Array(); nm.resize(v.size()); nm.fill(Vector3.UP); var made := []; made.resize(Mesh.ARRAY_MAX); made[Mesh.ARRAY_VERTEX] = v; made[Mesh.ARRAY_NORMAL] = nm; made[Mesh.ARRAY_TEX_UV] = uv; made[Mesh.ARRAY_INDEX] = ix
	var out := ArrayMesh.new(); out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, made); return out


## Drawn part of the way from the last step of the physics to this one.
func _show(part: float) -> void:
	if _drawn: return
	_drawn = asleep(); var n := at.size(); var line := at.duplicate()
	if _from.size() == n: for k in n: if _from[k].distance_squared_to(at[k]) < 0.25: line[k] = _from[k].lerp(at[k], part)
	var ends: Array[Transform3D] = [Transform3D.IDENTITY, Transform3D.IDENTITY]
	for e in 2:
		if held[e] == null: continue
		ends[e] = held[e]; if _held_from[e] != null and (_held_from[e] as Transform3D).origin.distance_squared_to(ends[e].origin) < 0.25: ends[e] = (_held_from[e] as Transform3D).interpolate_with(ends[e], part)
		line[(n - 1) * e] = ends[e].origin
	for e in 2:
		if held[e] != null: continue
		var tip := line[(n - 1) * e]; var way := (tip - line[1 if e == 0 else n - 2]).normalized()
		ends[e] = Transform3D(Basis.looking_at(way, Vector3.UP if absf(way.y) < 0.95 else Vector3.RIGHT), tip + Vector3(0, 0.02, 0)) if way.length_squared() > 0.5 else plugs[e].transform
	for e in 2: plugs[e].transform = ends[e]; line[(n - 1) * e] = ends[e] * Vector3(0, 0, TAIL)
	# A side for each point, carried along the line so that the stripe does not spin round it.
	var sides := PackedVector3Array(); sides.resize(n); var side := Vector3.ZERO; var box := AABB(line[0], Vector3.ZERO)
	for k in n:
		var way := (line[mini(k + 1, n - 1)] - line[maxi(k - 1, 0)]).normalized(); box = box.expand(line[k])
		if way.length_squared() < 0.5: way = Vector3.RIGHT
		if side == Vector3.ZERO: side = way.cross(Vector3.UP if absf(way.y) < 0.9 else Vector3.RIGHT)
		side -= way * side.dot(way); side = side.normalized() if side.length_squared() > 0.0001 else way.cross(Vector3(0.3, 0.9, 0.2)).normalized(); sides[k] = side
	skin.set_shader_parameter("points", line); skin.set_shader_parameter("sides", sides); _tube.custom_aabb = box.grow(0.3)
	_dark.set_shader_parameter("under", under(line)); _dark.set_shader_parameter("faces", _rise); _shade.custom_aabb = box.grow(0.3); _shade.visible = _rise.size() == n


## Where the dark under each point of it falls, and how dark: full where it lies, less where it is a little off, none where it hangs, nor over an edge.
const NEAR := 0.05
func under(line: PackedVector3Array) -> PackedVector4Array:
	var out := PackedVector4Array(); out.resize(line.size())
	for k in line.size():
		var p := line[k]; var off := INF
		if _rise.size() == line.size() and _rise[k] != Vector3.ZERO: off = (p - _floor[k]).dot(_rise[k])
		if off < NEAR: p -= _rise[k] * off
		out[k] = Vector4(p.x, p.y, p.z, 1.0 - smoothstep(THICK * 1.3, NEAR, off))
	for k in range(1, line.size()): if absf(out[k].y - out[k - 1].y) > 0.04: out[k].w = 0.0; out[k - 1].w = 0.0
	return out


## Show what it carries: kW from the first end to the second, and how hard the source works.
func show_flow(live: bool, kw: float, strain_on: float, dt: float, heat := 0.0) -> void:
	_show(Engine.get_physics_interpolation_fraction()); _live = move_toward(_live, 1.0 if live else 0.0, dt * 4.0); var much := clampf(absf(kw) / 12.0, 0.0, 1.0); _amount = lerpf(_amount, sqrt(much), minf(1.0, dt * 4.0)); _run += signf(kw) * (0.5 + 3.0 * much) * dt if absf(kw) > 0.01 else 0.0; _run = fposmod(_run, 0.9 * 64.0)
	var hue := HUES[0].lerp(HUES[1], smoothstep(0.72, 0.92, strain_on)).lerp(HUES[2], smoothstep(0.98, 1.05, strain_on)) if tint.a == 0.0 or tint == Color(0, 0, 0) else tint
	skin.set_shader_parameter("live", _live); skin.set_shader_parameter("amount", _amount); skin.set_shader_parameter("run", _run); skin.set_shader_parameter("hue", hue); skin.set_shader_parameter("heat", heat)
