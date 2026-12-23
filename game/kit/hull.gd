class_name Hull
extends RefCounted
## How this ship is built. Two kinds of place: the machine spaces, where the structure is
## left bare because only droids see it, and the few lined spaces made for people.

const PRIMER := Color(0.30, 0.32, 0.215)     # the yellow-green of bare aerospace primer
const FRAME := Color(0.215, 0.235, 0.185)
const SKIN := Color(0.16, 0.17, 0.165)
const FOIL := Color(0.62, 0.47, 0.25)
const FOIL_DULL := Color(0.42, 0.42, 0.44)
const LINER := Color(0.60, 0.555, 0.47)
const LINER_LOW := Color(0.33, 0.20, 0.145)
const SAFETY := Color(0.72, 0.31, 0.05)
const COOLANT := Color(0.16, 0.30, 0.34)
const FUEL := Color(0.46, 0.13, 0.07)


## A structural frame: a deep web with holes cut through to save weight, and flanges.
static func frame(b: Batch, xf: Transform3D, long: float, deep: float, thick := 0.05, col := FRAME) -> void:
	b.box(Kit.worn(), xf * Kit.at(0, long / 2, deep / 2), Vector3(thick, long, deep), col, 0.008)
	b.box(Kit.worn(), xf * Kit.at(0, long / 2, deep), Vector3(thick * 3.4, long, thick * 0.8), col * 1.1, 0.01)
	var step := deep * 1.9; var n := int((long - deep) / step)
	for k in n:
		var y := (long - (n - 1) * step) / 2 + k * step
		for s: float in [-1, 1]:
			b.cyl(Kit.worn(), xf * Kit.at(s * thick * 0.56, y, deep * 0.5, 0, 0, 90), deep * 0.31, thick * 0.12, col * 1.35, 16, 0.003)
			b.cyl(Kit.rubber(), xf * Kit.at(s * thick * 0.64, y, deep * 0.5, 0, 0, 90), deep * 0.25, thick * 0.1, Color(0.004, 0.004, 0.004), 16, 0.0)


## A wall nobody lined. Skin, stringers and frames at an even spacing, quilted foil held in
## some of the bays, and services clamped along at the same height all the way.
## Transform: origin at the lower left, X along, Y up, Z into the room. `s` scales it all.
static func machine(b: Batch, xf: Transform3D, w: float, h: float, rng: RandomNumberGenerator, s := 1.0, services := true, number := -1, labels: Node3D = null, fill := 1.0) -> void:
	var pitch := 2.5 * s; var deep := 0.16 * s
	b.box(Kit.painted(), xf * Kit.at(w / 2, h / 2, -0.04), Vector3(w, h, 0.06), SKIN, 0.0, 0.0)
	var rows := maxi(2, roundi(h / (0.62 * s)))
	for r in rows + 1:
		var y := h * r / rows
		b.box(Kit.worn(), xf * Kit.at(w / 2, clampf(y, 0.03 * s, h - 0.03 * s), 0.035 * s), Vector3(w, 0.022 * s, 0.09 * s), PRIMER, 0.003); b.box(Kit.worn(), xf * Kit.at(w / 2, clampf(y, 0.03 * s, h - 0.03 * s) + 0.024 * s, 0.078 * s), Vector3(w, 0.05 * s, 0.012 * s), PRIMER * 1.1, 0.003)
	var bays := maxi(1, roundi(w / pitch)); var wide := w / bays
	for k in bays:
		if w > 0.5: frame(b, xf * Kit.at(k * wide + 0.04, 0, 0), h, deep, 0.045 * s)
		if labels != null and number >= 0 and k % 2 == 0 and h > 1.9:
			var l := Label3D.new(); l.font = Hud.BOLD; l.font_size = 48; l.pixel_size = 0.0016 * s; l.outline_size = 0; l.modulate = Color(0.75, 0.70, 0.58, 0.8); l.shaded = true; l.text = "FR %03d" % (number + k); l.transform = xf * Kit.at(k * wide + 0.04, minf(1.72 * s, h * 0.72), deep + 0.034 * s, 0, 0, 90); labels.add_child(l)
		var x0 := k * wide + 0.14 * s; var x1 := (k + 1) * wide - 0.06 * s; var roll := rng.randf()
		if x1 - x0 < 0.3 * s or rng.randf() > fill: continue
		if roll < 0.62: _quilt(b, xf, x0, x1, h, rows, rng, s, FOIL if roll < 0.4 else FOIL_DULL)
		elif roll < 0.80 and h > 1.5 * s: _module(b, xf * Kit.at((x0 + x1) / 2, h * 0.42, 0.06 * s), minf(x1 - x0, 1.5 * s), minf(h * 0.36, 1.0 * s), rng, s)
	if not services: return
	# Coolant, fuel and data: always in that order from the top, clamped at every frame.
	var y := h * 0.80
	for line: Array in [[0.055, COOLANT], [0.036, FUEL], [0.022, Kit.STEEL], [0.022, Kit.COPPER]]:
		var r: float = line[0] * s; y -= r
		b.pipe(Kit.painted() if line[1] in [COOLANT, FUEL] else Kit.bare(), PackedVector3Array([xf * Vector3(0, y, deep + r + 0.02 * s), xf * Vector3(w, y, deep + r + 0.02 * s)]), r, line[1], 12); y -= r + 0.03 * s
	for k in bays: b.box(Kit.bare(), xf * Kit.at(k * wide + 0.04, h * 0.80 - 0.19 * s, deep + 0.02 * s), Vector3(0.05 * s, 0.40 * s, 0.03 * s), Kit.STEEL * 0.6, 0.005)


