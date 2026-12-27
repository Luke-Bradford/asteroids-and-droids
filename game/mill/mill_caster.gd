class_name MillCaster
extends Node3D
## The cold pot in its ring by the ship's mouth, as it is seen and bumped into: the plate, the ring, the pot once it is there, what goes in
## it and what it pours. What is so of it is MillHeart's business.

const PATH := "res://assets/models/heart/heart.glb"
const HOT := Color(1.0, 0.52, 0.20)

var game: MillGame
var _pot: MeshInstance3D
var _solid: StaticBody3D
var _melt: MeshInstance3D
var _runs: MeshInstance3D
var _over := OmniLight3D.new()
var _along := OmniLight3D.new()
var _sees := StandardMaterial3D.new()
var _bed := StandardMaterial3D.new()
var _heat := 0.0
var _set := 0.0
var _hum := AudioStreamPlayer3D.new()


func _init() -> void: for n: Node in [_over, _along, _hum]: add_child(n)


func setup(g: MillGame) -> void:
	game = g; g.view.hall._load(PATH); MillSolid.like(_put("HeartSeat", MillHeart.AT)); MillSolid.like(_put("HeartPlate", MillHeart.PLATE)); MillSolid.like(_put("HeartBed", Vector3(MillHeart.BED.x, 0, MillHeart.BED.z)))
	_melt = _put("HeartMelt", MillHeart.AT + Vector3(0, MillHeart.MIDDLE + 0.62, 0), 0.0, true); _runs = _put("HeartGlow", MillHeart.BED - Vector3(0, 0.18, 0), 0.0, true)
	for e: Array in [[_melt, _sees], [_runs, _bed]]:
		var m: StandardMaterial3D = e[1]; m.albedo_color = Color(0.05, 0.04, 0.04); m.roughness = 0.6; m.emission_enabled = true; m.emission = HOT; m.emission_energy_multiplier = 0.0; (e[0] as MeshInstance3D).material_override = m; (e[0] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_over.position = MillHeart.AT + Vector3(0, MillHeart.MIDDLE + 1.7, 0); _along.position = MillHeart.BED + Vector3(0, 0.8, 0)
	for l: OmniLight3D in [_over, _along]: l.light_color = HOT; l.omni_range = 9.0; l.light_specular = 0.2; l.light_energy = 0.0; l.visible = false
	# There is no air to hear it by. It comes through the deck.
	_hum.stream = g.air._loop("engine"); _hum.bus = "Hall"; _hum.position = MillHeart.AT; _hum.unit_size = 4.0; _hum.max_distance = 30.0; _hum.volume_db = -80.0; _hum.pitch_scale = 0.5; show_as(0.0)


func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, yaw, moves, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = MillRock.SHADE; m.reparent(self, false); return m


## The pot is only there once the ship has it.
func _seats() -> void:
	var hall := game.view.hall; if not hall.pieces.has("TomPot"): hall._load(MillPour.PATH)
	_pot = _put("TomPot", MillHeart.AT + Vector3(0, MillHeart.MIDDLE, 0), 90.0); _solid = MillSolid.box(self, Vector3(1.8, 2.0, 1.8), MillHeart.AT + Vector3(0, MillHeart.MIDDLE, 0))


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
	if _pot != null: _pot.visible = here
	if not h.lifts.is_empty() and game.things.has(h.lifts[0]): var t: MillItem = game.things[h.lifts[0]]; if not t.freeze: t.stand(t.transform)
	if not h.lifts.is_empty() and game.things.has(h.lifts[0]): var t: MillItem = game.things[h.lifts[0]]; t.position = MillHeart.on_way(h.lifts[2], h.lifts[1]); t.rotate_y(dt * 0.6); t.reset_physics_interpolation()
	var goes := h.hot(s); _heat = move_toward(_heat, goes, dt * (0.35 if goes > _heat else 0.06)); _set = 1.0 if h.casting != "" and h.left < MillHeart.weighs(h.casting) * 0.25 and goes > 0.0 else move_toward(_set, 0.0, dt / (40.0 if h.in_bed(s) >= 0 else 4.0))
	_melt.visible = here and _heat > 0.01; _sees.emission_energy_multiplier = 9.0 * _heat * _heat; _melt.scale.y = 0.4 + 0.6 * _heat; _over.light_energy = 6.0 * _heat * _heat * (1.0 + 0.05 * sin(s.time * 7.0)); _over.visible = _heat > 0.02
	_runs.visible = _set > 0.01; _bed.emission_energy_multiplier = 7.0 * _set * _set; _bed.emission = HOT.lerp(Color(0.8, 0.10, 0.02), 1.0 - _set); _along.light_energy = 3.5 * _set * _set; _along.visible = _set > 0.02
	_hum.volume_db = linear_to_db(maxf(0.0001, 0.35 * _heat)); if _heat > 0.01 and not _hum.playing: _hum.play()
	elif _heat <= 0.01 and _hum.playing: _hum.stop()


func says() -> String:
	var s := game.sim; var h := s.heart; if not h.here(s): return "EMPTY"
	if h.casting != "": return "CASTING\n%s\n%2.0f%%" % [(MillSteel.NAMES[h.casting] as String).to_upper(), 100.0 * (1.0 - h.left / MillHeart.weighs(h.casting))]
	if h.melts > 0.0: return "MELTING\n%4.0f KG" % ceilf(h.melts)
	return "READY\n\nMETAL %3d" % s.store.metal if h.strong else "READY\n\nNEEDS\n3000 KW"
