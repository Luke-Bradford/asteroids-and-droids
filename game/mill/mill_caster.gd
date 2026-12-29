class_name MillCaster
extends Node3D
## The cold pot in its ring by the ship's mouth, as it is seen and bumped into: the plate, the ring, the pot once it is there, what goes in
## it and what it pours. What is so of it is MillHeart's business.

const PATH := "res://assets/models/heart/heart.glb"
const HOT := Color(1.0, 0.52, 0.20)
## The light of it while it is mostly skin, and how high over the middle of the pot that light hangs.
const DULL := Color(1.0, 0.33, 0.08)
const SHINES := 0.90
## How high over the middle of the pot the melt lies, and what stands in the way of its light: only the pot, on a layer that nothing else is on.
const SITS := 0.62
const WALLS := 1 << 12
## The mast that lifts, half way between plate and pot; where the pot's own bow lies once it is off; how high a thing is taken before it goes
## over, how far over the melt its end is held, and how high the melt stands over the middle of the pot.
const MAST := Vector3(26.6, 0, 56.15)
const BOW := Vector3(27.3, 0.28, 63.3)
const RISES := 3.1
const HELD := 0.5
const BRIM := 0.45

var game: MillGame
var _pot: MeshInstance3D
var _solid: StaticBody3D
var _bow: MeshInstance3D
var _melt: MeshInstance3D
var _runs: MeshInstance3D
var _over := OmniLight3D.new()
var _close := OmniLight3D.new()
var _along := OmniLight3D.new()
var _sees := ShaderMaterial.new()
var _bed := StandardMaterial3D.new()
var _face := StandardMaterial3D.new()
var _pull := 0.0
## What is on its way: which, how far, how it lay, which way along it is its longest, and how long that is.
var _goes := -1
var _far := 0.0
var _lay := Basis.IDENTITY
var _axis := Vector3.UP
var _long := 1.0
var _mid := Vector3.ZERO
var _heat := 0.0
var _set := 0.0
var _hum := AudioStreamPlayer3D.new()


func _init() -> void: for n: Node in [_over, _close, _along, _hum]: add_child(n)


func setup(g: MillGame) -> void:
	game = g; g.view.hall._load(PATH); MillSolid.like(_put("HeartSeat", MillHeart.AT)); MillSolid.like(_put("HeartPlate", MillHeart.PLATE)); MillSolid.like(_put("HeartBed", Vector3(MillHeart.BED.x, 0, MillHeart.BED.z)))
	MillSolid.like(_put("HeartArm", MAST)); var face := _put("HeartFace", MAST, 0.0, true); face.material_override = _face; face.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_face.albedo_color = Color(0.03, 0.035, 0.04); _face.roughness = 0.4; _face.emission_enabled = true; _face.emission = Color(0.45, 0.75, 1.0); _face.emission_energy_multiplier = 0.0
	_melt = _put("HeartMelt", MillHeart.AT + Vector3(0, MillHeart.MIDDLE + SITS, 0), 0.0, true); _runs = _put("HeartGlow", MillHeart.BED - Vector3(0, 0.09, 0), 0.0, true)
	_sees.shader = preload("res://mill/cold_pot.gdshader"); _sees.set_shader_parameter("slab", preload("res://mill/cold_pot.png")); _sees.set_shader_parameter("sits", SITS); _bed.albedo_color = Color(0.05, 0.04, 0.04); _bed.roughness = 0.6; _bed.emission_enabled = true; _bed.emission = HOT; _bed.emission_energy_multiplier = 0.0
	for e: Array in [[_melt, _sees], [_runs, _bed]]: var m: MeshInstance3D = e[0]; m.material_override = e[1]; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Lower than the top of the rim, for so is the melt: it lights the copper round it and what hangs over it, and nothing out past the rim.
	_over.position = MillHeart.AT + Vector3(0, MillHeart.MIDDLE + SHINES, 0); _along.position = MillHeart.BED + Vector3(0, 0.8, 0)
	for l: OmniLight3D in [_over, _close, _along]: l.light_color = HOT; l.omni_range = 9.0; l.light_specular = 0.2; l.light_energy = 0.0; l.visible = false
	_over.light_specular = 0.04; _over.shadow_enabled = true; _over.shadow_caster_mask = WALLS; _over.shadow_blur = 2.0
	# What the copper throws back of it from so near. It reaches as far as the coil behind the fingers and no farther, so it needs no shadow.
	_close.position = MillHeart.AT + Vector3(0, MillHeart.MIDDLE + SITS + 0.12, 0); _close.omni_range = 0.92; _close.light_specular = 0.15
	# There is no air to hear it by. It comes through the deck.
	_hum.stream = g.air._loop("engine"); _hum.bus = "Hall"; _hum.position = MillHeart.AT; _hum.unit_size = 4.0; _hum.max_distance = 30.0; _hum.volume_db = -80.0; _hum.pitch_scale = 0.5; show_as(0.0)


func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, yaw, moves, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = MillRock.SHADE; m.reparent(self, false); return MillRock.dress(m)


## The pot is only there once the ship has it.
func _seats() -> void:
	var hall := game.view.hall; MillPour.worn(hall); if not hall.pieces.has("TomArch"): hall._load(MillPour.PATH)
	_pot = _put("PourPot", MillHeart.AT + Vector3(0, MillHeart.MIDDLE, 0), 90.0); _pot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Its shadow is cast by another of it, that is not seen, so that the melt's own light has nothing else to draw.
	var dark := MeshInstance3D.new(); dark.mesh = _pot.mesh; dark.layers = WALLS; dark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; _pot.add_child(dark)
	_bow = _put("PourArch", BOW, 0.0); _bow.rotation = Vector3(PI * 0.5, 0.35, 0); _bow.set_meta(MillSolid.PLAIN, hall.pieces.TomArch); MillSolid.like(_bow); _solid = MillSolid.box(self, Vector3(1.8, 2.0, 1.8), MillHeart.AT + Vector3(0, MillHeart.MIDDLE, 0))