## Pillows of foil between the stringers. Here and there one has come away.
static func _quilt(b: Batch, xf: Transform3D, x0: float, x1: float, h: float, rows: int, rng: RandomNumberGenerator, s: float, col: Color) -> void:
	var cols := maxi(1, roundi((x1 - x0) / (0.6 * s))); var wide := (x1 - x0) / cols
	for r in rows:
		var y0 := h * r / rows + 0.05 * s; var y1 := h * (r + 1) / rows - 0.02 * s
		for c in cols:
			var pick := rng.randf()
			if pick < 0.11: continue
			var at := xf * Kit.at(x0 + (c + 0.5) * wide, (y0 + y1) / 2, 0.02 * s, rng.randf_range(-3, 3), rng.randf_range(-3, 3), 0.0 if pick > 0.18 else rng.randf_range(-14, 14))
			if pick < 0.16: at = at * Kit.at(0, -0.10 * s, 0.05 * s, 0, 24)
			b.box(Kit.foil(), at, Vector3(wide * 0.985, y1 - y0, 0.075 * s), col * rng.randf_range(0.7, 1.1), 0.034 * s, 0.0)
			b.cyl(Kit.bare(), at * Kit.at(0, 0, 0.036 * s, 0, 90), 0.016 * s, 0.012 * s, Kit.STEEL * 0.7, 8, 0.002)


