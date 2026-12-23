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
var card := {}
var tray: Array[String] = []
var store := {}
var store_shown := 0.0
var progress := -1.0
var title := ""
var quiet := false
## The printer's list while it is open: [{name, why, cost: [[material, need, have]], can}]
var list: Array[Dictionary] = []
var picked := 0
var foot := ""
var hot := false
var _aim_age := 0.0
var _aim_was := ""
var _card_in := 0.0


func _ready() -> void:
	layer = 3; canvas.set_anchors_preset(Control.PRESET_FULL_RECT); canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE; canvas.draw.connect(_paint); add_child(canvas)


func tell(text: String, kind := "") -> void:
	if not lines.is_empty() and lines.back().text == text: lines.back().age = 0.0; return
	lines.append({"text": text, "kind": kind, "age": 0.0})
	if lines.size() > 4: lines.pop_front()


func _process(dt: float) -> void:
	for l in lines: l.age += dt
	lines = lines.filter(func(l: Dictionary) -> bool: return l.age < 7.0); store_shown = maxf(0.0, store_shown - dt); _aim_age += dt; _card_in = move_toward(_card_in, 0.0 if card.is_empty() else 1.0, dt * 6.0)
	if aim[0] != _aim_was: _aim_was = aim[0]; _aim_age = 0.0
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


func _key(at: Vector2, name: String, what: String, u: float) -> float:
	var h := int(15 * u); var w := maxf(_wide(name, h, true) + 14 * u, 26 * u); var r := Rect2(at + Vector2(0, -18 * u), Vector2(w, 25 * u))
	canvas.draw_rect(r, Color(0.02, 0.05, 0.06, 0.6)); canvas.draw_rect(r, Color(PALE, 0.7), false, 1.5 * u); _say(at + Vector2((w - _wide(name, h, true)) / 2, 0), name, h, PALE, true)
	return w + 9 * u + _say(at + Vector2(w + 9 * u, 0), what, h, PALE) + 22 * u


func _paint() -> void:
	if quiet: return
	var s := canvas.size; var u := k()
	# The aim, brightest when it is new.
	var fresh := lerpf(1.0, 0.86, smoothstep(6.0, 10.0, _aim_age)); var about := _wrap(aim[1], int(15 * u), 560 * u); _shade(Rect2(-40 * u, -10 * u, 760 * u, (92 + about.size() * 20) * u), 0.72); canvas.draw_rect(Rect2(30 * u, 27 * u, 3 * u, 50 * u), Color(COOL, fresh)); _say(Vector2(44, 46) * u, aim[0], int(21 * u), Color(PALE, fresh), true); var y := 70.0
	for l in about: _say(Vector2(44, y) * u, l, int(15 * u), Color(PALE, 0.9 * fresh)); y += 20
	for n in lines.size():
		var l := lines[lines.size() - 1 - n]; var col: Color = {"good": GOOD, "warn": WARM}.get(l.kind, PALE); var seen := clampf(7.0 - l.age, 0.0, 1.0); _shade(Rect2(-30 * u, s.y - (96 + n * 25) * u, _wide(l.text, int(16 * u)) + 150 * u, 32 * u), 0.62 * seen); _say(Vector2(30 * u, s.y - (74 + n * 25) * u), l.text, int(16 * u), Color(col, seen))
	if foot != "": _shade(Rect2(-30 * u, s.y - 48 * u, _wide(foot, int(13 * u)) + 130 * u, 30 * u), 0.55); _say(Vector2(30 * u, s.y - 28 * u), foot, int(13 * u), Color(PALE, 0.72))
	_trays(s, u)
	if store_shown > 0.0 and list.is_empty(): _stores(Vector2(s.x - 30 * u, 46 * u), u, minf(1.0, store_shown))
	if not list.is_empty(): _menu(s, u); return
	canvas.draw_circle(s / 2, (3.2 if hot else 2.0) * u, Color(COOL if hot else PALE, 0.9 if hot else 0.55))
	if progress >= 0.0: canvas.draw_arc(s / 2, 17 * u, -PI / 2, -PI / 2 + TAU * clampf(progress, 0, 1), 40, WARM, 3.5 * u, true); canvas.draw_arc(s / 2, 17 * u, 0, TAU, 40, Color(PALE, 0.18), 1.5 * u, true)
	if not keys.is_empty():
		var wide := 0.0
		for e: Array in keys: wide += maxf(_wide(e[0], int(15 * u), true) + 14 * u, 26 * u) + 31 * u + _wide(e[1], int(15 * u))
		var x := s.x / 2 - (wide - 22 * u) / 2; _shade(Rect2(x - 40 * u, s.y * 0.60 - 30 * u, wide + 58 * u, 48 * u), 0.55)
		for e: Array in keys: x += _key(Vector2(x, s.y * 0.60), e[0], e[1], u)
	if not card.is_empty(): _card(Vector2(s.x / 2 + 150 * u, s.y * 0.40), u)
	if title != "":
		var h := int(38 * u); var at := s.y * 0.72
		for line in title.split("\n"): _say(Vector2(s.x / 2 - _wide(line, h, true) / 2, at), line, h, PALE, true); at += 46 * u; h = int(18 * u)


