extends "res://tests/mill_play.gd"
## What one droid sees of another, measured. The player here really takes hold of each thing, and a MillMate is stood in the same place and told what the net
## would have told it, so that what is measured is what somebody aboard with them would have seen.
## AAD_SANDBOX=1 PART=holds|end|arms|shape|sun godot --path game -s tests/mate_play.gd

var net_: MillNet
var m: MillMate
## Ten metres of bare floor all round.
const FLOOR := Vector3(6.0, 0.05, 12.0)
## One's own arm, its ram run right out.
const OWN_ARM := 1.85
## What else it says it is at.
var also := {}


func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; g.sim.flags.ground = true; var part := OS.get_environment("PART"); _comes()
	for p: String in ["holds", "end", "arms", "shape", "sun"]: if part in ["", p]: await call("_" + p)
	_goes(); check(_errors.count == 0, "no script or shader errors"); print("MATE PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


# --- a mate without a net ------------------------------------------------------------------------

func _comes() -> void:
	net_ = MillNet.new(); net_.game = g; net_.sim = g.sim; net_.host = false; m = net_.mate; g.add_child(m); m.setup(g, 1); m.set("apart", true); m.arrive(g.body.position)
func _goes() -> void: m.queue_free(); net_.free()
## Told what this player does, as the net tells it, for so many seconds; the two stand in one place, so the mate is solid to nothing.
func told(seconds: float, as_shape := "") -> void:
	var t := g.sim.time; var last := t; var due := 0.0
	while g.sim.time - t < seconds:
		await process_frame; var dt := g.sim.time - last; last = g.sim.time; due -= dt
		if dt <= 0.0: continue
		g.sim.bodies[1].shape = as_shape if as_shape != "" else g.sim.bodies[0].shape
		if due <= 0.0: due = MillNet.MOVES; m.hear(net_._pose().merged(also))
		if also.has("end"): (g.ropes[also.end[0]] as MillRope).hold(also.end[1], m.end_at(also.end[2]) if m.has_method("end_at") else also.end[2])
		m.step(dt); m.body.collision_layer = 0; m.show_as(dt)


# --- measures ------------------------------------------------------------------------------------

## The body of it that nothing may go through: hull and head, whatever is fixed to them, and no arms or legs.
func hull() -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []; var limbs: Array[Node] = []
	for l: Dictionary in m.walker.legs: limbs.append(l.hip)
	for a: Dictionary in m.walker.arms: limbs.append(a.upper)
	for n: MeshInstance3D in m.walker.find_children("*", "MeshInstance3D", true, false): if not limbs.any(func(l: Node) -> bool: return l.is_ancestor_of(n)): out.append(n)
	return out


static func inside(box: AABB, p: Vector3) -> float: var a := (p - box.position); var b := box.end - p; return minf(minf(minf(a.x, a.y), a.z), minf(minf(b.x, b.y), b.z))
static func points(mesh: Mesh) -> PackedVector3Array:
	if not _points.has(mesh): _points[mesh] = mesh.get_faces()
	return _points[mesh]
static var _points := {}
static func solid(mesh: Mesh) -> TriangleMesh:
	if not _solid.has(mesh): _solid[mesh] = mesh.generate_triangle_mesh()
	return _solid[mesh]
static var _solid := {}


## How deep a thing goes into the hull, metres: the hull's own points in the box of the thing, and a grid through the box in the boxes of the hull's parts.
func sunk(t: Node3D) -> float:
	var worst := 0.0; var of := look_of(t); var box := of.mesh.get_aabb(); var by := of.global_basis.get_scale().x
	for h in hull():
		var into := of.global_transform.affine_inverse() * h.global_transform; var at := points(h.mesh); for k in range(0, at.size(), maxi(1, at.size() / 900)): worst = maxf(worst, inside(box, into * at[k]) * by)
	return worst


static func look_of(t: Node3D) -> MeshInstance3D: return t.model if t is MillItem else t as MeshInstance3D if t is MeshInstance3D else t.find_children("*", "MeshInstance3D", true, false)[0]


## From a place in the world to the nearest of a thing's surface.
func off(t: Node3D, p: Vector3) -> float:
	var of := look_of(t); var q := of.global_transform.affine_inverse() * p; var at := points(of.mesh); var best := INF
	for k in range(0, at.size(), 3): best = minf(best, q.distance_to(_on(q, at[k], at[k + 1], at[k + 2])))
	return best * of.global_basis.get_scale().x
static func _on(p: Vector3, a: Vector3, b: Vector3, c: Vector3) -> Vector3:
	var n := (b - a).cross(c - a); if n.length_squared() > 1e-14:
		var f := p - n * ((p - a).dot(n) / n.length_squared()); if (b - a).cross(f - a).dot(n) >= 0.0 and (c - b).cross(f - b).dot(n) >= 0.0 and (a - c).cross(f - c).dot(n) >= 0.0: return f
	var out := a; for e: Array in [[a, b], [b, c], [c, a]]: var q := Geometry3D.get_closest_point_to_segment(p, e[0], e[1]); if q.distance_to(p) <= out.distance_to(p): out = q
	return out


## The place on the palm of a hand of its that rests on what it holds.
func palm(a: Dictionary) -> Vector3: return (a.palm as Node3D).global_transform * (MillArms.GRIP * Vector3(signf((a.upper as Node3D).position.x), 1, 1))
func gaps(t: Node3D) -> Array: return m.walker.arms.map(func(a: Dictionary) -> float: return snappedf(off(t, palm(a)), 0.001))


# --- carried things ------------------------------------------------------------------------------

const THINGS: Array[String] = ["JunkCase", "JunkRack", "JunkBeam", "JunkPanel", "Canister", "PartFuse", "CableCoil"]
func bring(kind: String, at: Vector3, turn := 0.0) -> MillItem: var n: int = g.sim.add(kind, at, turn); g._embody(n); return g.things[n]
func bar(shape: String, long: float, at: Vector3, turn := Quaternion.IDENTITY) -> MillItem: var n := g.sim.add_steel(MillSteel.whole([MillSteel.part(shape, long)]), at, turn); g._embody(n); return g.things[n]


func carried(t: MillItem, name_: String, both := true) -> void:
	for pitch: float in [0.0, -0.7, 0.5]:
		g.pitch = pitch; await told(1.2); if not check(g.carrying == t.id, "%s in hand" % name_): return
		var deep := sunk(t); var far := gaps(t); check(deep < 0.02, "%s, looking %.1f: %.3f m into the body" % [name_, pitch, deep]); var near: float = far.max() if both else far.min(); check(near < 0.04, "%s, looking %.1f: hands %s m off it" % [name_, pitch, far])


func _holds() -> void:
	for kind in THINGS:
		await put(FLOOR); g.yaw = 0.0; g.pitch = 0.0; var t := bring(kind, FLOOR + Vector3(0, 1.0, -1.4)); await frames(2); g.in_hand(t.id); print("  ", kind, " ", t.model.mesh.get_aabb().size.snapped(Vector3.ONE * 0.01), " size ", snappedf(t.size, 0.01))
		await carried(t, kind, t.size > 0.21); g.let_go(); g.sim.items[t.id].where = "gone"; g._forget(t.id); await frames(3)
	for turn: float in [0.0, 0.5, PI / 2]:
		await put(FLOOR); g.yaw = 0.0; g.pitch = 0.0; var t := bar("beam", 2.4, FLOOR + Vector3(0, 1.0, -1.6), Quaternion(Vector3.UP, turn)); await frames(2); print("  beam ", t.mass, " kg, heavy ", g.sim.heavy(t.id)); g.in_hand(t.id)
		await carried(t, "beam turned %.1f" % turn); g.let_go(); g.sim.items[t.id].where = "gone"; g._forget(t.id); await frames(3)


	for kind: String in ["JunkCase", "JunkPanel"]:
		await put(FLOOR); g.yaw = 0.0; g.pitch = 0.0; var t := bring(kind, FLOOR + Vector3(0, 1.0, -1.4)); await frames(2); g.in_hand(t.id); await told(1.0); key(KEY_W, true); await told(0.6); var worst := 0.0; var deep := 0.0
		for k in 20:
			if k == 10: key(KEY_W, false); key(KEY_S, true)
			await told(0.05); worst = maxf(worst, gaps(t).max()); deep = maxf(deep, sunk(t))
		key(KEY_S, false); check(worst < 0.08, "%s, walking: hands no more than %.3f m off it" % [kind, worst]); check(deep < 0.02, "%s, walking: %.3f m into the body" % [kind, deep]); g.let_go(); g.sim.items[t.id].where = "gone"; g._forget(t.id); await frames(3)
	await _as_told()
	await _in_jaws()


## As it is over the net: told twenty times a second that it walks, turns and carries, and the thing drawn after what was told. It must stay in its hands.
func _as_told() -> void:
	await put(FLOOR); g.yaw = 0.0; g.pitch = 0.0; var t := bring("JunkCase", FLOOR + Vector3(0, 1.0, -1.4)); await frames(2); g.in_hand(t.id); await told(1.2); var at_rest := Transform3D(Basis(Vector3.UP, g.yaw), g.body.position).affine_inverse() * t.transform; g.let_go(); t.freeze = true; await put(FLOOR + Vector3(0, 0, 6))
	var pose := net_._pose(); var to := t.transform; var dt := 1.0 / 60.0; var worst := 0.0; var deep := 0.0; var shook := 0.0; var was := Vector3.INF; var at := FLOOR; var turn := 0.0
	for k in 180:
		var pace := -3.0 if k < 80 else 3.0 if k < 140 else 0.0; at.z += pace * dt; turn += 1.5 * dt * float(k > 100)
		if k % 3 == 0: pose.at = at; pose.yaw = turn; to = Transform3D(Basis(Vector3.UP, turn), at) * at_rest; pose.hold = [t.id, to]; m.hear(pose.duplicate())
		t.transform = Transform3D(Basis(t.quaternion.slerp(to.basis.get_rotation_quaternion(), 0.24)), t.position.lerp(to.origin, 0.24)); m.step(dt); m.show_as(dt); if k % 30 == 0: await process_frame
		if k < 30: continue
		var where := m.walker.global_transform.affine_inverse() * look_of(t).global_position; if was != Vector3.INF: shook = maxf(shook, where.distance_to(was))
		was = where; if k % 4 == 0: worst = maxf(worst, gaps(t).max()); deep = maxf(deep, sunk(t))
	check(worst < 0.05, "told that it walks with a case: hands no more than %.3f m off it" % worst); check(deep < 0.03, "told that it walks with a case: %.3f m into the body" % deep); check(shook < 0.02, "told that it walks with a case: it shakes %.3f m in its hands from one picture to the next" % shook)
	g.sim.items[t.id].where = "gone"; g._forget(t.id); await frames(3)


## The little one's: on the floor, looking ahead.
func _in_jaws() -> void:
	for kind: String in ["PartFuse", "JunkCase"]:
		await put(FLOOR); g.sim.bodies[0].shape = "climber"; g._be("climber"); g.yaw = 0.0; g.pitch = 0.0; var t := bring(kind, FLOOR + Vector3(0, 0.5, -0.9)); await frames(2); g.in_hand(t.id); await told(1.2); if not check(g.carrying == t.id, "%s in the jaws" % kind): continue
		var jaws: Vector3 = m.legs.model.body.global_transform * Vector3(0, -0.03, -0.38); var far := off(t, jaws); check(far < (0.06 if kind == "PartFuse" else 0.16), "climber with %s: %.3f m from its jaws" % [kind, far]); g.let_go(); g.sim.items[t.id].where = "gone"; g._forget(t.id); await frames(3)
	g.sim.bodies[0].shape = "walker"; g._be("walker")


# --- the end of a cable --------------------------------------------------------------------------

## How much of a thing is to be seen from a place, past all there is of the other droid: 0 to 1.
func seen(t: MeshInstance3D, from: Vector3) -> float:
	var all := m.walker.find_children("*", "MeshInstance3D", true, false).filter(func(n: MeshInstance3D) -> bool: return n.is_visible_in_tree()); var at := points(t.mesh); var much := 0; var of := 0
	for k in range(0, at.size(), maxi(1, at.size() / 120)):
		var to := t.global_transform * at[k]; to += (from - to).normalized() * 0.004; of += 1
		if not all.any(func(n: MeshInstance3D) -> bool: var back := n.global_transform.affine_inverse(); return not solid(n.mesh).intersect_segment(back * from, back * to).is_empty()): much += 1
	return float(much) / of


## The player takes an end and gives its place over to the mate, who then has it alone.
func _end() -> void:
	join("pilot", "printer"); var c: int = g.ropes.keys().back(); var rope: MillRope = g.ropes[c]
	for pitch: float in [0.0, -0.7, 0.5]:
		await put(FLOOR); g.yaw = 0.0; g.pitch = pitch; g._hold_cable(c, 0); await idle(0.3); check(g.holding == [c, 0], "a cable end in hand"); also = {"end": [c, 0, g.hand()]}; g.holding = []; await told(1.2)
		var plug := MillArms._look(rope.plugs[0]); var mid := plug.global_transform * plug.mesh.get_aabb().get_center(); var deep := 0.0; for h in hull(): deep = maxf(deep, inside(h.mesh.get_aabb(), h.global_transform.affine_inverse() * mid) * h.global_basis.get_scale().x)
		var much: Array = [0.0, 0.6, -0.6].map(func(turn: float) -> float: return snappedf(seen(plug, FLOOR + Basis(Vector3.UP, turn) * Vector3(0, 0, -3.0) + Vector3(0, MillGame.EYE, 0)), 0.01))
		check(deep < 0.01, "cable end, looking %.1f: %.3f m inside the body" % [pitch, deep]); check(much.min() > 0.2, "cable end, looking %.1f: seen from before it and from either side %s" % [pitch, much]); var far: float = off(plug, palm(m.walker.arms[1])); check(far < 0.04, "cable end, looking %.1f: right hand %.3f m off it" % [pitch, far]); also = {}


## How long each of one's own arms is drawn, from the shoulder to the wrist; how much its ram is stretched; and how far its palm is from what it holds.
func own(t: Node3D) -> Array:
	var all := g.arms._all.global_transform; return g.arms._arms.map(func(a: MillArms.Arm) -> Array: var hand := all * (a.parts.palm as Node3D).transform; return [snappedf((g.arms.global_transform * a.shoulder).distance_to(hand.origin), 0.01), snappedf((a.parts.ram3 as Node3D).transform.basis.get_scale().z, 0.01), snappedf(off(t, hand * (MillArms.GRIP * Vector3(a.side, 1, 1))), 0.01) if a.holds else 0.0])
## The same after `seconds`, and that no arm is longer than it is, nor any hand far from what it holds.
func own_arms(t: MillItem, name_: String, seconds: float, near := 0.05) -> void:
	var worst := [0.0, 0.0]; var from := g.sim.time
	while g.sim.time - from < seconds: await process_frame; for o: Array in own(t): worst[0] = maxf(worst[0], o[0]); worst[1] = maxf(worst[1], o[1])
	var last := own(t); var ends: Array = last.map(func(o: Array) -> float: return o[2]); check(worst[0] <= OWN_ARM and worst[1] <= 1.001, "%s: own arms no longer than they are: %.2f m, rams drawn %.2f times as long" % [name_, worst[0], worst[1]]); check(ends.max() < near, "%s: and hands on it: %s" % [name_, last])
func away(t: MillItem) -> void: g.let_go(); g.sim.items[t.id].where = "gone"; g._forget(t.id); await frames(3)


func _arms() -> void:
	for kind: String in THINGS + ["JunkChair", "JunkFan", "JunkPipe", "JunkDrum", "JunkMotor", "Husk", "SledLeft", "SledCell", "Gyre", "Foil", "Flask", "Rubble"]:
		await put(FLOOR); g.yaw = 0.0; g.pitch = 0.0; var t := bring(kind, FLOOR + Vector3(0, 1.0, -1.4)); await frames(2); g.in_hand(t.id); await own_arms(t, kind, 1.2); await away(t)
	for long: float in [2.4, 3.1]:
		for turn: float in [0.0, 0.5, PI / 2]:
			await put(FLOOR); g.yaw = 0.0; g.pitch = 0.0; var t := bar("beam", long, FLOOR + Vector3(0, 1.0, -1.6), Quaternion(Vector3.UP, turn)); await frames(2); g.in_hand(t.id); await own_arms(t, "beam of %.1f turned %.1f" % [long, turn], 1.2); await away(t)
	# Taken by one end and drawn backwards, as anybody drags it.
	for turn: float in [0.0, 0.5, PI / 2]:
		await put(FLOOR); g.yaw = 0.0; var way := Basis(Vector3.UP, turn) * Vector3.RIGHT; var t := bar("girder", 4.0, FLOOR + Vector3(0, 0.25, -1.4) + way * 1.8, Quaternion(Vector3.UP, turn)); await idle(0.8); await face(FLOOR + Vector3(0, 0.25, -1.4) + way * 0.1); g._haul(t.id); g.pitch = -0.4
		key(KEY_S, true); await own_arms(t, "girder dragged, turned %.1f" % turn, 2.0, 0.12); key(KEY_S, false); check(g.carrying == t.id, "still has hold of it"); await away(t)


# --- one body for another ------------------------------------------------------------------------

## The highest there is to be seen of the other droid above the floor, now: none of what has come away.
func tall() -> float:
	var high := 0.0
	for n: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		if n == m._beam or not n.is_visible_in_tree() or n.get_surface_override_material(0) == MillReclaim._nothing(): continue
		var skin := n.get_surface_override_material(0) as ShaderMaterial; if skin != null and skin.get_shader_parameter("gone") != null and float(skin.get_shader_parameter("gone")) > 0.5: continue
		var box := n.global_transform * n.mesh.get_aabb(); high = maxf(high, box.end.y - m.at.y)
	return high


## It is told that the other is now something else, and half a second after that, as it is by the net, that it stands before the printer.
func _shape() -> void:
	var printed := MillMap.place("printer", MillFirstSight.STANDS)
	for way: Array in [["walker", "climber"], ["climber", "walker"]]:
		await put(FLOOR); g.yaw = 0.0; g.pitch = 0.0; g.sim.bodies[1].shape = way[0]; m.arrive(FLOOR); var pose := net_._pose(); var dt := 1.0 / 60.0; var high: Array[float] = []; var there: Array[float] = []
		for k in 220:
			pose.at = FLOOR if k < 90 else printed; if k == 60: g.sim.bodies[1].shape = way[1]
			if k % 3 == 0: m.hear(pose.duplicate())
			m.step(dt); m.show_as(dt); high.append(tall()); there.append((m.legs.model if m.climbs() else m.walker).global_position.distance_to(printed)); if k % 20 == 0: await process_frame
		var old := high[59]; var new := high[219]; var turns := 0; var least := INF; for k in range(60, 220): least = minf(least, high[k]); turns += int(absf(high[k] - old) > 0.02 and absf(high[k] - new) > 0.02)
		check(turns >= 24 and turns <= 90, "%s to %s: %d pictures of it on the way, %.2f s" % [way[0], way[1], turns, turns * dt]); check(least < minf(old, 0.75), "%s to %s: it folds down, from %.2f m to %.2f m" % [way[0], way[1], old, least]); check(there[219] < 0.1, "%s to %s: it stands where it was set down" % way)
		check(m.walker.visible == (way[1] == "walker") and m.legs.visible == (way[1] == "climber"), "%s to %s: one body and no more" % way)


# --- one's own arms in the sun --------------------------------------------------------------------

## Out on the rope to H-4, with the sun in plain sight, they give back less of it, and what is written on them too; under the hall's lamps they are as they were painted.
func _sun() -> void:
	g.sim.port = 1.0; var l := MillTender.ROPE; var given := func() -> Array: return [g.arms._stopped, (g.arms._all.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).get_instance_shader_parameter("stopped"), g.arms._inks[0].get_shader_parameter("stopped"), g.arms._own.light_energy]
	await put(FLOOR); await idle(1.0); var was: Array = given.call(); check(was[0] == 0.0 and absf(was[3] - MillArms.BY_THEM) < 0.01, "in the hall they are as they were painted: %s" % [was])
	await put(l.at(20.0) + l.side(20.0) * MillFloat.OFF - Vector3(0, MillGame.EYE, 0)); g.floats.take(20.0, l); await idle(2.5); check(g._sunned == 1.0, "the sun is on the rope, and nothing unseen is in its way: %.1f" % g._sunned)
	var now: Array = given.call(); check(now[0] > 0.6 and now[0] < 0.75 and is_equal_approx(now[1], now[0]) and is_equal_approx(now[2], now[0]) and now[3] < 0.01, "and they give back a third of it: %s" % [now])
	g.floats.leave(); await put(Vector3(24.4, 0.05, 125.0)); await idle(2.5); check(g._sunned == 0.0, "but close under her side they are in her shadow: %.1f at %s" % [g._sunned, g.camera.global_position]); g.floats.leave(); await put(FLOOR)