## A line-replaceable unit: a box a droid can pull and swap, with the grip it uses to do it.
static func _module(b: Batch, xf: Transform3D, w: float, h: float, rng: RandomNumberGenerator, s: float) -> void:
	b.box(Kit.painted(), xf, Vector3(w, h, 0.20 * s), FRAME * 0.8, 0.02 * s); var n := rng.randi_range(2, 4); var wide := w * 0.94 / n
	for k in n:
		var at := xf * Kit.at((k - (n - 1) / 2.0) * wide, 0, 0.11 * s)
		if rng.randf() < 0.14: b.box(Kit.rubber(), at, Vector3(wide * 0.9, h * 0.88, 0.02 * s), Color(0.006, 0.006, 0.006), 0.0, 0.0); Kit.cables(b, at * Vector3(-wide * 0.2, h * 0.2, 0.02), at * Vector3(wide * 0.2, -h * 0.4, 0.05), 3, 0.05, rng); continue
		b.box(Kit.worn(), at, Vector3(wide * 0.92, h * 0.9, 0.05 * s), Color(0.30, 0.29, 0.26) * rng.randf_range(0.7, 1.1), 0.012 * s)
		for f in 5: b.box(Kit.painted(), at * Kit.at(0, h * (0.30 - f * 0.055), 0.028 * s), Vector3(wide * 0.66, 0.014 * s, 0.02 * s), Kit.BLACK * 1.6, 0.002)
		b.cyl(Kit.bare(), at * Kit.at(0, -h * 0.22, 0.04 * s, 0, 90), 0.058 * s, 0.05 * s, SAFETY, 6, 0.006); b.cyl(Kit.rubber(), at * Kit.at(0, -h * 0.22, 0.066 * s, 0, 90), 0.03 * s, 0.01 * s, Color(0.005, 0.005, 0.005), 12, 0.0)
		b.box(Kit.glow([Color(1, 0.45, 0.1), Color(1, 0.12, 0.05), Color(0.3, 0.9, 0.6)][rng.randi() % 3], 2.0), at * Kit.at(wide * 0.3, h * 0.38, 0.03 * s), Vector3(0.02, 0.01, 0.006) * s, Color.WHITE, 0.001)


## A wall lined for people: kick strip, dark padded dado, a rail to hold, pale upper panels
## in even widths, and a cove where the light used to be.
static func lined(b: Batch, xf: Transform3D, w: float, h: float, rng: RandomNumberGenerator, rail := true) -> void:
	b.box(Kit.painted(), xf * Kit.at(w / 2, h / 2, -0.03), Vector3(w, h, 0.05), SKIN, 0.0, 0.0); b.box(Kit.rubber(), xf * Kit.at(w / 2, 0.11, 0.03), Vector3(w, 0.22, 0.06), Kit.BLACK * 1.3, 0.012)
	var n := maxi(1, roundi(w / 1.25)); var wide := w / n
	for k in n:
		var x := (k + 0.5) * wide; var fallen := rng.randf() < 0.07
		b.box(Kit.leather(), xf * Kit.at(x, 0.64, 0.035), Vector3(wide - 0.018, 0.80, 0.07), LINER_LOW * rng.randf_range(0.82, 1.1), 0.026, 0.1)
		if fallen: # the structure shows through where a panel has dropped
			for r in 4: b.box(Kit.worn(), xf * Kit.at(x, 1.35 + r * 0.42, 0.0), Vector3(wide, 0.05, 0.05), PRIMER, 0.004)
			Kit.cables(b, xf * Vector3(x - wide * 0.3, h - 0.2, 0.05), xf * Vector3(x + wide * 0.3, h - 0.5, 0.1), 4, 0.5, rng)
		else:
			var top := h - 0.14; var cut := 1.16 + (top - 1.16) * 0.62 if top > 2.6 else top
			b.box(Kit.painted(), xf * Kit.at(x, (1.16 + cut) / 2, 0.02), Vector3(wide - 0.014, cut - 1.16, 0.05), LINER * rng.randf_range(0.88, 1.04), 0.016, 0.1)
			if cut < top - 0.1: b.box(Kit.painted(), xf * Kit.at(x, (cut + top) / 2 + 0.007, 0.02), Vector3(wide - 0.014, top - cut - 0.014, 0.05), LINER * rng.randf_range(0.82, 0.98), 0.016, 0.1)
	if rail:
		b.pipe(Kit.bare(), PackedVector3Array([xf * Vector3(0.05, 1.1, 0.12), xf * Vector3(w - 0.05, 1.1, 0.12)]), 0.021, Kit.STEEL, 10)
		for k in n + 1: b.box(Kit.bare(), xf * Kit.at(clampf(k * wide, 0.08, w - 0.08), 1.09, 0.07), Vector3(0.03, 0.035, 0.12), Kit.STEEL * 0.8, 0.005)
	b.box(Kit.worn(), xf * Kit.at(w / 2, h - 0.07, 0.07), Vector3(w, 0.14, 0.16), FRAME, 0.02)


