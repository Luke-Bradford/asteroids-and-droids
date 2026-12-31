class_name MillRun
extends Node3D
## The run and the sled that is on it, as things in the hall: solid, pushed and drawn along by hand, breathing cold. MillSleds has the rules.

## What a body puts into it, in newtons, and how far a hand holds on for.
const PUSHES := {"walker": 520.0, "climber": 130.0}
const HOLDS := 3.0
const FOLD := 1.75
const GAP := Vector3(1.00, 0.235, 0.600)
var game: MillGame
var root: Node3D
## Is it in hand, and where along it from who holds it.
var held := false
var _off := 0.0
var _feet: Array[Node3D] = []
var _fold := 0.0
var _breath := {}
var _puff: GPUParticles3D
var _hit := 0.0


func setup(from: MillGame) -> void:
	game = from; var hall := game.view.hall; var rail := hall.put("Run", Vector3.ZERO)
	# Its stones are magnets, plated once: a hundred years of iron dust hang on them, and they shine no more than the deck round them.
	for k in rail.mesh.get_surface_count(): if rail.mesh.surface_get_material(k).resource_name in ["steel", "ceramic"] and hall.dressed.has("Run"): rail.set_surface_override_material(k, hall.dressed["Run"].clad("Run", "dk_magnet"))
	var stand := hall.put("FlaskStand", MillMap.place("coolant", MillMap.FLASK_AT), 180.0); MillSolid.like(stand).set_meta("machine", "coolant")
	root = game.view.sleds[MillSleds.RUNS]; root.transform = MillSleds.on_run(game.sim.sleds.along); root.reset_physics_interpolation()
	for w: String in game.view.sleds:
		var on: Node3D = game.view.sleds[w]
		if MillSleds.whole(game.sim, w):
			for k in 4:
				var f := hall.put("SledFoot", Vector3.ZERO, 0, true); f.reparent(on, false); f.position = GAP * Vector3(1 if k % 2 else -1, 1, 1 if k < 2 else -1); f.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; f.set_meta("wreck", w); _feet.append(f)
		var two: Array[GPUParticles3D] = []
		for s: float in [-1.0, 1.0]: var p := _cold(46, 2.4); (p.process_material as ParticleProcessMaterial).emission_box_extents = Vector3(1.1, 0.02, 0.05); p.position = Vector3(0, 0.12, s * 0.62); (p.process_material as ParticleProcessMaterial).direction = Vector3(0, -0.2, s); on.add_child(p); two.append(p)
		_breath[w] = two
	_puff = _cold(14, 1.4); add_child(_puff)


## White breath that falls and runs out over the deck.
func _cold(many: int, life: float) -> GPUParticles3D:
	var p := game.view.spray.duplicate() as GPUParticles3D; var m := (p.process_material as ParticleProcessMaterial).duplicate() as ParticleProcessMaterial
	m.direction = Vector3.DOWN; m.spread = 24.0; m.initial_velocity_min = 0.10; m.initial_velocity_max = 0.38; m.damping_min = 0.05; m.damping_max = 0.2; m.gravity = Vector3(0, -0.10, 0); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = Vector3(0.06, 0.02, 0.06); m.color = Color(0.62, 0.68, 0.74, 0.30)
	p.process_material = m; p.amount = many; p.lifetime = life; p.one_shot = false; p.emitting = false; p.amount_ratio = 1.0; return p


## What it weighs with whatever lies on it.
func weighs() -> float:
	var out := MillSleds.WEIGHS; var into := root.global_transform.affine_inverse()
	for t: MillItem in game.things.values(): if _aboard(into * t.global_position) and not t.carried: out += t.mass
	for f in game.folk(): if _aboard(into * (f.at as Vector3)): out += MillMap.SHAPES[game.sim.bodies[f.k].shape].weighs
	return out
static func _aboard(p: Vector3) -> bool: return absf(p.x) < 1.3 and absf(p.z) < 0.7 and p.y > 0.3 and p.y < 2.2


func ours(what: Object) -> bool: return what is Node and what.has_meta("wreck") and what.get_meta("wreck") == MillSleds.RUNS
func rides() -> bool: return game.sim.sleds.rides(game.sim, MillSleds.RUNS)
## Where somebody is along the run, from the middle of the sled.
func _from() -> float: return (game.body.position - root.position).dot(root.basis.x)


func take(on: bool) -> void:
	if on and rides(): held = true; _off = _from(); game.air.at("grab", root.position, 0.5, 0.7)
	elif held: held = false


