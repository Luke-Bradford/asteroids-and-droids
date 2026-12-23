class_name Station
extends Control
## Base for the bridge's working screens. Each draws itself every refresh and lists what
## can be pressed as it goes, so what is shown and what works can never disagree.

const FONT := preload("res://assets/fonts/B612Mono-Regular.ttf")
const BOLD := preload("res://assets/fonts/B612Mono-Bold.ttf")
const AMBER := Color(1.0, 0.64, 0.24)
const DIM := Color(0.62, 0.38, 0.14)
const FAINT := Color(0.3, 0.18, 0.07)
const BACK := Color(0.018, 0.013, 0.008)
const TEAL := Color(0.4, 0.88, 0.85)
const GOOD := Color(0.55, 0.95, 0.5)
const BAD := Color(1.0, 0.27, 0.14)

var sim: Sim
var title := ""
var pointer := Vector2(-1, -1)
var held := false
var clock := 0.0
## True while the player is looking at this screen; idle screens refresh slowly.
var watched := false
var _hot: Array[Dictionary] = []
var _wait := 0.0
var clicked: Callable


func _process(delta: float) -> void:
	clock += delta; _wait -= delta
	if watched or _wait <= 0.0: _wait = 0.2; queue_redraw()


func _draw() -> void:
	_hot.clear()
	draw_rect(Rect2(Vector2.ZERO, size), BACK)
	if sim == null: return
	if not sim.online("reactor"):
		text(Vector2(size.x / 2 - 190, size.y / 2 - 20), "NO MAIN POWER", 44, BAD if fmod(clock, 1.2) < 0.8 else FAINT, true)
		text(Vector2(size.x / 2 - 190, size.y / 2 + 30), "Restart the reactor, aft.", 24, DIM)
		return
	text(Vector2(24, 40), title, 30, AMBER, true)
	draw_line(Vector2(24, 54), Vector2(size.x - 24, 54), DIM, 2.0)
	paint()


func paint() -> void: pass


func text(at: Vector2, what: String, height := 22, col := AMBER, bold := false) -> void:
	draw_string(BOLD if bold else FONT, at, what, HORIZONTAL_ALIGNMENT_LEFT, -1, height, col)


func text_right(right: float, y: float, what: String, height := 22, col := AMBER) -> void:
	draw_string(FONT, Vector2(right - FONT.get_string_size(what, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x, y), what, HORIZONTAL_ALIGNMENT_LEFT, -1, height, col)


func button(r: Rect2, label: String, act: Callable, on := false, enabled := true, height := 22) -> void:
	var over := enabled and r.has_point(pointer)
	var edge := AMBER if enabled else FAINT
	if on: draw_rect(r, edge)
	elif over: draw_rect(r, FAINT)
	draw_rect(r, edge if over or on else (DIM if enabled else FAINT), false, 2.0)
	var wide := FONT.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x
	draw_string(FONT, Vector2(r.get_center().x - wide / 2, r.get_center().y + height * 0.36), label, HORIZONTAL_ALIGNMENT_LEFT, -1, height, BACK if on else edge)
	if enabled: _hot.append({"rect": r, "act": act, "label": label})


## A region that can be pressed but draws nothing itself.
func area(r: Rect2, act: Callable) -> void:
	_hot.append({"rect": r, "act": act, "label": ""})


func bar(r: Rect2, value: float, col := AMBER, mark := -1.0) -> void:
	draw_rect(r, FAINT, false, 2.0)
	draw_rect(Rect2(r.position + Vector2(3, 3), Vector2((r.size.x - 6) * clampf(value, 0.0, 1.0), r.size.y - 6)), col)
	if mark >= 0.0: draw_line(r.position + Vector2(r.size.x * mark, -3), r.position + Vector2(r.size.x * mark, r.size.y + 3), BAD, 2.0)


func press(at: Vector2) -> void:
	pointer = at; held = true
	for k in range(_hot.size() - 1, -1, -1):
		if (_hot[k].rect as Rect2).has_point(at):
			(_hot[k].act as Callable).call()
			if clicked.is_valid(): clicked.call()
			queue_redraw()
			return


func release() -> void: held = false
func leave() -> void: held = false; pointer = Vector2(-1, -1)
