class_name MillHud
extends CanvasLayer
## What M-1 sees over the world: one aim, what is under its eye, what is on its back.

const FONT := preload("res://assets/fonts/B612Mono-Regular.ttf")
const BOLD := preload("res://assets/fonts/B612Mono-Bold.ttf")
const PALE := Color(0.86, 0.95, 0.98)
const COOL := Color(0.45, 0.88, 1.0)
const WARM := Color(1.0, 0.66, 0.24)
const GOOD := Color(0.5, 0.95, 0.6)

static var SOFT := _soft()
var canvas := Control.new()
var aim: Array[String] = ["", ""]
var keys: Array = []
var lines: Array[Dictionary] = []
## The thing being looked at: {title, about, rows: [[text, good]], load: [asked, given] or missing}
## Seconds the aim stays up after it changes or is asked for.
const AIM_STAYS := 7.0
var recall := false
var tray: Array[String] = []
var store := {}
var store_shown := 0.0
var progress := -1.0
var title := ""
var quiet := false
## What the ship has remembered and not yet said. One at a time, low in the middle, and never over a title.
var memories: Array[String] = []
var _said := 0.0
## Ice on the eye, 0 to 1.
var frost := 0.0
var _ice := ColorRect.new()
## The eyes shut, 0 to 1.
var dark := 0.0
## The printer's list while it is open: [{name, why, cost: [[material, need, have]], can}]
var list: Array[Dictionary] = []
var picked := 0
## The machine whose list is open: a key of MillMap.MACHINES.
var lister := "printer"
var hot := false
## Which way is down, as the eye has it: x to its right, y up, z behind. Nothing while the eye stands level.
var plumb := Vector3.ZERO
## Looking through the lance: {far, ore}, or empty.
var sight := {}
var _aim_age := 0.0
var _aim_was := ""


func _ready() -> void:
	var m := ShaderMaterial.new(); m.shader = preload("res://mill/frosted.gdshader"); m.set_shader_parameter("ice", load("res://mill/frost_eye.png")); _ice.material = m; _ice.set_anchors_preset(Control.PRESET_FULL_RECT); _ice.mouse_filter = Control.MOUSE_FILTER_IGNORE; _ice.visible = false; var glass := CanvasLayer.new(); glass.layer = MillEye.LAYER - 1; glass.add_child(_ice); add_child(glass)  # on the front glass, so the lens sees it too
	layer = 3; canvas.set_anchors_preset(Control.PRESET_FULL_RECT); canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE; canvas.draw.connect(_paint); add_child(canvas)


func tell(text: String, kind := "") -> void:
	if not lines.is_empty() and lines.back().text == text: lines.back().age = 0.0; return
	lines.append({"text": text, "kind": kind, "age": 0.0})
	if lines.size() > 4: lines.pop_front()


func remember(text: String) -> void: memories.append(text)
## Is what is wanted next on show just now?
func says_aim() -> bool: return aim[0] != "" and _aim_age < AIM_STAYS + 1.0
## How long one stays, by how much there is to read.
static func _reads(text: String) -> float: return 2.6 + text.length() * 0.062


func _process(dt: float) -> void:
	if not memories.is_empty() and title == "" and not quiet and list.is_empty():
		_said += dt
		if _said > _reads(memories[0]) + 0.8: memories.pop_front(); _said = 0.0
	for l in lines: l.age += dt
	lines = lines.filter(func(l: Dictionary) -> bool: return l.age < 7.0); store_shown = maxf(0.0, store_shown - dt); if title == "": _aim_age += dt
	if aim[0] != _aim_was: _aim_was = aim[0]; _aim_age = 0.0
	if recall: _aim_age = minf(_aim_age, AIM_STAYS - 1.0)
	# Nothing at all of it is drawn on an eye that is clear.
	_ice.visible = frost > 0.01
	if _ice.visible: var m := _ice.material as ShaderMaterial; m.set_shader_parameter("cold", frost); m.set_shader_parameter("wide", canvas.size.x / maxf(canvas.size.y, 1.0))
	canvas.queue_redraw()


