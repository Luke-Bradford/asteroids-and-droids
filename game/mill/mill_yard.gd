class_name MillYard
extends Node3D
## The steel in the hall: what holds, what gives, what the torch and the cold do to it, and what lies on H-4.

const JET := 7.0
## Nothing may be in this space over H-4 for it to get up. It ends inside its own outline, or what leans on its tail would count: size, and its middle from where it stands.
const KEEP := Vector3(1.75, 2.5, 3.0)
const KEEP_AT := Vector3(0, 1.62, 0.05)
## All that may lie on H-4 (kg) and not hold it down.
const SHRUGS := 60.0

var game: MillGame
var sim: MillSim
## What a carried length is touching just now: [place, normal, the other steel's id or -1], and how long ago.
var touching: Array = []
var _touched := 9.0
var _band := MeshInstance3D.new()
var _band_skin := MillLength.heat_skin()
var _band_of: Array = []
var _jets: Array = []
var _clear := 0.0
var _look := 0.0
var _heard: Array = []
var _smoke_wait := 0.0


func setup(g: MillGame) -> void:
	game = g; sim = g.sim; g.view.hall.put("Winch", MillMap.WINCH); _band.material_override = _band_skin; _band.visible = false; _band.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _band.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_band)


func lengths() -> Array[MillLength]:
	var out: Array[MillLength] = []
	for t: MillItem in game.things.values(): if t is MillLength: out.append(t)
	return out


## Tell the rules where a thing is now.
func keep(id: int) -> void: var t: MillItem = game.things[id]; sim.items[id].at = t.position; sim.items[id].turn = t.quaternion.normalized()


func step(dt: float) -> void:
	_strains(dt); _sift(dt); var lit := sim.working("hall"); for t in lengths(): if is_instance_valid(t): t.carries(lit)
	# The droid's own weight counts, wherever on the steel it stands.
	if game.follows(): _feel(dt); return
	var on := game.stands_on(); var other: MillLength = game.net.mate.stands_on() if game.net != null else null; var here := game.body.position; var weighs: float = MillMap.SHAPES[sim.shape].weighs + (game.things[game.carrying].mass if game.carrying >= 0 and game._tow == null else 0.0); var chained := false
	for t in lengths():
		if not is_instance_valid(t) or not game.things.has(t.id): continue
		var bears: Array = [[t.to_local(here), weighs]] if on == t else []; if other == t: bears.append([t.to_local(game.net.mate.at), MillMap.SHAPES[sim.bodies[1].shape].weighs])
		t.falls = game.rock.pull(t.position); t.hauled = sim.hauls() if t.on_winch() else 0.0; var k := t.bear(bears, sim.raised, dt, _heard); if t.on_winch() and t.held: chained = true
		if k >= 0: keep(t.id); sim.gains(); sim.give(t.id, k); t.hang(sim.raised)
	sim.jammed = chained
	for h: Array in _heard: game.air.at(h[0], h[1], h[2], h[3], h[4])
	_heard.clear(); _jet(dt); _over_hauler(dt); _feel(dt)


# --- the hoist ---------------------------------------------------------------------------------------------

## While the hoist pulls at what will not come, each place that holds it sheds its rust and creaks: whoever stands off sees what has to be cut.
const SHEDS := 0.45
var _pulls := 0.0
var shed: Array[Vector3] = []
func _strains(dt: float) -> void:
	if not (sim.jammed and sim.working("hoist")): _pulls = 0.0; return
	var feet := chained(); if feet.is_empty(): return
	var turn := int(_pulls / SHEDS); _pulls += dt
	if _pulls == dt:
		shed.clear(); for at in feet: _rust(at)
	elif int(_pulls / SHEDS) > turn: _rust(feet[turn % feet.size()])
## H-4, asked, pushes up against what lies on it, and that is where the rust comes off.
func heaves() -> void:
	shed.clear(); var middle := game.hauler.global_transform * KEEP_AT
	for t in weighs_on_hauler(): _rust((t as MillLength).nearest(_over(t), middle) if t is MillLength else t.global_position)
