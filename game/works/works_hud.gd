class_name WorksHud
extends Hud
## Adds what is carried, and a tag on whatever is in reach: what it is, what it wants, and
## what each key would do.

var works: WorksSim
var focus_name := ""
var focus_lines: Array = []
var actions: Array[String] = []
var held_line := ""


func _paint() -> void:
	super()
	if works == null or quiet: return
	var s := _canvas.size; var k := clampf(s.y / 900.0, 0.75, 2.0); var amber := Color(1, 0.7, 0.34); var dim := Color(0.85, 0.55, 0.25, 0.75)
	if link == null and speech == "" and card == "":
		var x := s.x - 300 * k; var y := s.y - 150 * k; var me := works.droids[works.player]
		_canvas.draw_rect(Rect2(x - 14 * k, y - 26 * k - (42 * k if works.items.values().any(func(n: int) -> bool: return n > 0) else 0.0), 286 * k, 148 * k + (42 * k if works.items.values().any(func(n: int) -> bool: return n > 0) else 0.0)), Color(0, 0, 0, 0.4))
		_say(Vector2(x, y), "%d / %d  carried" % [works.carried(), int(works.capacity())], int(15 * k), dim)
		var pieces: Array[String] = []
		for i: String in works.items:
			if works.items[i] > 0: pieces.append("%d %s" % [works.items[i], i])
		_say(Vector2(x, y - 48 * k), ", ".join(pieces.slice(0, 4)), int(15 * k), amber); _say(Vector2(x, y - 30 * k), ", ".join(pieces.slice(4, 8)), int(15 * k), amber)
		for n in 3: _say(Vector2(x + n * 90 * k, y + 26 * k), "%s %d" % [WorksSim.RAW_NAMES[WorksSim.RAW[n]], works.bag[WorksSim.RAW[n]]], int(16 * k), amber)
		_say(Vector2(x, y + 50 * k), "Cable %d m   Fuel %d L" % [int(works.cable), int(works.can)], int(16 * k), amber)
		var have: Array[String] = []
		for p: String in works.parts:
			if works.parts[p] > 0: have.append("%d %s" % [works.parts[p], p])
		_say(Vector2(x, y + 74 * k), ", ".join(have) if not have.is_empty() else "No parts", int(15 * k), amber if not have.is_empty() else dim)
		if works.kind_of(works.player).carry > 0.0:
			_say(Vector2(x, y + 100 * k), "Charge", int(15 * k), dim); _canvas.draw_rect(Rect2(x + 74 * k, y + 88 * k, 180 * k, 12 * k), dim, false, 1.5); _canvas.draw_rect(Rect2(x + 74 * k, y + 88 * k, 180 * k * me.charge / 100.0, 12 * k), Color(1, 0.3, 0.15) if me.charge < 15 else amber)
		if focus_name != "":
			var at := Vector2(s.x * 0.56, s.y * 0.47); _say(at, focus_name, int(21 * k), amber, true)
			for n in focus_lines.size(): _say(at + Vector2(0, (25 + n * 21) * k), focus_lines[n][0], int(15 * k), focus_lines[n][1])
			for n in actions.size(): _say(at + Vector2(0, (32 + (focus_lines.size() + n) * 21 + 6) * k), actions[n], int(17 * k), Color(0.98, 0.92, 0.8))
		if held_line != "": _say(Vector2(s.x / 2 - 150 * k, s.y - 40 * k), held_line, int(17 * k), Color(0.5, 0.9, 1))