static func _soft() -> ImageTexture:
	var i := Image.create(64, 32, false, Image.FORMAT_RGBA8)
	for y in 32:
		for x in 64: i.set_pixel(x, y, Color(0.008, 0.02, 0.026, smoothstep(0.0, 0.28, x / 63.0) * smoothstep(1.0, 0.55, x / 63.0) * smoothstep(0.0, 0.35, y / 31.0) * smoothstep(1.0, 0.65, y / 31.0)))
	return ImageTexture.create_from_image(i)


func k() -> float: return clampf(canvas.size.y / 900.0, 0.75, 2.2)


func _say(at: Vector2, text: String, high: int, col: Color, bold := false) -> float:
	var f := BOLD if bold else FONT; canvas.draw_string_outline(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, high, 6, Color(0, 0, 0, 0.45 * col.a)); canvas.draw_string(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, high, col)
	return f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, high).x


## Something dark and soft-edged to read light words against.
func _shade(r: Rect2, a: float) -> void: canvas.draw_texture_rect(SOFT, r, false, Color(1, 1, 1, a))


func _wide(text: String, high: int, bold := false) -> float: return (BOLD if bold else FONT).get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, high).x


func _wrap(text: String, high: int, wide: float) -> PackedStringArray:
	var out := PackedStringArray(); var line := ""
	for word in text.split(" "):
		if line != "" and _wide(line + " " + word, high) > wide: out.append(line); line = word
		else: line = word if line == "" else line + " " + word
	out.append(line); return out


## One thing that can be done to what is in view: its key, and a word. Down the right-hand side.
func _key(at: Vector2, name: String, what: String, u: float) -> void:
	var h := int(14 * u); var w := maxf(_wide(name, h, true) + 12 * u, 26 * u); var r := Rect2(at + Vector2(-w, -18 * u), Vector2(w, 25 * u)); var word := _wide(what, h)
	_shade(Rect2(at.x - w - word - 46 * u, at.y - 24 * u, w + word + 90 * u, 37 * u), 0.5); canvas.draw_rect(r, Color(0.02, 0.05, 0.06, 0.55)); canvas.draw_rect(r, Color(PALE, 0.55), false, 1.3 * u)
	_say(at + Vector2(-(w + _wide(name, h, true)) / 2, 0), name, h, PALE, true); _say(at + Vector2(-w - word - 10 * u, 0), what, h, Color(PALE, 0.9))


func _paint() -> void:
	if quiet: return
	var s := canvas.size; var u := k()
	if dark > 0.0: canvas.draw_rect(Rect2(Vector2.ZERO, s), Color(0.002, 0.004, 0.005, minf(1.0, dark * 1.4)))
	# The aim: up when it is new or asked for, then out of the way.
	var fresh := 1.0 - smoothstep(AIM_STAYS, AIM_STAYS + 2.0, _aim_age)
	if fresh > 0.0 and title == "": _goal(u, fresh)
	for n in lines.size():
		var l := lines[lines.size() - 1 - n]; var col: Color = {"good": GOOD, "warn": WARM}.get(l.kind, PALE); var seen := clampf(7.0 - l.age, 0.0, 1.0); _shade(Rect2(-30 * u, s.y - (96 + n * 25) * u, _wide(l.text, int(16 * u)) + 150 * u, 32 * u), 0.62 * seen); _say(Vector2(30 * u, s.y - (74 + n * 25) * u), l.text, int(16 * u), Color(col, seen))
	_trays(s, u)
	if store_shown > 0.0 and list.is_empty(): _stores(Vector2(s.x - 30 * u, 46 * u), u, minf(1.0, store_shown))
	if not list.is_empty(): _menu(s, u); return
	if not sight.is_empty(): _scope(s, u)
	canvas.draw_circle(s / 2, (3.2 if hot else 2.0) * u, Color(COOL if hot else PALE, 0.9 if hot else 0.55))
	if plumb != Vector3.ZERO: _plumb(s / 2, u)
	if progress >= 0.0: canvas.draw_arc(s / 2, 17 * u, -PI / 2, -PI / 2 + TAU * clampf(progress, 0, 1), 40, WARM, 3.5 * u, true); canvas.draw_arc(s / 2, 17 * u, 0, TAU, 40, Color(PALE, 0.18), 1.5 * u, true)
	for n in keys.size(): _key(Vector2(s.x - 30 * u, s.y * 0.5 + (n - (keys.size() - 1) * 0.5) * 36 * u), keys[n][0], keys[n][1], u)
	if not memories.is_empty() and title == "": _memory(s, u)
	if title != "":
		var h := int(38 * u); var at := s.y * 0.72
		for line in title.split("\n"): _say(Vector2(s.x / 2 - _wide(line, h, true) / 2, at), line, h, PALE, true); at += 46 * u; h = int(18 * u)


