class_name Bridge
extends RefCounted
## The bridge: raked windows over the bow, a ring of working screens round the command
## chair, and racks of older equipment along the walls.

const CEILING := 2.75
const SEAT := Vector3(0, 0.12, 0.55)
const EYE := Vector3(0, 1.4, 0.5)
## Floor plan corners, left to right across the bow and round the back.
const PLAN: Array[Vector2] = [Vector2(-3.7, -1.5), Vector2(-1.75, -3.4), Vector2(1.75, -3.4), Vector2(3.7, -1.5), Vector2(3.7, 3.3), Vector2(-3.7, 3.3)]
const STATION_ANGLES: Array[float] = [-74.0, -37.0, 0.0, 37.0, 74.0]


static var _pane := 0


static func build(parent: Node3D, contents: Array[Control]) -> Array[ShipScreen]:
	_pane = 0
	var rng := RandomNumberGenerator.new(); rng.seed = 11
	var hull := Batch.new(); var fit := Batch.new()
	_floor(hull, rng)
	for k in 6:
		var p := PLAN[k]; var q := PLAN[(k + 1) % 6]
		var along := Vector3(q.x - p.x, 0, q.y - p.y)
		var x := along.normalized()
		var wall := Transform3D(Basis(x, Vector3.UP, x.cross(Vector3.UP)), Vector3(p.x, 0, p.y))
		if k < 3: _window_wall(hull, fit, wall, along.length(), rng, parent)
		elif k == 4: _door_wall(hull, wall, along.length(), rng)
		else: _equipment_wall(hull, fit, wall, along.length(), rng, parent, k == 3)
	_corner_posts(hull)
	_ceiling(hull, fit, rng, parent)
	var screens := _stations(fit, rng, parent, contents)
	_chair(fit)
	_lights(parent)
	parent.add_child(hull.build("BridgeHull"))
	parent.add_child(fit.build("BridgeFittings"))
	return screens


static func _floor(b: Batch, rng: RandomNumberGenerator) -> void:
	b.box(Kit.painted(), Kit.at(0, -0.12, 0), Vector3(7.6, 0.1, 7), Kit.BLACK, 0.0, 0.0)
	for ix in 8:
		for iz in 8:
			var x := -3.5 + ix * 1.0; var z := -3.3 + iz * 0.98
			if absf(x) > 3.9: continue
			b.box(Kit.tread(), Kit.at(x, -0.035 + rng.randf_range(-0.003, 0.002), z), Vector3(0.985, 0.07, 0.965), Kit.PAINT_DARK * rng.randf_range(1.0, 1.35), 0.006)
	# A raised deck for the command chair, with a warning strip on its lip.
	b.box(Kit.tread(), Kit.at(0, 0.055, 0.55), Vector3(1.9, 0.12, 2.1), Kit.PAINT_DARK * 1.3, 0.015)
	b.box(Kit.worn(), Kit.at(0, 0.09, 1.615), Vector3(1.9, 0.05, 0.03), Kit.PAINT_WARN, 0.008)