func step() -> void:
	var h := game.sim.heart; if game.follows(): return
	h.hands.clear(); if game.carrying >= 0: h.hands.append(game.carrying)
	if game.net != null and game.net.hands.item >= 0: h.hands.append(game.net.hands.item)
	if not h.here(game.sim): return
	# The rules are told where a thing lies when it comes to the plate or the bed, and when it leaves the bed.
	var lay := h.in_bed(game.sim); if lay >= 0 and game.things.has(lay): game.sim.items[lay].at = (game.things[lay] as MillItem).position
	for id: int in game.things:
		var at := (game.things[id] as MillItem).position
		if game.sim.items[id].where == "world" and (MillHeart.LAID.has_point(at) or MillHeart.LIES.has_point(at)): game.sim.items[id].at = at


func show_as(dt: float) -> void:
	var s := game.sim; var h := s.heart; var here := h.here(s); if here and _pot == null: _seats()
	if _pot != null: _pot.visible = here; _bow.visible = here
	_lifts(dt)
	var goes := h.hot(s); _heat = move_toward(_heat, goes, dt * (0.35 if goes > _heat else 0.06)); _set = 1.0 if h.casting != "" and h.left < MillHeart.weighs(h.casting) * 0.25 and goes > 0.0 else move_toward(_set, 0.0, dt / 5.0)
	_melt.visible = here and _heat > 0.01; _sees.set_shader_parameter("heat", _heat); _melt.scale.y = 0.4 + 0.6 * _heat; _sees.set_shader_parameter("humps", _melt.scale.y); _over.light_color = DULL.lerp(HOT, smoothstep(0.2, 0.9, _heat)); _over.light_energy = 2.6 * pow(_heat, 1.4) * (1.0 + 0.05 * sin(s.time * 7.0)); _over.visible = _heat > 0.02
	_close.light_color = _over.light_color; _close.light_energy = 1.7 * _over.light_energy; _close.visible = _over.visible
	_runs.visible = _set > 0.01; _bed.emission_energy_multiplier = 7.0 * _set * _set; _bed.emission = HOT.lerp(Color(0.8, 0.10, 0.02), 1.0 - _set); _along.light_energy = 3.5 * pow(_set, 4.0); _along.visible = _set > 0.05
	_hum.volume_db = linear_to_db(maxf(0.0001, 0.35 * _heat)); if _heat > 0.01 and not _hum.playing: _hum.play()
	elif _heat <= 0.01 and _hum.playing: _hum.stop()


## Up off the plate with nothing touching it, over, stood on its end, and down into the melt, which has it from the foot up.
func _lifts(dt: float) -> void:
	var h := game.sim.heart; var on := not h.lifts.is_empty() and game.things.has(h.lifts[0])
	_pull = move_toward(_pull, float(on), dt * 4.0); _face.emission_energy_multiplier = 2.4 * _pull
	if not on: _goes = -1; return
	var t: MillItem = game.things[h.lifts[0]]
	if h.lifts[0] != _goes:
		_goes = h.lifts[0]; _far = h.lifts[1]; if not t.freeze: t.stand(t.transform)
		_lay = t.basis.orthonormalized(); var box := t.model.mesh.get_aabb(); _mid = box.get_center(); var k := box.size.max_axis_index(); _axis = Vector3.ZERO; _axis[k] = 1.0; _long = box.size[k]
		if (_lay * _axis).y < 0.0: _axis = -_axis
	# A second droid hears how far it is only now and then, and goes on by itself between.
	_far = clampf(_far + dt / MillHeart.LIFTS, h.lifts[1] - 0.02, h.lifts[1] + 0.08); var sinks := smoothstep(0.7, 1.0, _far); var from: Vector3 = h.lifts[2] + _lay * _mid
	var melt := MillHeart.AT + Vector3(0, MillHeart.MIDDLE + BRIM, 0); var over := melt + Vector3(0, _long * 0.5 + HELD, 0); var up := Vector3(from.x, maxf(RISES, from.y), from.z)
	var at := from.lerp(up, smoothstep(0.0, 0.35, _far)).lerp(over, smoothstep(0.22, 0.66, _far)); var left := maxf(0.02, 1.0 - sinks)
	if sinks > 0.0: at = melt + Vector3(0, _long * 0.5 * left + HELD * (1.0 - smoothstep(0.7, 0.8, _far)), 0)
	var turn := Quaternion(_lay * _axis, Vector3.UP); t.transform = Transform3D(Basis(Quaternion.IDENTITY.slerp(turn, smoothstep(0.25, 0.68, _far))) * _lay, at)
	t.model.scale = Vector3.ONE - _axis.abs() * (1.0 - left); t.position -= t.basis * (_mid * t.model.scale); t.reset_physics_interpolation()


## Just out of the mould: it is the length that glows now, and not the bed.
func poured() -> void: _set = 0.0


func says() -> String:
	var s := game.sim; var h := s.heart; if not h.here(s): return "EMPTY"
	if h.casting != "": return "CASTING\n%s\n%2.0f%%" % [(MillSteel.NAMES[h.casting] as String).to_upper(), 100.0 * (1.0 - h.left / MillHeart.weighs(h.casting))]
	if h.melts > 0.0: return "MELTING\n%4.0f KG" % ceilf(h.melts)
	return "READY\n\nMETAL %3d" % s.store.metal if h.strong else "READY\n\nNEEDS\n3000 KW"