## A plumb line on the glass, for an eye whose floor is a wall: it hangs from the middle toward where things fall, and is shorter the more one looks straight along it.
func _plumb(c: Vector2, u: float) -> void:
	var way := Vector2(plumb.x, -plumb.y); var long := way.length(); var col := Color(COOL, 0.75)
	if long < 0.12: canvas.draw_arc(c, 11 * u, 0, TAU, 32, col, 1.5 * u, true); return
	way /= long; var foot := c + way * (22 + 30 * long) * u; canvas.draw_line(c + way * 22 * u, foot, col, 1.5 * u, true); canvas.draw_line(foot + way.orthogonal() * 7 * u, foot - way.orthogonal() * 7 * u, col, 2.2 * u, true)


## The ship remembering. It comes a letter at a time, as such a thing would, and goes all at once.
func _memory(s: Vector2, u: float) -> void:
	var text := memories[0]; var h := int(20 * u); var seen := clampf((_reads(text) - _said) / 0.7, 0.0, 1.0); var shown := text.substr(0, int(_said * 38.0)); var y := s.y * 0.80; if seen <= 0.0: return
	var rows := _wrap(text, h, s.x * 0.62); var left := shown.length()
	for row in rows:
		var x := (s.x - _wide(row, h, true)) / 2; for twice in 2: _shade(Rect2(x - 130 * u, y - 38 * u, _wide(row, h, true) + 260 * u, 62 * u), 0.72 * seen)
		_say(Vector2(x, y), row.substr(0, maxi(0, left)), h, Color(PALE, seen), true); left -= row.length() + 1; y += 28 * u


## The lance's own marks: a cross that leaves the middle clear, how far off it is, and what is there.
func _scope(s: Vector2, u: float) -> void:
	var c := s / 2; for d: Vector2 in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]: canvas.draw_line(c + d * 34 * u, c + d * 74 * u, Color(COOL, 0.75), 1.6 * u, true)
	canvas.draw_arc(c, 118 * u, 0, TAU, 72, Color(COOL, 0.22), 1.3 * u, true); if sight.has("going"): canvas.draw_arc(c, 118 * u, -PI / 2, -PI / 2 + TAU * float(sight.going), 72, Color(COOL, 0.8), 2.6 * u, true)
	if not sight.has("far"): return
	_shade(Rect2(c.x + 104 * u, c.y - 62 * u, 260 * u, 124 * u), 0.5); _say(c + Vector2(136, -34) * u, "%.0f m" % sight.far, int(15 * u), Color(PALE, 0.8)); if not sight.has("ore"): return
	var y := -10.0; for l: Array in tells(sight.ore): _say(c + Vector2(136, y) * u, l[0], int(15 * u), l[1]); y += 24.0


## What is in the stone looked at, in words, from the most of it to the least; or that there is nothing.
const ORES: Array = [["stone", PALE], ["iron", Color(0.92, 0.72, 0.62)], ["copper", Color(1.0, 0.62, 0.34)], ["ice", Color(0.55, 0.85, 1.0)]]
static func tells(ore: Array) -> Array:
	var all: Array = range(1, 4).filter(func(k: int) -> bool: return ore[k] >= 0.02); all.sort_custom(func(a: int, b: int) -> bool: return ore[a] > ore[b])
	if all.is_empty(): return [["Bare stone", Color(PALE, 0.7)]]
	return all.map(func(k: int) -> Array: return [("Mostly %s" if ore[k] > 0.5 else "Rich in %s" if ore[k] > 0.2 else "Some %s" if ore[k] > 0.07 else "A trace of %s") % ORES[k][0], ORES[k][1]])