## Overhead in a machine space: the deck above, from below. X across, Y aft, Z down.
static func overhead(b: Batch, xf: Transform3D, w: float, long: float, rng: RandomNumberGenerator, s := 1.0) -> void:
	b.box(Kit.painted(), xf * Kit.at(w / 2, long / 2, -0.05), Vector3(w, long, 0.06), SKIN * 0.8, 0.0, 0.0)
	var n := maxi(1, roundi(long / (2.5 * s)))
	for k in n: frame(b, xf * Kit.at(0, (k + 0.02) * long / n + 0.05, 0, 0, 0, -90), w, 0.20 * s, 0.05 * s)
	var m := maxi(2, roundi(w / (0.75 * s)))
	for k in m + 1: b.box(Kit.worn(), xf * Kit.at(clampf(w * k / m, 0.04, w - 0.04), long / 2, 0.045 * s), Vector3(0.03 * s, long, 0.09 * s), PRIMER * 0.9, 0.004)
	# One wide tray of cable down the middle, sagging where its hangers have let go.
	for side: float in [-1, 1]: b.box(Kit.bare(), xf * Kit.at(w * 0.5 + side * 0.26 * s, long / 2, 0.27 * s), Vector3(0.012 * s, long, 0.07 * s), Kit.STEEL * 0.7, 0.003)
	for k in int(long / (0.5 * s)): b.box(Kit.bare(), xf * Kit.at(w * 0.5, (k + 0.5) * 0.5 * s, 0.30 * s), Vector3(0.52 * s, 0.03 * s, 0.008 * s), Kit.STEEL * 0.7, 0.002)
	for k in 7:
		var x := w * 0.5 + (k - 3) * 0.065 * s; var pts := PackedVector3Array(); var slack := rng.randf() < 0.3
		for t in 9: pts.append(xf * Vector3(x + rng.randf_range(-0.015, 0.015), long * t / 8.0, 0.27 * s + (sin(t / 8.0 * PI) * rng.randf_range(0.3, 0.8) if slack else rng.randf() * 0.02)))
		b.pipe(Kit.rubber(), pts, rng.randf_range(0.012, 0.028) * s, [Kit.BLACK, Kit.BLACK * 1.5, FUEL * 0.6, COOLANT * 0.6][k % 4], 7, 0.1)


## Open grid over the bilge, for droids: light, drains, and lets a dropped bolt go for ever.
static func grid(b: Batch, r: Rect2, y := 0.0) -> void:
	b.box(Kit.painted(), Kit.at(r.get_center().x, y - 0.42, r.get_center().y), Vector3(r.size.x, 0.06, r.size.y), SKIN * 0.5, 0.0, 0.0)
	var nx := maxi(1, roundi(r.size.x / 0.75)); var nz := maxi(1, roundi(r.size.y / 0.75)); var sx := r.size.x / nx; var sz := r.size.y / nz
	for k in nx + 1: b.box(Kit.worn(), Kit.at(clampf(r.position.x + k * sx, r.position.x + 0.025, r.end.x - 0.025), y - 0.06, r.get_center().y), Vector3(0.05, 0.12, r.size.y), FRAME, 0.006)
	for k in nz + 1: b.box(Kit.worn(), Kit.at(r.get_center().x, y - 0.065, clampf(r.position.y + k * sz, r.position.y + 0.025, r.end.y - 0.025)), Vector3(r.size.x, 0.11, 0.05), FRAME, 0.006)
	var bars := int(r.size.x / 0.075)
	for k in bars: b.box(Kit.bare(), Kit.at(r.position.x + (k + 0.5) * r.size.x / bars, y - 0.018, r.get_center().y), Vector3(0.008, 0.03, r.size.y), Kit.STEEL * 0.55, 0.0)