func _card(at: Vector2, u: float) -> void:
	var a := _card_in; var wide := 330 * u
	for r: Array in card.get("rows", []): wide = maxf(wide, _wide(r[0], int(14 * u)) + 50 * u)
	var about := _wrap(card.get("about", ""), int(14 * u), wide - 28 * u); var rows: Array = card.get("rows", []); var high := (44 + about.size() * 19 + rows.size() * 22 + (34 if card.has("load") else 0)) * u
	at.x += (1.0 - a) * 14 * u; canvas.draw_rect(Rect2(at, Vector2(wide, high)), Color(0.012, 0.03, 0.038, 0.80 * a)); canvas.draw_rect(Rect2(at, Vector2(3 * u, high)), Color(COOL, a)); _say(at + Vector2(15, 27) * u, card.title, int(17 * u), Color(PALE, a), true); var y := 48.0
	for l in about: _say(at + Vector2(15, y) * u, l, int(14 * u), Color(PALE, 0.75 * a)); y += 19
	for r: Array in rows: canvas.draw_circle(at + Vector2(20, y - 1) * u, 3.5 * u, Color(GOOD if r[1] else WARM, a)); _say(at + Vector2(32, y + 4) * u, r[0], int(14 * u), Color(PALE if r[1] else WARM, a)); y += 22
	if card.has("load"):
		var asked: float = card.load[0]; var given: float = card.load[1]; var bar := Rect2(at + Vector2(15, y + 2) * u, Vector2(wide - 30 * u, 7 * u)); var full := maxf(given, asked); var col := COOL if asked < given * 0.76 else WARM
		canvas.draw_rect(bar, Color(PALE, 0.16 * a))
		if full > 0.0: canvas.draw_rect(Rect2(bar.position, Vector2(bar.size.x * asked / full, bar.size.y)), Color(col, a))
		_say(at + Vector2(15, y + 26) * u, "%.0f of %.0f kW in use on this line" % [asked, given], int(12 * u), Color(PALE, 0.7 * a))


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
	canvas.draw_rect(all, Color(0.012, 0.03, 0.038, 0.92)); canvas.draw_rect(Rect2(all.position, Vector2(all.size.x, 3 * u)), COOL); _say(all.position + Vector2(20, 38) * u, "PRINTER", int(22 * u), PALE, true); _stores(Vector2(all.end.x - 20 * u, all.position.y + 42 * u), u, 1.0)
	for n in list.size():
		var r := row_rect(n); var e := list[n]; var on := n == picked; canvas.draw_rect(r, Color(COOL, 0.16) if on else Color(1, 1, 1, 0.03)); if on: canvas.draw_rect(r, Color(COOL, 0.8), false, 1.5 * u)
		_say(r.position + Vector2(14, 25) * u, "%d  %s" % [n + 1, e.name], int(17 * u), PALE if e.can else Color(PALE, 0.5), true); _say(r.position + Vector2(44, 45) * u, e.why, int(13 * u), WARM if e.wanted else Color(PALE, 0.55)); var x := r.end.x - 14 * u
		for c: Array in (e.cost as Array): var text := "%s %d/%d" % [c[0], c[2], c[1]]; x -= _wide(text, int(15 * u)); _say(Vector2(x, r.position.y + 33 * u), text, int(15 * u), GOOD if c[2] >= c[1] else WARM); x -= 20 * u
	_say(Vector2(all.position.x + 20 * u, all.end.y - 0 * u + 24 * u), "1-6 or click to make    W S choose    E make    Esc close", int(13 * u), Color(PALE, 0.6))