func _rust(at: Vector3) -> void:
	shed.append(at); var p := MillView.burst(Color(0.62, 0.32, 0.14), 0.6, 26, 1.3, 0.9, 9.0, 0.006); p.one_shot = true; p.explosiveness = 0.55; p.position = at; add_child(p); p.emitting = true; p.finished.connect(p.queue_free)
	game.view.smoulder(at); game.air.at("groan%d" % randi_range(1, 4), at, 0.5, randf_range(1.2, 1.7), 14.0)
## Where what hangs on the hoist's chain is fast to the ship.
func chained() -> Array[Vector3]:
	for t in lengths(): if t.on_winch(): return t.feet()
	return []
## After the hoist has slipped, rust goes on sifting down from each place that held, and now and then one of them ticks: whoever turns round sees and hears where they are.
const SIFTS := 50.0
const TICKS := 1.7
var _sifting: Array = []
var _sifted := 0.0
func sifts() -> void:
	_still(); _sifted = 0.0
	for at in chained(): var p := MillView.burst(Color(0.62, 0.32, 0.14), 0.6, 14, 1.5, 0.25, 4.0, 0.005); p.position = at; add_child(p); p.emitting = true; _sifting.append([at, p])
func _sift(dt: float) -> void:
	if _sifting.is_empty(): return
	var feet := chained(); var turn := int(_sifted / TICKS); _sifted += dt
	for s: Array in _sifting.duplicate():
		if not feet.any(func(f: Vector3) -> bool: return f.distance_to(s[0]) < 0.3): (s[1] as Node).queue_free(); _sifting.erase(s)
	if _sifted > SIFTS: _still()
	elif int(_sifted / TICKS) > turn and not _sifting.is_empty(): game.air.at("clank%d" % randi_range(1, 3), _sifting.pick_random()[0], 0.35, randf_range(1.9, 2.5), 16.0)
func _still() -> void:
	for s: Array in _sifting: (s[1] as Node).queue_free()
	_sifting.clear()


const MANY: Array[String] = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
func slipped() -> String:
	var n := chained().size(); if n == 0: return "The hoist slips."
	return "The hoist slips. What is on its chain is still fast in %s." % ("one place" if n == 1 else "%s places" % (MANY[n] if n < MANY.size() else "many"))


# --- the torch -------------------------------------------------------------------------------------------

func cut(t: MillLength, at: Vector3, dt: float) -> void: keep(t.id); sim.saw(t.id, t.to_local(at), dt)


## Where the torch has been held long enough to show: a line round the steel, getting hotter.
func show_as(dt: float) -> void:
	for t in lengths(): t.show_as(MillMap.WINCH, dt)
	var done := sim.sawn(); var s: Array = sim._saw; var on: MillLength = game.things.get(s[0]) if s[0] >= 0 else null
	if done <= 0.0 or on == null: _band.visible = false; _band_of = []; return
	var now := [s[0], s[1], s[2]]
	if now != _band_of: _band_of = now; _band.mesh = SteelMesh.band(on.steel.parts[s[1]], s[2], 0.010)
	_band.visible = true; _band.global_transform = on.global_transform; _band_skin.albedo_color = MillLength.heat_colour(done)


## New steel out of old: it keeps the speed it had.
func parted(id: int, made: Array, at: Vector3) -> void:
	var was: MillLength = game.things.get(id); var going := Vector3.ZERO; var spin := Vector3.ZERO; var middle := at
	if was != null: going = was.linear_velocity; spin = was.angular_velocity; middle = was.global_position; if game.carrying == id: game.let_go()
	game._forget(id)
	for n: int in made:
		game._embody(n); var t: MillLength = game.things[n]; t.glow(at)
		if not t.held: t.linear_velocity = going + spin.cross(t.global_position - middle); t.angular_velocity = spin
	game.air.at("strike", at, 0.8, 0.9, 16.0); game.air.at("clank%d" % randi_range(1, 3), at, 0.6, 0.6, 20.0); game.view.smoulder(at)


# --- fixing ------------------------------------------------------------------------------------------------

