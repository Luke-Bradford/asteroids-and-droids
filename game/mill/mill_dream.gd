class_name MillDream
extends Node3D
## A droid in its stall, and the days going by before it: eyes shut while the ship goes on without it, then open for a moment on the
## hall as it has become, and shut again. The rules of it are MillSleep's.

## Seconds the lids take, how long they stay up, how many times they open in a sleep of each length, and how long a frame may be kept.
const LIDS := 0.7
const OPENS := 2.4
const TIMES: Array[int] = [2, 3, 5, 4, 5]
const BUSY := 9000
## Where the eye is in a stall and the feet are, how far the head turns in there, and where one steps out to.
const EYE := Vector3(0, 1.42, 0.30)
const FEET := Vector3(0, 0.05, 0.42)
const TURNS := Vector2(1.15, 0.75)
## On a stool the eye is lower, and one gets up backwards, for before it there is a bed.
const SEATED := Vector3(0, 1.13, 0.06)
const BACK := Vector3(0, 0.05, -0.95)
const STEPS := Vector3(0, 0.05, 1.55)
## Where it stands to look at who is asleep, and how often it does after the first time.
const COMES := Vector3(-0.5, 0.0, 2.7)
const AGAIN := 0.35
## What somebody left at the foot of the stall.
const CUP := Vector3(0.52, 0.004, 1.30)
## Where the garden comes up again, from the first of it, and how big each gets.
const PATCH: Array = [[Vector3(0.34, 0, 0.16), 0.95, 70.0], [Vector3(-0.30, 0, 0.26), 0.75, 200.0], [Vector3(0.10, 0, -0.38), 1.1, 310.0], [Vector3(-0.42, 0, -0.16), 0.85, 20.0], [Vector3(0.58, 0, -0.22), 0.7, 130.0]]

var game: MillGame
var sim: MillSim
## How far shut the eyes are.
var shut := 0.0
var _phase := ""
var _age := 0.0
var _to := 0.0
var _part := 0.0
var _slept := false
var _lay := false
var _visited := false
var _cup: Node3D
var _patch: Array[Node3D] = []


func setup(g: MillGame) -> void:
	game = g; sim = g.sim; _cup = g.view.crew.put("Cup", Vector3.ZERO); _cup.reparent(self, false); _cup.transform = Transform3D(Basis(Vector3.UP, 0.9), MillSleep.STALLS[0] + CUP); _cup.visible = false
	for p: Array in PATCH: var m := g.view.hall.put("Shoot", Vector3.ZERO, 0, true); m.reparent(g.view.shoot, false); m.position = p[0]; m.rotation.y = deg_to_rad(p[2]); m.visible = false; _patch.append(m)


func stall() -> int: return sim.sleep.lies[sim.acting]
func lying() -> bool: return stall() >= 0
func eye() -> Vector3: return sees(stall())
## Where the eye is of whoever is in stall `k`, or on that stool.
static func sees(k: int) -> Vector3: return MillSleep.stall(k) * (SEATED if k >= MillSleep.SITS else EYE)
## The yaw of somebody who lies there looking straight out. Turning is about -z, and a stall looks along its z.
func faces() -> float: return wrapf(PI + deg_to_rad(MillSleep.FACING[stall()]), -PI, PI)


func lie(k: int) -> void:
	var no := game.ask("lie", [k]); if no != "": game.hud.tell(no, "warn"); return
	game.yaw = faces(); game.pitch = -0.03; game.air.at("servo", eye(), 0.6, 0.7); game.air.at("grab", eye(), 0.5, 0.6); if game.climbing(): game.climb.frame = Basis.IDENTITY


func rise() -> void:
	var k := stall(); if game.ask("rise", []) != "": return
	game.body.position = MillSleep.stall(k) * (BACK if k >= MillSleep.SITS else STEPS); game.body.velocity = Vector3.ZERO; game._was_at = game.body.position; game.air.at("servo", sees(k), 0.6, 0.9)


## A key, for somebody in a stall.
func key(event: InputEvent) -> void:
	var c := game.settings.controls; var s := sim.sleep
	if c.is_for(event, "hop") or s.asleep and c.is_for(event, "use"): rise(); return
	if s.asleep: return
	for way: Array in [["forward", 1], ["back", -1]]:
		if c.is_for(event, way[0]): game.ask("span_to", [s.other(sim, way[1])]); game.air.at("click", eye(), 0.3)
	if not c.is_for(event, "use"): return
	var no := game.ask("doze", []); if no != "": game.hud.tell(no, "warn")
	elif not s.asleep: game.hud.tell("The other droid is still up.")


func offers() -> Array:
	if sim.sleep.asleep: return [["hop", "Wake"]]
	return ([["forward", "Longer"], ["back", "Shorter"]] if sim.sleep.choices(sim) > 1 else []) + ([["use", "Sleep"]] if not sim.sleep.willing[sim.acting] else []) + [["hop", "Rise"]]


## What the ship says to somebody lying there.
func aim() -> Array[String]:
	var s := sim.sleep; if s.asleep: return ["Day %d" % (int(s.gone) + 1), ""]
	return [s.named(sim), s.says(sim)]


