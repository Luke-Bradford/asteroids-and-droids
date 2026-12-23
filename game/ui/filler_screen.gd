class_name FillerScreen
extends Control
## Background instruments: traces, bars, dials and scrolling readouts for the small
## monitors around the ship that the player reads at a glance rather than uses.

const FONT := preload("res://assets/fonts/B612Mono-Regular.ttf")
const AMBER := Color(1.0, 0.62, 0.22)
const TEAL := Color(0.35, 0.85, 0.8)
var kind := 0
var seed_value := 0
var tint := AMBER
var _clock := 0.0
var _wait := 0.0


func _process(delta: float) -> void:
	_clock += delta
	_wait -= delta
	if _wait <= 0.0:
		_wait = 0.12
		queue_redraw()


func _draw() -> void:
	var w := size.x; var h := size.y
	draw_rect(Rect2(0, 0, w, h), Color(0.02, 0.016, 0.01))
	var dim := tint * Color(1, 1, 1, 0.35)
	match kind % 5:
		0:
			for g in 8: draw_line(Vector2(0, h * g / 8), Vector2(w, h * g / 8), tint * Color(1, 1, 1, 0.12))
			for k in 3:
				var line := PackedVector2Array()
				for x in 80:
					var t := x / 79.0
					line.append(Vector2(t * w, h * (0.25 + 0.25 * k) + sin(t * (9 + 5 * k) + _clock * (1.5 + k) + seed_value) * h * 0.08 + sin(t * 47 + _clock * 3.0 * k) * h * 0.025))
				draw_polyline(line, tint if k == 1 else dim, 2.0)
		1:
			for k in 14:
				var v := 0.45 + 0.4 * sin(_clock * (0.3 + k * 0.05) + k * 1.7 + seed_value)
				for s in 14:
					if s / 14.0 < v: draw_rect(Rect2(w * (0.05 + k * 0.066), h * (0.88 - s * 0.055), w * 0.045, h * 0.038), tint if s < 11 else Color(1, 0.2, 0.1))
		2:
			var mid := Vector2(w * 0.5, h * 0.52); var r := h * 0.42
			for k in 4: draw_arc(mid, r * (k + 1) / 4.0, 0, TAU, 48, dim, 1.5)
			draw_line(mid, mid + Vector2.from_angle(_clock * 1.4) * r, tint, 2.0)
			for k in 7:
				var a := k * 2.399 + seed_value; var age := fposmod(_clock * 1.4 - a, TAU) / TAU
				draw_circle(mid + Vector2.from_angle(a) * r * (0.25 + 0.1 * k), 4.0, tint * Color(1, 1, 1, 1.0 - age))
		3:
			var row := int(_clock * 2.5)
			for k in 13:
				var id := row + k + seed_value * 31
				var words: Array[String] = ["COOLANT LOOP", "BUS TIE", "CO2 SCRUB", "AFT TANK", "GYRO", "HULL STRAIN", "VALVE", "PDU", "RELAY", "ORE FEED"]
				draw_string(FONT, Vector2(w * 0.04, h * (0.09 + k * 0.073)), "%04X %s %02d  %s" % [hash(id) & 0xffff, words[hash(id * 7) % words.size()], hash(id * 3) % 40, "OK" if hash(id * 5) % 9 else "FAULT"], HORIZONTAL_ALIGNMENT_LEFT, -1, int(h * 0.055), tint if hash(id * 5) % 9 else Color(1, 0.25, 0.12))
		4:
			for k in 6:
				var c := Vector2(w * (0.2 + 0.3 * (k % 3)), h * (0.3 + 0.42 * (k / 3))); var r := h * 0.16
				draw_arc(c, r, PI * 0.8, PI * 2.2, 24, dim, 3.0)
				var v := 0.5 + 0.35 * sin(_clock * 0.4 + k * 2.1 + seed_value)
				draw_arc(c, r, PI * 0.8, PI * (0.8 + 1.4 * v), 24, tint, 5.0)
				draw_string(FONT, c + Vector2(-r * 0.5, r * 0.3), "%d" % int(v * 100), HORIZONTAL_ALIGNMENT_LEFT, -1, int(h * 0.075), tint)