## A line saying what is wanted. How, only when it is asked for.
func _goal(u: float, fresh: float) -> void:
	_shade(Rect2(-40 * u, 18 * u, _wide(aim[0], int(18 * u), true) + 170 * u, 44 * u), 0.55 * fresh); canvas.draw_rect(Rect2(30 * u, 30 * u, 3 * u, 20 * u), Color(COOL, fresh)); _say(Vector2(44, 46) * u, aim[0], int(18 * u), Color(PALE, fresh), true)
	if not recall: return
	var y := 72.0; var about := _wrap(aim[1], int(15 * u), 560 * u); _shade(Rect2(-40 * u, 50 * u, 720 * u, (36 + about.size() * 20) * u), 0.6)
	for l in about: _say(Vector2(44, y) * u, l, int(15 * u), Color(PALE, 0.9)); y += 20


func _trays(s: Vector2, u: float) -> void:
	if tray.is_empty(): return
	for n in MillSim.TRAY:
		var r := Rect2(s.x - (30 + (MillSim.TRAY - n) * 128 - 8) * u, s.y - 66 * u, 120 * u, 38 * u); var name := tray[n] if n < tray.size() else ""
		canvas.draw_rect(r, Color(0.012, 0.03, 0.038, 0.6 if name != "" else 0.25)); canvas.draw_rect(r, Color(PALE, 0.45 if name != "" else 0.14), false, 1.2 * u)
		_say(r.position + Vector2(7, 14) * u, str(n + 1), int(11 * u), Color(PALE, 0.5)); if name != "": _say(r.position + Vector2(7, 30) * u, name, int(13 * u), PALE)
	if not tray.is_empty(): _say(Vector2(s.x - (30 + MillSim.TRAY * 128 - 8) * u, s.y - 74 * u), "ON YOUR BACK", int(11 * u), Color(PALE, 0.5))


func _stores(at: Vector2, u: float, a: float) -> void:
	var x := at.x; _say(Vector2(x - _wide("SHIP'S STORE", int(12 * u)), at.y - 18 * u), "SHIP'S STORE", int(12 * u), Color(PALE, 0.55 * a))
	for m: String in ["resin", "chips", "copper", "metal"]: var text := "%s %d" % [m, store.get(m, 0)]; var w := _wide(text, int(17 * u), true); x -= w; _say(Vector2(x, at.y + 4 * u), text, int(17 * u), Color(PALE, a), true); x -= 22 * u


func row_rect(n: int) -> Rect2: var s := canvas.size; var u := k(); return Rect2(s.x / 2 - 360 * u, s.y * 0.24 + (62 + n * 62) * u, 720 * u, 56 * u)
func row_at(p: Vector2) -> int:
	for n in list.size():
		if row_rect(n).has_point(p): return n
	return -1


func _menu(s: Vector2, u: float) -> void:
	canvas.draw_rect(Rect2(Vector2.ZERO, s), Color(0, 0, 0, 0.35)); var top := row_rect(0); var all := Rect2(top.position - Vector2(20, 78) * u, Vector2(top.size.x + 40 * u, (100 + list.size() * 62) * u))
	canvas.draw_rect(all, Color(0.012, 0.03, 0.038, 0.92)); canvas.draw_rect(Rect2(all.position, Vector2(all.size.x, 3 * u)), COOL); _say(all.position + Vector2(20, 38) * u, (MillMap.MACHINES[lister].name as String).to_upper(), int(22 * u), PALE, true); _stores(Vector2(all.end.x - 20 * u, all.position.y + 42 * u), u, 1.0)
	for n in list.size():
		var r := row_rect(n); var e := list[n]; var on := n == picked; canvas.draw_rect(r, Color(COOL, 0.16) if on else Color(1, 1, 1, 0.03)); if on: canvas.draw_rect(r, Color(COOL, 0.8), false, 1.5 * u)
		_say(r.position + Vector2(14, 25) * u, "%d  %s" % [n + 1, e.name], int(17 * u), PALE if e.can else Color(PALE, 0.5), true); _say(r.position + Vector2(44, 45) * u, e.why, int(13 * u), WARM if e.wanted else Color(PALE, 0.55)); var x := r.end.x - 14 * u
		for c: Array in (e.cost as Array): var text := "%s %d/%d" % [c[0], c[2], c[1]]; x -= _wide(text, int(15 * u)); _say(Vector2(x, r.position.y + 33 * u), text, int(15 * u), GOOD if c[2] >= c[1] else WARM); x -= 20 * u
	_say(Vector2(all.position.x + 20 * u, all.end.y - 0 * u + 24 * u), "1-%d or click" % list.size(), int(13 * u), Color(PALE, 0.6))