## What a length in the hands is up against.
func _feel(dt: float) -> void:
	_touched += dt
	if game.carrying < 0 or not game.things.get(game.carrying) is MillLength: touching = []; return
	var t: MillLength = game.things[game.carrying]; var s := PhysicsServer3D.body_get_direct_state(t.get_rid()); var found: Array = []
	for k in s.get_contact_count():
		var o := s.get_contact_collider_object(k); var at := s.get_contact_local_position(k)
		if found.any(func(f: Array) -> bool: return (f[0] as Vector3).distance_to(at) < 0.3): continue
		if o is MillLength: found.append([at, s.get_contact_local_normal(k), o.id])
		elif o is StaticBody3D and not o is AnimatableBody3D: found.append([at, s.get_contact_local_normal(k), -1])
	if not found.is_empty(): touching = found; _touched = 0.0
	elif _touched > 0.35: touching = []


## Fix what is in the hands to everything it touches.
func fix() -> bool:
	if touching.is_empty() or not game.things.get(game.carrying) is MillLength: return false
	if not sim.armed: game.hud.tell("No cutter, no weld.", "warn"); return true
	if not sim.takes_weld(game.carrying, touching): game.hud.tell("No more on this one. Start another.", "warn"); return true
	var id := game.carrying; var t: MillLength = game.things[id]; var at := t.global_transform; game.let_go(); var spots := touching.duplicate(); touching = []
	for f: Array in spots: game.arms.scorch(f[0], f[1])
	if game.follows(): game.net.ask("fix", [id, at.orthonormalized(), spots]); return true
	weld(id, at, spots); return true


## A length made fast where it lies to all that it touches: each a place, the way it faces, and the other steel or -1 for the ship.
func weld(id: int, at: Transform3D, spots: Array) -> void:
	keep(id); var last := id
	for f: Array in spots: if f[2] < 0: sim.fix(id, at, f[0], f[1])
	for f: Array in spots:
		if f[2] < 0 or not game.things.has(f[2]) or f[2] == last: continue
		keep(f[2]); var one := sim.fix(last, Transform3D(Basis(sim.items[last].turn as Quaternion), sim.items[last].at), f[0], f[1], f[2]); if one >= 0: last = one
	for f: Array in spots: game.air.at("spark", f[0], 0.7, 0.9, 12.0); game.view.smoulder(f[0])
	if last == id: rehang(id)


func fixed(id: int) -> bool: return not (sim.items[id].steel.pins as Array).is_empty()
func rehang(id: int) -> void: game._forget(id); game._embody(id)


# --- cold ---------------------------------------------------------------------------------------------------

## A burst pipe blows until the run is empty.
func burst(at: Vector3, way: Vector3) -> void:
	for s: float in [-1.0, 1.0]:
		var p := game.view.spray.duplicate() as GPUParticles3D; var m := (p.process_material as ParticleProcessMaterial).duplicate() as ParticleProcessMaterial; m.direction = Vector3.BACK; m.initial_velocity_min = 5.0; m.initial_velocity_max = 8.0; m.spread = 13.0; p.process_material = m; p.amount = 120; p.amount_ratio = 1.0; p.one_shot = false; add_child(p); p.global_transform = Transform3D(Basis.looking_at(-way * s, Vector3.RIGHT if absf(way.y) > 0.9 else Vector3.UP), at); p.emitting = true
		_jets.append({"node": p, "at": at, "way": way * s, "left": JET, "wait": 0.0})
	game.air.at("steam", at, 1.0, 0.7, 26.0); game.air.at("bank", at, 0.6, 1.3, 26.0); game.air.tremor = maxf(game.air.tremor, 0.25)


func _jet(dt: float) -> void:
	_look -= dt
	if _look <= 0.0:
		_look = 0.4; var spots: Array[Vector3] = []
		if sim.leaking() > 0.2: for k in 3: spots.append(MillMap.place("coolant", MillWindows.SPLIT + MillWindows.JET * 0.5 * k))
		for j: Dictionary in _jets: if j.left > 1.0: for k in 5: spots.append(j.at + j.way * (0.2 + k * 0.6))
		if not spots.is_empty(): for t in lengths(): for p in spots: MillSteel.chill(t.steel, t.to_local(p), 0.55)
	for j: Dictionary in _jets:
		j.left -= dt; (j.node as GPUParticles3D).amount_ratio = clampf(j.left / 3.0, 0.02, 1.0); if j.left < 0.0: (j.node as GPUParticles3D).emitting = false
		if j.left < -2.0: (j.node as Node).queue_free()
	_jets = _jets.filter(func(j: Dictionary) -> bool: return j.left >= -2.0)


