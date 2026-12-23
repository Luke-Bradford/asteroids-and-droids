class_name Hud
extends CanvasLayer
## The droid's own display: what it is trying to do, what just happened, what E does.

const FONT := preload("res://assets/fonts/B612Mono-Regular.ttf")
const BOLD := preload("res://assets/fonts/B612Mono-Bold.ttf")
var _canvas := Control.new()
var directive: Array[String] = ["", ""]
var unit := ""
var prompt := ""
var progress := -1.0
var help := ""
var lines: Array[Dictionary] = []
var speech := ""
var quiet := false
var reticle := true
## True while the player is reading a station screen.
var aside := false
var card := ""
## The wireless link: a station's screen shown in the droid's own view.
var link: Texture2D
var tabs: Array[String] = []
var tab := -1
var _shown := 0.0
var _clock := 0.0


func _ready() -> void:
	layer = 3
	_canvas.set_anchors_preset(Control.PRESET_FULL_RECT); _canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_canvas.draw.connect(_paint); add_child(_canvas)


func _process(dt: float) -> void:
	_clock += dt; _shown += dt * 34.0
	for l in lines: l.age += dt
	lines = lines.filter(func(l: Dictionary) -> bool: return l.age < 9.0)
	_canvas.queue_redraw()


func tell(text: String, kind: String) -> void:
	lines.append({"text": text, "kind": kind, "age": 0.0})
	if lines.size() > 6: lines.pop_front()


func speak(text: String) -> void: speech = text; _shown = 0.0
func spoken() -> bool: return _shown > speech.length() + 40.0


func _say(at: Vector2, text: String, height: int, col: Color, bold := false) -> void:
	var f := BOLD if bold else FONT
	_canvas.draw_string_outline(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, height, 5, Color(0, 0, 0, 0.7 * col.a))
	_canvas.draw_string(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, height, col)


## Where the link's panel sits, keeping the shape of a station screen.
func panel() -> Rect2:
	var s := _canvas.size; var high := minf(s.y * 0.76, s.x * 0.86 / 1.5366)
	return Rect2(Vector2((s.x - high * 1.5366) / 2, s.y * 0.105), Vector2(high * 1.5366, high))


func tab_rect(n: int) -> Rect2:
	var s := _canvas.size; var k := clampf(s.y / 900.0, 0.75, 2.0); var wide := 172.0 * k
	return Rect2(s.x / 2 - wide * tabs.size() / 2.0 + n * wide, s.y - 76 * k, wide - 8 * k, 36 * k)


## The tab under a point in the window, or -1.
func tab_at(at: Vector2) -> int:
	for n in tabs.size():
		if tab_rect(n).has_point(at): return n
	return -1


func _paint() -> void:
	var s := _canvas.size; var k := clampf(s.y / 900.0, 0.75, 2.0)
	if link != null and not quiet:
		_canvas.draw_rect(Rect2(Vector2.ZERO, s), Color(0.01, 0.008, 0.004, 0.55))
		_canvas.draw_texture_rect(link, panel(), false, Color(1, 1, 1, 0.94)); _canvas.draw_rect(panel().grow(3), Color(0.62, 0.38, 0.14), false, 2.0)
	if not quiet:
		for n in tabs.size():
			var r := tab_rect(n); var on := n == tab; var h := int(15 * k); var name := "%d %s" % [n + 1, tabs[n]]
			_canvas.draw_rect(r, Color(1, 0.64, 0.24) if on else Color(0.04, 0.025, 0.01, 0.85)); _canvas.draw_rect(r, Color(0.62, 0.38, 0.14), false, 1.5)
			_canvas.draw_string(FONT, Vector2(r.get_center().x - FONT.get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, h).x / 2, r.get_center().y + h * 0.36), name, HORIZONTAL_ALIGNMENT_LEFT, -1, h, Color(0.03, 0.02, 0.01) if on else Color(1, 0.7, 0.34))
	var amber := Color(1, 0.7, 0.34); var dim := Color(0.85, 0.55, 0.25, 0.75)
	if not quiet:
		_say(Vector2(28, 40) * k, directive[0], int(21 * k), amber, true)
		_say(Vector2(28, 65) * k, directive[1], int(15 * k), dim)
		var w := FONT.get_string_size(unit, HORIZONTAL_ALIGNMENT_LEFT, -1, int(17 * k)).x
		_say(Vector2(s.x - w - 28 * k, 40 * k), unit, int(17 * k), dim)
		_say(Vector2(28 * k, s.y - 24 * k), help, int(14 * k), Color(dim, 0.55))
	for n in lines.size():
		var l := lines[lines.size() - 1 - n]
		var col: Color = {"good": Color(0.6, 0.95, 0.6), "warn": Color(1, 0.4, 0.22), "alert": Color(0.5, 0.95, 1.0)}.get(l.kind, amber)
		var at := Vector2(28 * k, s.y - ((62 if tabs.is_empty() else 96) + n * 25) * k)
		if aside:
			# At a station, keep clear of the screen: stack at the right-hand edge instead.
			at = Vector2(s.x - 28 * k - FONT.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(15 * k)).x, (66 + (lines.size() - 1 - n) * 22) * k)
			if n >= 2: continue
			at.y = (66 + n * 22) * k
		_say(at, l.text, int((15 if aside else 17) * k), Color(col, clampf(9.0 - l.age, 0.0, 1.0)))
	if reticle and not quiet and link == null: _canvas.draw_arc(s / 2, 3.0 * k, 0, TAU, 12, Color(amber, 0.7), 1.5)
	if prompt != "":
		var h := int(19 * k); var w := FONT.get_string_size(prompt, HORIZONTAL_ALIGNMENT_LEFT, -1, h).x
		_say(Vector2(s.x / 2 - w / 2, s.y * 0.62), prompt, h, amber)
		if progress >= 0.0:
			var r := Rect2(s.x / 2 - 90 * k, s.y * 0.62 + 14 * k, 180 * k, 8 * k)
			_canvas.draw_rect(r, dim, false, 1.5); _canvas.draw_rect(Rect2(r.position, Vector2(r.size.x * progress, r.size.y)), amber)
	if speech != "":
		var r := Rect2(s.x * 0.2, s.y * 0.2, s.x * 0.6, s.y * 0.56)
		_canvas.draw_rect(r, Color(0.01, 0.008, 0.005, 0.9)); _canvas.draw_rect(r, dim, false, 2.0)
		_canvas.draw_multiline_string(FONT, r.position + Vector2(34, 54) * k, speech.left(int(_shown)), HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 68 * k, int(20 * k), -1, amber)
		if spoken(): _say(r.position + Vector2(34 * k, r.size.y - 22 * k), "E  close", int(16 * k), dim)
	if card != "":
		_canvas.draw_rect(Rect2(Vector2.ZERO, s), Color(0, 0, 0, 0.55))
		var h := int(34 * k); var y := s.y * 0.42
		for line in card.split("\n"):
			var w := BOLD.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, h).x
			_say(Vector2(s.x / 2 - w / 2, y), line, h, amber, true); y += 50 * k; h = int(20 * k)