static func _window_wall(b: Batch, fit: Batch, wall: Transform3D, w: float, rng: RandomNumberGenerator, parent: Node3D) -> void:
	Kit.panels(b, wall, w, 0.98, rng, Kit.PAINT_DARK * 1.3)
	Kit.panels(b, wall * Kit.at(-0.25, 2.32, -0.42), w + 0.5, CEILING - 1.98, rng, Kit.PAINT, 1.3)
	# Sill and header beams; the glass leans outward between them.
	b.box(Kit.worn(), wall * Kit.at(w / 2, 1.0, -0.06), Vector3(w + 0.1, 0.09, 0.26), Kit.PAINT, 0.02)
	b.box(Kit.worn(), wall * Kit.at(w / 2, 2.32, -0.45), Vector3(w + 0.3, 0.13, 0.24), Kit.PAINT, 0.02)
	b.box(Kit.painted(), wall * Kit.at(w / 2, 2.4, -0.25), Vector3(w + 0.2, 0.05, 0.5), Kit.PAINT_DARK, 0.01)
	var lean := Vector3(0, 1.3, -0.4)
	var panes := 3 if w > 3.0 else 2
	for k in panes + 1:
		var x := lerpf(0.0, w, k / float(panes))
		var foot := Vector3(x, 1.0, -0.08)
		var y := lean.normalized(); var basis := Basis(Vector3.RIGHT, y, Vector3.RIGHT.cross(y))
		b.box(Kit.worn(), wall * Transform3D(basis, foot + lean / 2), Vector3(0.085, lean.length(), 0.13), Kit.PAINT * 0.9, 0.014)
		for t: float in [0.12, 0.5, 0.88]:
			b.cyl(Kit.bare(), wall * Transform3D(basis, foot + lean * t) * Kit.at(0, 0, 0.066, 0, 90), 0.011, 0.012, Kit.STEEL, 6, 0.002)
	# There is no glass this deep in a hull. Each pane is a display fed by a hull camera.
	for k in panes:
		var x0 := w * k / panes; var x1 := w * (k + 1) / panes
		var mesh := ImmediateMesh.new(); var foot := Vector3(0, 1.0, -0.1)
		var ends: Array[Vector3] = [wall * (foot + Vector3(x0, 0, 0)), wall * (foot + Vector3(x1, 0, 0)), wall * (foot + Vector3(x1, 0, 0) + lean), wall * (foot + Vector3(x0, 0, 0) + lean)]
		var uvs: Array[Vector2] = [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
		mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		for i: int in [0, 2, 1, 0, 3, 2]: mesh.surface_set_uv(uvs[i]); mesh.surface_add_vertex(ends[i])
		mesh.surface_end()
		var pane := MeshInstance3D.new(); pane.name = "Pane"; pane.mesh = mesh; pane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat := ShaderMaterial.new(); mat.shader = load("res://ship/hull_feed.gdshader"); mat.set_shader_parameter("pane", float(_pane)); mat.set_shader_parameter("shape", Vector2(w / panes, lean.length()))
		pane.material_override = mat; parent.add_child(pane)
		var tag := Label3D.new(); tag.font = FillerScreen.FONT; tag.font_size = 30; tag.pixel_size = 0.001; tag.outline_size = 0; tag.modulate = Color(1, 0.7, 0.34, 0.8)
		tag.text = "HULL %02d  %s" % [11 + _pane * 3, ["PORT", "PORT", "FWD", "FWD", "FWD", "STBD", "STBD"][_pane]]; tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		tag.transform = wall * Transform3D(Basis(Vector3.RIGHT, lean.normalized(), Vector3.RIGHT.cross(lean.normalized())), foot + Vector3(x0 + 0.09, 0, 0) + lean * 0.05 + Vector3(0, 0, 0.012)); tag.render_priority = 3; parent.add_child(tag)
		_pane += 1
	# The low desk under the glass, crowded with old controls.
	var side := Basis(wall.basis.z, Vector3.UP, wall.basis.z.cross(Vector3.UP))
	var profile := PackedVector2Array([Vector2(0, 0.05), Vector2(0.34, 0.05), Vector2(0.4, 0.55), Vector2(0.6, 0.64), Vector2(0.6, 0.7), Vector2(0.16, 0.9), Vector2(0, 0.92)])
	fit.extrude(Kit.painted(), Transform3D(side, wall.origin), profile, -w + 0.05, -0.05, Kit.PAINT_DARK * 1.2)
	var slope := atan2(0.2, 0.44)
	var x := 0.14
	while x < w - 0.3:
		var width := minf(rng.randf_range(0.22, 0.46), w - 0.14 - x)
		var spot := wall * Transform3D(Basis(Vector3.RIGHT, -(PI / 2 - slope)), Vector3(x + width / 2, 0.805, 0.38))
		if rng.randf() < 0.3 and width > 0.3:
			var filler := FillerScreen.new(); filler.kind = rng.randi() % 5; filler.seed_value = rng.randi() % 90
			var s := ShipScreen.make(Vector2(width - 0.06, 0.2), Vector2i(340, 230), filler, 2)
			s.transform = spot * Kit.at(0, 0.03, 0.022)
			fit.box(Kit.painted(), spot * Kit.at(0, 0.03, 0.008), Vector3(width - 0.02, 0.24, 0.022), Kit.BLACK, 0.006)
			parent.add_child(s)
		else:
			Kit.controls(fit, spot * Kit.at(0, 0, 0), width - 0.02, 0.36, rng)
		x += width
	Kit.pipe_run(b, wall * Vector3(0.05, 0.12, 0.42), wall * Vector3(w - 0.05, 0.12, 0.42), wall.basis.y, [0.03, 0.022], [Kit.STEEL, Kit.COPPER])


static func _corner_posts(b: Batch) -> void:
	for k: int in [1, 2, 0, 3]:
		var p := PLAN[k]
		var out := Vector3(p.x, 0, p.y).normalized()
		var foot := Vector3(p.x, 0.95, p.y) + out * 0.06
		var top := foot + Vector3(0, 1.45, 0) + out * 0.42
		var y := (top - foot).normalized()
		var basis := Basis(y.cross(out).normalized(), y, y.cross(out).normalized().cross(y))
		b.box(Kit.worn(), Transform3D(basis, (foot + top) / 2), Vector3(0.24, foot.distance_to(top), 0.2), Kit.PAINT * 0.95, 0.03)
		b.box(Kit.worn(), Kit.at(p.x, 0.5, p.y), Vector3(0.2, 1.05, 0.2), Kit.PAINT * 0.8, 0.03)


static func _door_wall(b: Batch, wall: Transform3D, w: float, rng: RandomNumberGenerator) -> void:
	var gap := 1.15; var left := (w - gap) / 2
	Kit.panels(b, wall, left, CEILING, rng)
	Kit.panels(b, wall * Kit.at(left + gap, 0, 0), left, CEILING, rng)
	Kit.panels(b, wall * Kit.at(left, 2.12, 0), gap, CEILING - 2.12, rng)
	for sx: float in [-1, 1]:
		b.box(Kit.worn(), wall * Kit.at(w / 2 + sx * (gap / 2 + 0.05), 1.06, 0.02), Vector3(0.14, 2.14, 0.3), Kit.PAINT_WARN * 0.7, 0.025)
	b.box(Kit.worn(), wall * Kit.at(w / 2, 2.16, 0.02), Vector3(gap + 0.24, 0.13, 0.3), Kit.PAINT_WARN * 0.7, 0.025)
	b.box(Kit.bare(), wall * Kit.at(w / 2, 0.01, 0.02), Vector3(gap + 0.1, 0.05, 0.34), Kit.STEEL, 0.01)


static func _equipment_wall(b: Batch, fit: Batch, wall: Transform3D, w: float, rng: RandomNumberGenerator, parent: Node3D, starboard: bool) -> void:
	Kit.panels(b, wall, w, CEILING, rng)
	# Tall racks standing off the wall, each filled with drawers of equipment.
	var x := 0.35
	while x < w - 0.75:
		var width := rng.randf_range(0.56, 0.72)
		var rack := wall * Kit.at(x + width / 2, 0, 0.24)
		var tall := 2.05 if rng.randf() < 0.65 else 1.2
		fit.box(Kit.painted(), rack * Kit.at(0, tall / 2, -0.02), Vector3(width - 0.04, tall, 0.4), Kit.BLACK * 1.4, 0.01)
		for sx: float in [-1, 1]:
			fit.box(Kit.worn(), rack * Kit.at(sx * (width / 2 - 0.02), tall / 2, 0.02), Vector3(0.04, tall + 0.04, 0.46), Kit.PAINT_DARK * 1.4, 0.008)
		var y := 0.1
		while y < tall - 0.1:
			var tray := minf(rng.randf_range(0.13, 0.36), tall - y - 0.02)
			var face := rack * Kit.at(0, y + tray / 2, 0.2)
			fit.box(Kit.painted(), face, Vector3(width - 0.09, tray - 0.012, 0.03), Kit.PAINT_DARK * rng.randf_range(0.8, 1.7), 0.006)
			if tray > 0.24 and rng.randf() < 0.6:
				var filler := FillerScreen.new(); filler.kind = rng.randi() % 5; filler.seed_value = rng.randi() % 90
				if rng.randf() < 0.4: filler.tint = FillerScreen.TEAL
				var s := ShipScreen.make(Vector2(width * 0.52, tray * 0.74), Vector2i(320, 220), filler, 2)
				s.transform = face * Kit.at(-width * 0.13, 0, 0.026)
				fit.box(Kit.painted(), face * Kit.at(-width * 0.13, 0, 0.012), Vector3(width * 0.57, tray * 0.86, 0.02), Kit.BLACK, 0.005)
				parent.add_child(s)
				Kit.controls(fit, face * Kit.at(width * 0.28, 0, 0.012), width * 0.2, tray * 0.75, rng)
			elif tray > 0.11: Kit.controls(fit, face * Kit.at(0, 0, 0.012), width - 0.2, tray - 0.05, rng)
			for sx: float in [-1, 1]:
				fit.pipe(Kit.bare(), PackedVector3Array([face * Vector3(sx * (width / 2 - 0.075), -tray * 0.3, 0.012), face * Vector3(sx * (width / 2 - 0.075), -tray * 0.3, 0.05), face * Vector3(sx * (width / 2 - 0.075), tray * 0.3, 0.05), face * Vector3(sx * (width / 2 - 0.075), tray * 0.3, 0.012)]), 0.005, Kit.STEEL, 6, 0.012)
			y += tray
		if tall < 1.5:
			if starboard: parent.add_child(Kit.model("vintage_spacecraft_instrument", rack * Kit.at(0, tall + 0.02, 0)))
			else: var top := Batch.new(); Props.fitting(top, "case"); var on_top := top.build("ToolCase"); on_top.transform = rack * Kit.at(0, tall + 0.02, 0); parent.add_child(on_top)
		x += width + rng.randf_range(0.04, 0.3)
	Kit.pipe_run(b, wall * Vector3(0.1, 2.3, 0.1), wall * Vector3(w - 0.1, 2.3, 0.1), wall.basis.y, [0.045, 0.03, 0.055], [Kit.STEEL, Kit.RED, Kit.PAINT_PALE])


static func _ceiling(b: Batch, fit: Batch, rng: RandomNumberGenerator, parent: Node3D) -> void:
	b.box(Kit.painted(), Kit.at(0, CEILING + 0.3, 0), Vector3(10.4, 0.06, 10), Kit.BLACK, 0.0, 0.0)
	var turn := Transform3D(Basis(Vector3.RIGHT, Vector3.BACK, Vector3.DOWN), Vector3(-3.8, CEILING + 0.12, -3.7))
	Kit.panels(b, turn, 7.6, 7.1, rng, Kit.PAINT_DARK * 1.2, 0.8)
	for z: float in [-2.6, -0.9, 0.8, 2.5]:
		b.box(Kit.worn(), Kit.at(0, CEILING, z), Vector3(7.6, 0.24, 0.16), Kit.PAINT * 0.85, 0.025)
		for x: float in [-3, -1.5, 0, 1.5, 3]:
			b.box(Kit.worn(), Kit.at(x, CEILING, z), Vector3(0.12, 0.26, 0.2), Kit.PAINT_DARK, 0.012)
	Kit.pipe_run(fit, Vector3(-1.3, CEILING - 0.04, -3.6), Vector3(-1.3, CEILING - 0.04, 3.3), Vector3.LEFT, [0.07, 0.035, 0.035, 0.05], [Kit.PAINT_PALE, Kit.COPPER, Kit.STEEL, Kit.RED])
	Kit.pipe_run(fit, Vector3(1.4, CEILING - 0.04, -3.6), Vector3(1.4, CEILING - 0.04, 3.3), Vector3.RIGHT, [0.05, 0.09], [Kit.STEEL, Kit.PAINT])
	for k in 7:
		var a := Vector3(rng.randf_range(-3, 3), CEILING - 0.02, rng.randf_range(-2.8, 1.5))
		Kit.cables(fit, a, a + Vector3(rng.randf_range(-1.6, 1.6), 0, rng.randf_range(0.8, 1.8)), rng.randi_range(2, 5), rng.randf_range(0.05, 0.2), rng)
	# Overhead panels within reach of the chair.
	for sx: float in [-1, 1]:
		var pod := Kit.at(sx * 0.62, CEILING - 0.3, -0.9, 0, 52)
		fit.box(Kit.worn(), pod, Vector3(1.05, 0.44, 0.12), Kit.PAINT_DARK * 1.3, 0.02)
		Kit.controls(fit, pod * Kit.at(-0.25 * sx, 0, 0.062), 0.46, 0.36, rng)
		var filler := FillerScreen.new(); filler.kind = 4 if sx > 0 else 1; filler.seed_value = 5
		var s := ShipScreen.make(Vector2(0.4, 0.28), Vector2i(340, 240), filler, 2)
		s.transform = pod * Kit.at(0.26 * sx, 0, 0.066)
		parent.add_child(s)
		for ox: float in [-0.4, 0.4]:
			fit.cyl(Kit.bare(), Kit.at(sx * 0.62 + ox, CEILING - 0.12, -0.95), 0.018, 0.4, Kit.STEEL, 8)


static func _stations(b: Batch, rng: RandomNumberGenerator, parent: Node3D, contents: Array[Control]) -> Array[ShipScreen]:
	var out: Array[ShipScreen] = []
	for k in STATION_ANGLES.size():
		var pod := Kit.at(SEAT.x, 0.0, SEAT.z, -STATION_ANGLES[k]) * Kit.at(0, 0, -1.12)
		b.box(Kit.worn(), pod * Kit.at(0, 0.32, -0.08), Vector3(0.46, 0.64, 0.34), Kit.PAINT_DARK * 1.2, 0.03)
		b.box(Kit.painted(), pod * Kit.at(0, 0.05, -0.05), Vector3(0.56, 0.1, 0.46), Kit.PAINT_DARK, 0.02)
		var desk := pod * Kit.at(0, 0.69, 0.13, 0, -70)
		b.box(Kit.worn(), desk, Vector3(0.7, 0.3, 0.07), Kit.PAINT * 0.75, 0.018)
		Kit.controls(b, desk * Kit.at(-0.18, 0, 0.036), 0.3, 0.23, rng)
		Kit.controls(b, desk * Kit.at(0.18, 0, 0.036), 0.3, 0.23, rng)
		var head := pod * Kit.at(0, 0.965, -0.06, 0, -24)
		b.box(Kit.worn(), head * Kit.at(0, 0, -0.05), Vector3(0.72, 0.5, 0.11), Kit.PAINT * 0.8, 0.025)
		b.box(Kit.painted(), head * Kit.at(0, 0, 0.004), Vector3(0.68, 0.46, 0.016), Kit.BLACK, 0.01, 0.1)
		for sx: float in [-1, 1]:
			for sy: float in [-1, 1]:
				b.cyl(Kit.bare(), head * Kit.at(sx * 0.325, sy * 0.215, 0.014, 0, 90), 0.007, 0.006, Kit.STEEL, 6, 0.001)
		b.pipe(Kit.rubber(), PackedVector3Array([head * Vector3(0.1, -0.1, -0.1), head * Vector3(0.1, -0.15, -0.25), pod * Vector3(0.12, 0.2, -0.32), pod * Vector3(0.12, 0.02, -0.3)]), 0.016, Kit.BLACK, 8, 0.08)
		var screen := ShipScreen.make(Vector2(0.63, 0.41), Vector2i(1008, 656), contents[k])
		screen.transform = head * Kit.at(0, 0, 0.014)
		parent.add_child(screen)
		out.append(screen)
	return out


static func _chair(b: Batch) -> void:
	var c := Kit.at(SEAT.x, SEAT.y, SEAT.z + 0.12)
	b.cyl(Kit.bare(), c * Kit.at(0, 0.02, 0), 0.3, 0.04, Kit.STEEL * 0.7, 20)
	b.cyl(Kit.bare(), c * Kit.at(0, 0.2, 0), 0.055, 0.36, Kit.STEEL, 14)
	b.box(Kit.painted(), c * Kit.at(0, 0.4, 0), Vector3(0.52, 0.06, 0.5), Kit.PAINT_DARK, 0.02)
	b.box(Kit.leather(), c * Kit.at(0, 0.47, -0.02), Vector3(0.5, 0.1, 0.5), Color(0.13, 0.1, 0.085), 0.035, 0.1)
	for k in 3:
		b.box(Kit.leather(), c * Kit.at(0, 0.66 + k * 0.19, 0.25 + k * 0.035, 0, -10), Vector3(0.48 - k * 0.03, 0.18, 0.1), Color(0.13, 0.1, 0.085), 0.035, 0.1)
	b.box(Kit.painted(), c * Kit.at(0, 0.85, 0.35, 0, -10), Vector3(0.4, 0.7, 0.04), Kit.PAINT_DARK, 0.015)
	for sx: float in [-1, 1]:
		b.box(Kit.worn(), c * Kit.at(sx * 0.32, 0.64, 0.0), Vector3(0.09, 0.05, 0.44), Kit.PAINT_DARK * 1.3, 0.015)
		b.box(Kit.bare(), c * Kit.at(sx * 0.32, 0.51, 0.1), Vector3(0.04, 0.22, 0.05), Kit.STEEL, 0.008)
		b.cyl(Kit.rubber(), c * Kit.at(sx * 0.32, 0.74, -0.16, 0, -12), 0.018, 0.16, Kit.BLACK * 1.4, 10, 0.004)


static func _lights(parent: Node3D) -> void:
	parent.add_child(Look.air(Vector3(0, 1.4, -0.3), Vector3(7.4, 2.9, 7.2)))
	for spec: Array in [[Vector3(0, 2.6, 2.0), Color(0.75, 0.9, 1.0), 0.9, 5.0], [Vector3(-2.7, 2.3, 0.6), Color(1.0, 0.6, 0.3), 0.55, 3.4], [Vector3(2.7, 2.3, 0.6), Color(0.6, 0.85, 1.0), 0.6, 3.4], [Vector3(0, 0.5, -2.7), Color(1.0, 0.55, 0.25), 0.35, 2.6]]:
		var l := OmniLight3D.new()
		l.position = spec[0]; l.light_color = spec[1]; l.light_energy = spec[2]; l.omni_range = spec[3]
		l.shadow_enabled = l.position.y > 2.5
		l.light_size = 0.15
		parent.add_child(l)
	for z: float in [-0.05, 1.65]:
		for sx: float in [-1, 1]:
			var tube := Batch.new()
			tube.box(Kit.painted(), Kit.at(sx * 2.45, 2.6, z), Vector3(0.12, 0.05, 1.0), Kit.PAINT_PALE, 0.01)
			tube.cyl(Kit.glow(Color(0.8, 0.93, 1.0), 2.4), Kit.at(sx * 2.45, 2.56, z, 0, 90), 0.014, 0.9, Color.WHITE, 8)
			parent.add_child(tube.build("Tube", false))