# --- H-4 ------------------------------------------------------------------------------------------------------

const STIRS := 2.2
const WAITS := 11.0
var _stirred := false
func _over_hauler(dt: float) -> void:
	if sim.flags.has("hauler"): return
	_clear = _clear + dt if weighs_on_hauler().is_empty() else 0.0
	if _clear <= 1.0: _stirred = false; return
	if not _stirred: _stirred = true; sim._say("stirs", {})
	# It takes its time over it, so that whoever freed it is there to see.
	if _clear > STIRS and game.dread.sees(game.hauler.position + Vector3(0, 1.0, 0)) or _clear > WAITS: sim.flags.hauler = true; game.free_hauler()


## What a steel is called in the middle of a sentence: by the part that is meant, or by the heaviest of it.
func named(id: int, part := -1) -> String:
	if not sim.items.has(id) or not sim.items[id].has("steel"): return "thing"
	if part >= 0 and part < sim.items[id].steel.parts.size(): return String(MillSteel.NAMES.get(sim.items[id].steel.parts[part].p, "thing")).to_lower()
	var best := ""; var most := -1.0
	for p: Dictionary in sim.items[id].steel.parts: var kg: float = MillSteel.SHAPES[p.p][0] * p.l; if kg > most: most = kg; best = MillSteel.NAMES.get(p.p, "thing")
	return best.to_lower()


## What is in its way.
func across() -> String: return "A %s is fixed across its way." % named(game.hauler.shut_by, game.hauler.shut_part)


## Why H-4 stays down: the worst of what is over it, and whether that hangs, is held or only lies there.
func keeps_down() -> String: var lies := lies_on(); return "It is getting up." if lies == "" else "It cannot get up. " + lies
func lies_on() -> String:
	var all := weighs_on_hauler(); if all.is_empty(): return ""
	all.sort_custom(func(a: MillItem, b: MillItem) -> bool: return a.mass > b.mass); var t := all[0] as MillLength; var next := all[1] as MillLength if all.size() == 2 else null
	var more := "" if all.size() == 1 else " So is a %s." % named(next.id, _over(next)) if next != null and t != null and next.pinned() and t.pinned() and not t.on_winch() else " And %d more." % (all.size() - 1)
	if t == null: return "There is something on it still." + more
	return ("The %s on the crane's chain hangs too low over it." if t.on_winch() else "A %s is fixed across it." if t.pinned() else "A %s lies over it.") % named(t.id, _over(t)) + more


## Which part of a steel is the one over it: the heaviest of those that are.
func _over(t: MillLength) -> int:
	var best := -1; var most := -1.0
	for h in _in_keep():
		if h.collider != t: continue
		var p: Dictionary = t.steel.parts[h.shape]; var kg: float = MillSteel.SHAPES[p.p][0] * p.l; if kg > most: most = kg; best = h.shape
	return best


func _in_keep() -> Array[Dictionary]:
	var q := PhysicsShapeQueryParameters3D.new(); var b := BoxShape3D.new(); b.size = KEEP; q.shape = b; q.transform = game.hauler.global_transform * Transform3D(Basis.IDENTITY, KEEP_AT); q.collision_mask = 2; return get_world_3d().direct_space_state.intersect_shape(q, 16)


## Everything lying in the space H-4 needs to get up.
func weighs_on_hauler() -> Array[MillItem]:
	var out: Array[MillItem] = []
	for h in _in_keep(): if h.collider is MillItem and h.collider not in out: out.append(h.collider)
	# Scrap and ends it can lift off itself. What it cannot is what has to be cut.
	var all := 0.0; for t in out: all += t.mass
	if all < SHRUGS: out.clear()
	return out