func step(dt: float) -> void:
	var s := sim.sleep; s.company = 2 if game.net != null and not game.net.alone() else 1; s.rests = game.hauler.resting
	if lying(): game.body.position = MillSleep.stall(stall()) * (Vector3(0, 0.05, 0) if stall() >= MillSleep.SITS else FEET); game.body.velocity = Vector3.ZERO; game._was_at = game.body.position
	if s.asleep and not _slept: _slept = true; _phase = "shuts"; _age = 0.0; _part = minf(s.left, s.lasts(sim) * MillSleep.DAY) / TIMES[s.span]
	elif _slept and not s.asleep: _slept = false; _phase = ""; _woken()
	if game.follows(): return
	if not s.asleep: shut = move_toward(shut, 0.0, dt / LIDS); return
	_age += dt
	match _phase:
		"shuts":
			shut = move_toward(shut, 1.0, dt / LIDS); if shut < 1.0: return
			_leave(); game.keep(); _to = maxf(0.0, s.left - _part); _phase = "passes"
		"passes": _pass()
		"opens":
			shut = move_toward(shut, 0.0, dt / LIDS); if _age > OPENS: _phase = "shuts"


## Are the rules ahead of what is to be seen, in the middle of a night?
func passing() -> bool: return _phase == "passes"


## As much of it as there is time for in this frame.
func _pass() -> void:
	var s := sim.sleep; var from := Time.get_ticks_usec(); while s.asleep and s.left > _to + 0.001 and Time.get_ticks_usec() - from < BUSY: s.pass_by(sim, minf(s.left - _to, s.bit(sim))); if sim.intake.due: game.rock.lance()
	# What happened while nobody looked is not heard one by one: only what woke them, and what the ship remembers.
	sim.events = sim.events.filter(func(e: Dictionary) -> bool: return e.what in MillSleep.WAKES or e.what in ["remember", "bite"])
	if s.asleep and s.left > _to + 0.001: return
	settle(); if not s.asleep: return
	_phase = "opens"; _age = 0.0; _pass_by_you()


## Everything where the rules now have it.
func settle() -> void:
	game.rock.mend()
	for id: int in game.things.keys(): if sim.items[id].where == "gone": game.lost(id); game._forget(id)
	for id: int in sim.items:
		game._embody(id); if not game.things.has(id) or sim.items[id].where != "world": continue
		var t: MillItem = game.things[id]; if t.position.distance_to(sim.items[id].at) < 0.4: continue
		t.loose(); t.position = sim.items[id].at; t.linear_velocity = Vector3.ZERO; t.angular_velocity = Vector3.ZERO; t.reset_physics_interpolation()


## Something may be seen at it when the eyes come open: H-4 somewhere on its rounds, or what walks in the dark, come to look.
func _pass_by_you() -> void:
	if sim.sleep.hers() or sim.sleep.lies.any(func(k: int) -> bool: return k >= MillSleep.SITS): return
	if sim.sleep.cleared > 0: game.hauler.turn_up()
	if not sim.sleep.dark or not sim.flags.has("hall") or sim.sleep.gone < 0.3 or _visited or (sim.flags.has("watched") and randf() > AGAIN): return
	_visited = game.dread.watch_over(MillSleep.STALLS[maxi(0, stall())] + COMES); if _visited: sim.flags.watched = true
func _leave() -> void: if game.dread.over: game.dread.over = false; game.dread._rest()


func _woken() -> void:
	var s := sim.sleep; _visited = false; game.dread.over = false; game.dread.wait = maxf(game.dread.wait, 90.0); game.air.at("good", game.camera.position, 0.35, 0.7)
	if s.gone > 0.02: var n := roundi(s.gone); game._title(MillSleep.NAMES[s.span].to_upper() if s.span < MillSleep.SPANS.size() and absf(s.gone - MillSleep.SPANS[s.span]) < 0.01 else ("%d DAYS" % n if n > 1 else ("ONE DAY" if n == 1 and s.gone > 0.9 else ("%d HOURS" % roundi(s.gone * 24.0) if s.gone > 1.5 / 24.0 else "AN HOUR"))), 3.5)
	if game.follows(): return
	settle(); if s.why != "": game.get_tree().create_timer(0.8).timeout.connect(game.hud.tell.bind(s.why, "good" if s.why in [MillSleep.BRIM, MillVoyage.THERE, MillAft.DRY] else "warn"))
	if s.cleared > 0: game.hud.tell("H-4 has cleared %d thing%s away." % [s.cleared, "" if s.cleared == 1 else "s"])
	if s.carried > 0: game.hud.tell("K-2 has brought %d block%s of ice over." % [s.carried, "" if s.carried == 1 else "s"])
	# Whoever waters the garden has been by.
	if s.dark and s.gone > 0.4 and sim.flags.has("ended"): sim.flags.cup = true


func show_as(_dt: float) -> void:
	if _cup.visible != sim.flags.has("cup"): _cup.visible = sim.flags.has("cup")
	var l := sim.sleep.leaf()
	for k in _patch.size(): var u := smoothstep(0.0, 1.0, clampf(l * (PATCH.size() + 1.0) / 2.0 - k * 0.5, 0.0, 1.0)); _patch[k].visible = u > 0.02; _patch[k].scale = Vector3.ONE * maxf(0.02, u * PATCH[k][1])