func step(dt: float) -> void:
	var sim := game.sim; var run := sim.sleds; _hit -= dt; if game.follows(): game.net.sled = []
	if rides():
		var way := root.basis.x; var much: float = PUSHES[sim.shape]
		if held:
			if game.body.position.distance_to(root.position) > HOLDS + 0.6: take(false)
			else: _shove(clampf((_from() - _off) * 1400.0 - (run.speed - game.body.velocity.dot(way)) * 260.0, -much, much), dt)
		else:
			for i in game.body.get_slide_collision_count():
				var h := game.body.get_slide_collision(i); if not ours(h.get_collider()) or h.get_normal().y > 0.7: continue
				_shove(-h.get_normal().dot(way) * much, dt); break
		_in_the_way(run)
	elif held: take(false)
	root.transform = MillSleds.on_run(run.along)


## So many newtons along the run: on somebody else's ship, only asked for.
func _shove(newtons: float, dt: float) -> void:
	if game.follows(): game.net.sled = [held, newtons]
	else: game.sim.sleds.shove(game.sim, MillSleds.RUNS, newtons, weighs(), dt)


## Whoever stands before it is knocked aside, and it is slower for it. H-4 stops it dead.
func _in_the_way(run: MillSleds) -> void:
	if absf(run.speed) < 0.4: return
	var on := signf(run.speed); var ox := root.global_transform.affine_inverse() * game.hauler.position
	if absf(ox.z) < 1.6 and ox.x * on > 0.0 and absf(ox.x) < 2.5: _bang(run.knock(), root.position + root.basis.x * on * 1.3); return
	var me := root.global_transform.affine_inverse() * game.body.position
	if _hit > 0.0 or held or absf(me.z) > 0.8 or me.y > 0.32 or me.x * on < 1.0 or me.x * on > 1.75: return
	var due := run.speed - game.body.velocity.dot(root.basis.x); if due * on < 1.2: return
	_hit = 0.8; game.body.velocity += root.basis.x * due * 1.1 + root.basis.z * (1.6 if me.z >= 0.0 else -1.6) + Vector3(0, minf(absf(due) * 0.5, 2.2), 0); run.speed *= 0.75; _bang(absf(due), game.body.position)


func _bang(hard: float, at: Vector3) -> void:
	if hard < 0.05: return
	var loud := clampf(hard / 3.0, 0.12, 1.0); game.air.at("thump", at, loud, lerpf(0.9, 0.5, loud), 60.0); if hard > 0.8: game.air.at("clank%d" % randi_range(1, 3), at, loud * 0.7, 0.6, 40.0)
	game.air.tremor = maxf(game.air.tremor, loud * 0.35)


func heard(e: Dictionary) -> void:
	match e.what:
		"chilled":
			var at: Vector3 = game.view.sleds[e.wreck].position; game.air.at("steam", at, 0.7, 1.4, 14.0)
			if not game.sim.sleds.rides(game.sim, e.wreck): game.hud.tell("Cold through, and still on its feet. There is no rail under it.", "warn")
		"settled": game.air.at("clank2", game.view.sleds[e.wreck].position, 0.6, 0.6, 20.0)
		"stopped": _bang(e.hard, e.at)
		"filled": game.air.at("steam", MillMap.place("coolant", MillMap.FLASK_AT), 0.3, 1.8, 8.0)


func show_as(dt: float) -> void:
	var sim := game.sim; _fold = move_toward(_fold, 1.0 if rides() else 0.0, dt * 1.4)
	for f in _feet:
		if not is_instance_valid(f): continue
		var w: String = f.get_meta("wreck"); f.visible = MillSleds.whole(sim, w); if w == MillSleds.RUNS: f.rotation.z = -signf(f.position.x) * FOLD * smoothstep(0.0, 1.0, _fold)
	for w: String in _breath: for p: GPUParticles3D in _breath[w]: p.emitting = sim.sleds.cold[w] > 0.0; p.amount_ratio = clampf(sim.sleds.cold[w] * 1.4, 0.15, 1.0)
	var n := -1
	for id: int in game.things: if sim.items[id].kind == "Flask" and (sim.items[id].fuel > 0.0): n = id
	_puff.emitting = n >= 0; if n >= 0: var t: MillItem = game.things[n]; _puff.global_position = t.to_global(Vector3(0, 0.33, 0)); _puff.amount_ratio = clampf(sim.items[n].fuel, 0.2, 1.0)
