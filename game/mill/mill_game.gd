class_name MillGame
extends Node3D
## The mill hall, played: M-1 walking, carrying, plugging, cutting and mending.

const SAVE := "user://mill.save"
## How much of one's own pace a great weight can be pushed at where nothing falls.
const ADRIFT := 0.22
## Whoever goes faster than this runs.
const HURRIES := 4.4
const REACH := 3.2
const EYE := 1.34

var sim := MillSim.new()
var view := MillView.new()
var air := MillAir.new()
var shards := MillShards.new()
var arms := MillArms.new()
var hud := MillHud.new()
var eye := MillEye.new()
var menu := Menu.new()
var hauler := MillHauler.new()
var yard := MillYard.new()
var climb := MillClimb.new()
## How it gets about where nothing falls, and along the tender's line.
var floats: MillFloat
var dray := MillDray.new()
var deep := MillDeep.new()
var gallery := MillGallery.new()
var ahead := MillAhead.new()
var footing := MillFooting.new()
var trail := MillTrail.new()
var yards := MillYards.new()
var kettle := MillKettleRoom.new()
var parasol := MillParasolRoom.new()
var sleeves := MillSleeves.new()
var gate := MillGateRoom.new()
var forty := MillFortyRoom.new()
var lead := MillLead.new()
var caster := MillCaster.new()
var tom := MillTom.new()
var hull := MillKettleHull.new()
var lee := MillParasolHull.new()
var arch := MillGateHull.new()
var nurse := MillNurseBody.new()
var line := MillLine.new()
var gas := MillGas.new()
var dread := MillDread.new()
var lamps := MillLamps.new()
var rock := MillRock.new()
var boats := MillBoats.new()
var porch := MillPorch.new()
var plot := MillPlot.new()
var feed := MillFeed.new()
var run := MillRun.new()
var vigil := MillVigil.new()
var dream := MillDream.new()
var panes := MillPanes.new()
var cabin := MillCabin.new()
var first_sight := MillFirstSight.new()
var settings := Settings.load_or_new()
## Nobody is playing: what is done here is never kept, and no save is looked for. So it is for whatever a script runs, asked or not: a test must never write over somebody's game.
var sandbox := Settings.testing()
var body := CharacterBody3D.new()
var camera := Camera3D.new()
## The droid's own lamp: how bright a metre off where there is no other light, and where there is. Its beam is brightest in the middle and
## fades all the way out to beyond the edge of what one sees: a rim one can point at is a stage's. It falls off with distance as a real one does but for the last of it: by the whole square, what is held in front would burn white.
const LAMP := 4.6
const LAMP_BY_DAY := 1.4
## Out in the sun it is a candle at noon: how much of it is left to see, when the sun is on whoever carries it.
const LAMP_IN_SUN := 0.42
## And how much of that where the sun falls on the very thing it is pointed at, where all it does is give everything a second shadow; how far off it looks.
const LAMP_ON_SUN := 0.25
const LAMP_LOOKS := 24.0
var _on_sun := 0.0
var _falls_there := false
const LAMP_FALLS := 0.8
## Climbing, one's nose is on the wall.
const LAMP_CLIMBS := 0.32
## A thing this big, held out in front, fills the beam and throws it all back: the lamp is turned down for as long as it is carried.
const LAMP_CARRIES := 0.45
const LAMP_BIG := 0.45
## Nearer than this, in metres, what it falls on would burn white, and it turns itself down as a camera's lamp does: by all it sees, not by the
## nearest edge, and never to nothing. It looks straight ahead, four ways this far aside, and to both hands as far out as its beam goes.
const LAMP_NEAR := 3.6
const LAMP_LEAST := 0.06
## Faster than it falls off: what is held close is there to be read.
const LAMP_SHUTS := 1.2
const LAMP_ASIDE := 0.42
const LAMP_HANDS := 2.1
## What is beside one, however close, is not what one looks at: it counts as no nearer than this.
const LAMP_BESIDE := 0.9
## Between those looks a rail can lie and burn. So it feels ahead with something this wide as well, and minds what that meets by this much.
const LAMP_FEELS := 0.24
const LAMP_MINDS := 0.34
var _turned_down := 1.0
var _feeler: PhysicsShapeQueryParameters3D
## What it is turned down for besides what is close: the room is not to go dark because the droid has gone up to a wall.
var _held_down := 1.0
const LAMP_WIDE := 53.0
const LAMP_DIPS := -7.0  # a head lamp hangs its beam a little, so that there is a pool of it on the deck ahead
const LAMP_EDGE := 1.3
## How much of the ship's dust there is in the air behind the welded door.
const CLEAN := 0.15
## A thing that floats and is held is caught on something once it lags so far behind the hands, and is lifted so high to clear it.
const SNAGS := 0.7
const OVER_IT := 1.4
var lamp := SpotLight3D.new()
var world := WorldEnvironment.new()
var seen := MillSeen.new()
var sun: DirectionalLight3D
var things := {}
var ropes := {}
var yaw := 0.0
var pitch := 0.0
var playing := false
var ready_to_play := false
## What is in the hands: an item's id, or a cable's [id, end].
var carrying := -1
var holding: Array = []
var look := {}
var _started := false
var _latched := false
var _pressed := -1.0
var _far := 0.0
var _grip := Basis.IDENTITY
var _lift := 0.0
var _strain := 0.0
## Where on a heavy thing it is held, while it is being dragged. Not carried: one end only.
var _tow: Variant = null
## The cold line whose grip is in your hands, or -1, and how far it had come when it last clicked.
var grasp := -1
## What one has had in hand since waking: each says once what it is.
var _known := {}
## Since when, and whether it has gone anywhere: let go of at once it says that it wants holding.
var _gripped := 0.0
var _moved := false
var _notch := 0
## The wheel being wound, or -1.
var winding := -1
## How fast a grip slides, of the four it can come out.
const SLIDES := 1.5
var _slack := 0.0
## How long one has been pulling at a cable that gives no more.
var _pulls := 0.0
var _billets: Array[Dictionary] = []
var _clock := 0.0
var _saved := 0.0
var _stride := 0.0
var _stride_was := 0.0
## The height of the eye, eased over steps, and how far the head has come round to its nod.
var _eye := INF
var _nod := 0.0
var _pad := 0.0
## How far its knees still give from the last time it came down, of all they can.
var _jolt := 0.0
var _gives := 0.0
var _title_left := 0.0
var _jumps: Array[float] = []
var _hop := false
var _capsule := CollisionShape3D.new()
## Afloat there is no up, and a side may come at the eye from above as well: a head's room round it, that a body on its feet needs no more of than it has.
var _head := CollisionShape3D.new()
const HEAD := 0.26
## Which way up the player is, as drawn: nothing at all unless climbing.
var _stance := Basis.IDENTITY
## How far the head is still over to one side, once up and down have changed places.
var loll := 0.0
var _shaping := 0.0
var _drag_look := false
var _mouse := Vector2.ZERO
var _tune := AutoTune.new()
var _was_at := Vector3.ZERO
var _lit := 0.0
var _indoors := 0.0
var _crew := 0.0
var _cutting := false
var _refused := -1
var _tells := 0.0
## Where the feet were last on something solid.
var _firm := Vector3.ZERO
var _stiff := false
var _clean := 0.0
var _bare := 0.0
var _sunned := 0.0
var _glare := 1.0
var _in_sun := false
var _asks := 0.0
## How far the eye has given up on there being a floor, eased.
var _hung := 0.0
## Looking through the lance, and not out of your own eyes.
var sighting := false
## Whoever else is aboard, if the ship is open to another droid, or if it is somebody else's ship.
var net: MillNet
## What the torch is on just now: what, which, where and which piece of it. Nothing when it is out.
var cuts: Array = []
## Why the last ship was left, to be told once back on one's own.
static var _left := ""
## How far down is felt to have tipped, eased.
var _tip := Vector3.ZERO
var _assayed := 0.0


func _ready() -> void:
	get_tree().auto_accept_quit = false; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; get_tree().physics_interpolation = true
	if sandbox: settings.fullscreen = false; settings.quality = int(OS.get_environment("AAD_QUALITY")) if OS.has_environment("AAD_QUALITY") else 2
	Pages.small = settings.quality == 0
	add_child(hud); hud.title = "HARROW\nWaking"; hud.quiet = false; await get_tree().process_frame; await get_tree().process_frame
	sim.start(MillMap.GYRE_READY, int(OS.get_environment("AAD_DEALS")) if sandbox else randi()); var link := MillLink.now; var aboard := link != null and not link.host and not link.whole.is_empty()
	if aboard: sim.acting = 1; aboard = sim.restore(link.whole.get("save")); if not aboard: sim = MillSim.new(); sim.start(); _left = "What the ship says makes no sense."
	if aboard and link.whole.save.has("reel"): sim.reel.restore(link.whole.save.reel, true)
	if aboard and link.whole.save.has("sleep"): sim.sleep.restore(link.whole.save.sleep, true)
	if not aboard:
		MillLink.shut(); if not sandbox: _load()
		elif OS.has_environment("AAD_SAVE"): _load(OS.get_environment("AAD_SAVE"))
	add_child(view); view.build(); world.environment = Hall.environment(true); add_child(world); eye.setup(world); add_child(eye); sun = Hall.starlight(); add_child(sun); _sky(); view.light_up()
	add_child(air); add_child(shards); air.setup(); body.collision_layer = 4; body.collision_mask = 1 | 2 | MillReclaim.KEEP_OUT | MillSolid.LEGS; body.floor_max_angle = deg_to_rad(50); body.floor_snap_length = 0.3; body.floor_constant_speed = true; var s := CapsuleShape3D.new(); s.radius = 0.27; s.height = 1.3; _capsule.shape = s; _capsule.position.y = 0.67; body.add_child(_capsule); var round_ := SphereShape3D.new(); round_.radius = HEAD; _head.shape = round_; _head.position.y = EYE; _head.disabled = true; body.add_child(_head); add_child(body); climb.strides = true; climb.setup(body); add_child(climb); floats = MillFloat.new(self)
	camera.fov = 72; camera.near = 0.03; camera.far = 4000; add_child(camera); camera.make_current(); lamp.spot_angle = LAMP_WIDE; lamp.spot_angle_attenuation = LAMP_EDGE; lamp.spot_range = 24; lamp.spot_attenuation = LAMP_FALLS; lamp.light_color = Color(0.92, 0.96, 1.0); lamp.light_energy = LAMP; lamp.shadow_enabled = true; lamp.position = Vector3(0.12, 0.10, 0.0); lamp.rotation_degrees.x = LAMP_DIPS; lamp.light_volumetric_fog_energy = 0.6; lamp.light_specular = 0.25; lamp.light_cull_mask = ~MillArms.OWN; camera.add_child(lamp); _spill(); camera.add_child(arms); arms.skip = [body.get_rid()]; arms.setup()
	view.windows.held.connect(func() -> void: hud.tell("Both frosts hold. The magnets under the drum are cold.", "good"); air.at("breaker", MillMap.MACHINES.coolant.at + Vector3(0, 1.4, 0), 0.7, 0.7); air.at("good", camera.position, 0.5))
	add_child(seen); seen.setup(self); add_child(lamps); lamps.setup(self); add_child(cabin); cabin.setup(self); add_child(first_sight); first_sight.setup(self); hauler.setup(sim.hauler.at, sim.hauler.yaw); add_child(hauler); hauler.barred.connect(func() -> void: hud.tell("H-4 cannot get by. " + yard.across(), "warn")); hauler.awake = sim.flags.has("hauler"); add_child(yard); yard.setup(self); add_child(dread); dread.setup(self); add_child(plot); plot.setup(self); add_child(rock); rock.setup(self); add_child(boats); boats.setup(self); add_child(porch); porch.setup(self); add_child(dray); dray.setup(self); add_child(deep); deep.setup(self); add_child(gallery); gallery.setup(self); add_child(ahead); ahead.setup(self); footing.setup(self); add_child(footing); trail.setup(self); add_child(trail); add_child(yards); yards.setup(self); add_child(kettle); kettle.setup(self); add_child(parasol); parasol.setup(self); add_child(sleeves); sleeves.setup(self); add_child(gate); gate.setup(self); add_child(forty); forty.setup(self); add_child(lead); lead.setup(self); add_child(caster); caster.setup(self); view.heart_says = caster.says; add_child(tom); tom.setup(self); add_child(hull); hull.setup(self); add_child(lee); lee.setup(self); add_child(arch); arch.setup(self); add_child(nurse); nurse.setup(self); add_child(line); line.setup(self); add_child(gas); gas.setup(self); add_child(feed); feed.setup(self); add_child(run); run.setup(self); add_child(vigil); vigil.setup(self); add_child(dream); dream.setup(self); add_child(panes); panes.setup(self); _people(); _firm = body.position; body.position = sim.me.at; _was_at = body.position; yaw = sim.me.yaw; pitch = sim.me.pitch; _be(sim.shape); arms.lose(not sim.armed); _dress()
	menu.settings = settings; menu.controls = ""; menu.subtitle = "The mill hall"; menu.clear_sight = true; add_child(menu); menu.resumed.connect(_resume); menu.changed.connect(_apply); menu.restarted.connect(_restart); menu.opened.connect(func() -> void: menu.say(open_ship())); menu.shut.connect(close_ship); menu.widened.connect(open_widely); menu.boarded.connect(func(address: String, word: String) -> void: var no := board(address, word); if no != "": menu.say(no)); menu.left.connect(func() -> void: go_home("")); menu.together = _together; _apply(); hud.title = ""; floats.woke(); ready_to_play = true; _started = sim.time > 1.0
	if aboard: net = MillNet.new(); add_child(net); net.setup(self, link); hud.tell("You are awake on somebody else's ship.", "good")
	if sandbox or aboard: menu.close(); _resume()
	else: open_menu()
	if _left != "": hud.tell(_left, "warn"); _left = ""


func _exit_tree() -> void: Air.forget(); get_tree().physics_interpolation = false; get_tree().auto_accept_quit = true


func _sky() -> void:
	var sky := Sky.new(); var m := ShaderMaterial.new(); m.shader = load("res://space/sky.gdshader"); m.set_shader_parameter("sun_dir", sun.basis.z); sky.sky_material = m; world.environment.background_mode = Environment.BG_SKY; world.environment.sky = sky; world.environment.volumetric_fog_sky_affect = 0.0


## Give everything in the rules a body.
## The bays tell of what goes in.
func _bay(b: MillReclaim) -> void:
	b.bitten.connect(func(t: MillItem) -> void: air.at("clank%d" % randi_range(1, 3), t.position, 0.7, 0.6, 18.0); air.tremor = maxf(air.tremor, 0.10); if t.id == carrying: let_go())
	b.eaten.connect(func(id: int) -> void: sim.grind(id, b.id); _forget(id); for k in 3: get_tree().create_timer(0.3 + k * 0.35).timeout.connect(air.at.bind("clank%d" % (k + 1), MillMap.place("printer", Vector3(0, 4.6, 1.0 + k * 0.2)), 0.25, 1.8, 9.0)))


func _people() -> void:
	for b in view.bays: _bay(b)
	for id: int in sim.items: _embody(id)
	for c: int in sim.cables: _string(c)


func _embody(id: int) -> void:
	var i: Dictionary = sim.items[id]
	if i.where == "gone" or MillPick.rock_of(i.where) >= 0 or things.has(id): return
	var t: MillItem = MillLength.new() if i.has("steel") else MillItem.new(); t.setup(view.hall, id, i); t.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON; add_child(t); things[id] = t; t.knocked.connect(_knocked); _stand(id)
	if follows():
		t.freeze = true; if t is MillLength: t.held = t.is_held()
	elif t is MillLength: t.hang(sim.raised)


func _knocked(what: MillItem, speed: float) -> void: air.passing = _passes(); air.at("bump%d" % randi_range(1, 3), what.global_position, clampf(speed * 0.13, 0.05, 0.7), clampf(1.5 - what.mass * 0.014, 0.6, 1.5), 9.0); air.passing = false


## The ship goes: what lies on the rock it leaves is only to be looked at from now on.
func leave_behind() -> void:
	for id: int in things.keys(): if MillPick.rock_of(sim.items[id].where) >= 0: lost(id); _forget(id)
	boats.look()


## The ship has come: what lies on this rock is there to be got at.
func come_upon() -> void:
	for id: int in sim.items: _embody(id)
	boats.look()


## Put a thing where the rules keep it, if that is not simply lying about.
func _may_sow() -> bool: return carrying >= 0 and sim.items[carrying].kind == MillGarden.SEED and not sim.garden.sown and MillGarden.by_it(things[carrying].position, MillGarden.SOWS)
func _stand(id: int) -> void:
	var where: String = sim.items[id].where; var t: MillItem = things[id]
	if where.begins_with("pilot"): var k := int(where.right(1)); t.stand(MillPilot.seat(k))
	elif where == "rack": t.stand(Transform3D(MillMap.basis_of("coolant"), MillMap.place("coolant", MillMap.FLASK_AT + Vector3(0, 0.365, 0))))
	elif where == "tray_out": var box := t.model.mesh.get_aabb(); t.stand(Transform3D(Basis.IDENTITY, MillMap.place("printer", MillMap.DISH - Vector3(0, box.position.y, 0))))
	elif where.begins_with("dock:"): var p := MillMap.port(where.get_slice(":", 1), int(where.get_slice(":", 2))); t.stand(Transform3D(p.basis, p.origin + p.basis.z * 0.195))
	elif where == MillHeart.ID: t.stand(t.transform)
	elif where in [MillHome.HUNG, MillGarden.KEPT]: t.stand(Transform3D(Basis(sim.items[id].turn as Quaternion), sim.items[id].at))
	elif where.begins_with("grate:"): t.stand(Transform3D(Basis(sim.items[id].turn as Quaternion), MillIntake.slot(int(where.get_slice(":", 1)))))
	elif where.begins_with("seat:"): var id_ := where.get_slice(":", 1); t.stand(Transform3D(MillMap.basis_of(id_), MillMap.place(id_, MillTender.STANDS)))
	elif where.begins_with("tray") or where == MillSleeve.IN: t.stand(Transform3D(Basis.IDENTITY, Vector3(0, -20, 0)), false)


func _faces(end: Dictionary) -> Vector3: return MillMap.port(end.machine, end.port).basis.z if end.machine != "" else Vector3.ZERO
func _string(c: int) -> void:
	var k: Dictionary = sim.cables[c]; var r := MillRope.new(); add_child(r); r.setup(k.length, k.ends[0].at, k.ends[1].at, MillMap.PHASE_COLOURS[k.phase] if k.phase >= 0 else Color(0, 0, 0), _faces(k.ends[0]), _faces(k.ends[1])); ropes[c] = r
	for p in r.plugs:
		var m := view.hall.put("Plug", Vector3.ZERO, 0, true); m.reparent(p, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if k.phase >= 0:
			for s in m.mesh.get_surface_count():
				if m.mesh.surface_get_material(s).resource_name == "seam": m.set_surface_override_material(s, MillView._ring(MillMap.PHASE_COLOURS[k.phase], 3.0))
	_seat(c)


## Hold each plugged end in its socket.
func _seat(c: int) -> void:
	if not ropes.has(c): return
	for e in 2:
		var end: Dictionary = sim.cables[c].ends[e]
		if holding == [c, e] or (net != null and net.taken_end(c, e)) or sim.home.has_end(c, e): continue
		if end.machine == "":
			if not follows(): (ropes[c] as MillRope).hold(e, null)
		else: var t := MillMap.port(end.machine, end.port); (ropes[c] as MillRope).hold(e, Transform3D(t.basis, t.origin + t.basis.z * 0.085))
	(ropes[c] as MillRope).eases = sim.cables[c].ends.all(func(end: Dictionary) -> bool: return end.machine != "")


# --- starting, saving --------------------------------------------------------------------------

## No game is as long as this, in bytes, by a long way.
const LONGEST := 32000000
func _load(from := SAVE) -> void:
	if not FileAccess.file_exists(from): return
	var f := FileAccess.open(from, FileAccess.READ); var d: Variant = null
	if f != null: d = JSON.parse_string(f.get_as_text()) if f.get_length() <= LONGEST else null; f.close()
	# What cannot be read is kept: the next save would be written over it.
	if not sim.restore(d): DirAccess.copy_absolute(from, from + ".bad"); hud.tell("The saved game could not be read. A copy is kept beside it.", "warn")
	# Whoever comes back is told again the last thing the ship said to them.
	var last := sim.story.last(sim); if last != "": hud.remember(last)
	# What a mate had on its back when it was last heard of lies where it stood.
	sim.acting = 1; for n in sim.tray(): sim.items[n].where = "world"; sim.items[n].at = (sim.me.at as Vector3) + Vector3(0, 0.6, 0)
	sim.acting = 0


func save() -> void:
	if not ready_to_play or follows(): return
	keep(); if sandbox: return
	var f := FileAccess.open(SAVE + ".new", FileAccess.WRITE); if f == null: return
	f.store_string(JSON.stringify(sim.save())); f.close(); DirAccess.rename_absolute(SAVE + ".new", SAVE)


## Tell the rules where everything has got to. But while a night is being worked through it is they who know, and the bodies follow when it is done.
func keep() -> void:
	if not dream.passing(): for id: int in things: var t: MillItem = things[id]; if sim.items[id].where == "world": sim.items[id].at = _place(t.position, sim.items[id].at); sim.items[id].turn = t.quaternion.normalized()
	for c: int in ropes:
		for e in 2:
			if sim.cables[c].ends[e].machine != "": continue
			# An end that is nowhere at all would spoil the whole of what is kept: it lies by the other, or by whoever has it.
			var line: PackedVector3Array = (ropes[c] as MillRope).at; var ends: Array[Vector3] = [line[0 if e == 0 else -1], line[-1 if e == 0 else 0], floats.stood]
			for p in ends: if MillTurn.somewhere(p, MillWire.FAR): sim.cables[c].ends[e].at = p; break
	rock.keep(); sim.me = {"at": floats.stood if floats.over.on != MillOver.NOT else _place(body.position, sim.me.at), "yaw": yaw, "pitch": pitch}; sim.hauler = {"at": _place(hauler.position, sim.hauler.at), "yaw": hauler.rotation.y}


## Where something is, or where it last was if that is no place at all: what is flung may be anywhere before it is fetched back, and neither a saved
## game nor the other droid would take the ship's word for it.
static func _place(p: Vector3, was: Vector3) -> Vector3: return p if MillTurn.somewhere(p, MillWire.FAR) else was


# --- company -----------------------------------------------------------------------------------

## Is this somebody else's ship?
func follows() -> bool: return net != null and not net.host
## Does anything go on? With another droid aboard the ship does not wait for whoever has the menu open.
func runs() -> bool: return playing or (net != null and not net.alone())
func _passes() -> bool: return net != null and net.host and not net.alone()


## Everybody aboard who has eyes: where, what they see by, whether their lamp is lit, how fast they go, and which body is theirs.
func folk() -> Array[Dictionary]:
	var out: Array[Dictionary] = [{"at": body.position, "eye": camera.global_transform, "lamp": lamp.visible, "pace": body.velocity.length(), "k": sim.acting}]
	if net != null and not net.alone(): out.append({"at": net.mate.at, "eye": net.mate.eye(), "lamp": net.mate.lit, "pace": net.mate.pace.length(), "k": net.mate.who})
	return out


## Whoever is nearest to a place: where they stand.
func nearest(p: Vector3) -> Vector3:
	var best := body.position; for f in folk(): if p.distance_squared_to(f.at) < p.distance_squared_to(best): best = f.at
	return best


## Have the rules do a thing. On somebody else's ship it is done here at once, and asked for there. Why not, or nothing.
func ask(verb: String, args: Array) -> String:
	var no: Variant = sim.callv(verb, args); var why: String = no if no is String else ("No." if no is bool and not no else ""); if why == "" and follows(): net.ask(verb, args)
	return why


## With a hand on whatever is before one, or a foot on what one stands on. Where there is nothing to strike there is nothing to hear.
const KNOCKS := 1.9
func _knock() -> void:
	var p := camera.position; var space := get_world_3d().direct_space_state; var hit := {}
	for way: Vector3 in [-camera.basis.z * KNOCKS, -body.up_direction * 2.1]:
		var ask_ := PhysicsRayQueryParameters3D.create(p, p + way, 1); ask_.exclude = [body.get_rid()]; hit = space.intersect_ray(ask_); if not hit.is_empty(): break
	if hit.is_empty(): return
	if not settings.knocked and net != null: settings.knocked = true; if not sandbox: settings.store()
	if carrying < 0: arms.gesture("use", hit.position)
	ask("knock", [hit.position])


func _pick() -> void:
	if follows(): arms.gesture("use", look.where); net.ask("pick", []); return
	sim.about[sim.acting] = body.position; arms.gesture("use", look.where); var no := ask("pick", []); if no != "": hud.tell(no, "warn")


## Let another droid aboard. Why not, or nothing.
func open_ship() -> String:
	if net != null: return ""
	var l := MillLink.open_to(get_tree()); var no := l.serve(); if no != "": MillLink.shut(); return no
	net = MillNet.new(); add_child(net); net.setup(self, l); return ""


## Whoever is in another house is to be let in as well.
func open_widely() -> void:
	if net == null or not net.host: return
	var w := net.link.widely(); if not w.turned.is_connected(menu.refresh): w.turned.connect(menu.refresh)
	w.ask(MillLink.answers_at)


func close_ship() -> void:
	if net == null or not net.host: return
	net._lost(""); net.mate.queue_free(); net.queue_free(); net = null; MillLink.shut()


## Leave this ship as it is and go aboard another.
func board(address: String, word: String) -> String:
	close_ship(); save(); var l := MillLink.open_to(get_tree()); var no := l.call_up(address, word); if no != "": MillLink.shut(); return no
	l.lost.connect(func(why: String) -> void: MillLink.shut(); menu.say(why)); l.said.connect(func(m: Dictionary) -> void: if m.k == "whole" and l.whole.is_empty(): save(); l.whole = m; ready_to_play = false; get_tree().reload_current_scene.call_deferred()); return ""


## Back to one's own ship.
func go_home(why: String) -> void:
	if not ready_to_play: return
	_left = why; ready_to_play = false; MillLink.shut(); get_tree().reload_current_scene.call_deferred()


func _together() -> Dictionary: return {"open": net != null and net.host, "aboard": follows(), "mate": net != null and not net.alone(), "word": net.link.word if net != null else "", "at": MillLink.addresses(), "way": net.link.way.state if net != null and net.link.way != null else MillWay.NOT, "says": net.link.way.says if net != null and net.link.way != null else ""}


## Somewhere to stand beside this droid, or a place on the line near it when it stands on nothing.
func beside() -> Vector3:
	if floats.loose(): return floats.berth()
	var from := _firm if climbing() else body.position; var space := get_world_3d().direct_space_state
	for k in 12:
		var way := Basis(Vector3.UP, yaw + PI * 0.75 + k * TAU / 12.0) * Vector3(0, 0, -1.2); var chest := from + Vector3(0, 0.7, 0); if not space.intersect_ray(PhysicsRayQueryParameters3D.create(chest, chest + way * 1.35, 3)).is_empty(): continue
		var floor_ := space.intersect_ray(PhysicsRayQueryParameters3D.create(chest + way, chest + way - Vector3(0, 1.1, 0), 1)); if not floor_.is_empty(): return (floor_.position as Vector3) + Vector3(0, 0.02, 0)
	return from


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST: save(); MillLink.shut(); get_tree().quit()


func _restart() -> void:
	ready_to_play = false; MillLink.shut()
	if not sandbox: DirAccess.remove_absolute(SAVE)
	get_tree().reload_current_scene()
## The mirrors in the hall are taken one after another as it is first drawn, and till the last is there all bare metal is black. So the eye opens when they are.
const MIRRORS_TAKE := 92
const OPENS := 24.0
var _awake := 0
func _unwoken() -> float: return 0.0 if sandbox else clampf((MIRRORS_TAKE + OPENS - _awake) / OPENS, 0.0, 1.0)
func _resume() -> void: menu.close(); playing = true; _started = true; hud.quiet = false; _capture()
func open_menu() -> void: playing = false; hud.quiet = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; save(); menu.open(_started)
func _capture() -> void: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if _drag_look else Input.MOUSE_MODE_CAPTURED


func _apply() -> void:
	settings.apply(get_viewport(), world.environment, sun); eye.tune(settings.eye, settings.quality); world.environment.ssr_enabled = false; sun.shadow_enabled = true; rock.shade_finely(settings.quality > 0); Litter.scree(view.hall, [0.4, 0.75, 1.0][settings.quality]); get_viewport().positional_shadow_atlas_size = [2048, 4096, 8192][settings.quality]; RenderingServer.directional_shadow_atlas_set_size([2048, 4096, 8192][settings.quality], settings.quality < 2)
	RenderingServer.environment_set_volumetric_fog_volume_size([48, 96, 160][settings.quality], [48, 64, 128][settings.quality]); RenderingServer.voxel_gi_set_quality(RenderingServer.VOXEL_GI_QUALITY_HIGH if settings.quality == 2 else RenderingServer.VOXEL_GI_QUALITY_LOW); RenderingServer.gi_set_use_half_resolution(settings.quality < 2)


# --- input --------------------------------------------------------------------------------------

func _input(event: InputEvent) -> void:
	if event is InputEventMouse and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED: _mouse = event.position


func _unhandled_input(event: InputEvent) -> void:
	if not ready_to_play: return
	if not playing:
		if event.is_action_pressed("ui_cancel") and _started: _resume()
		return
	if first_sight.on() and event.is_pressed() and not event.is_echo(): first_sight.end()
	if event is InputEventMouseMotion:
		if not hud.list.is_empty(): var n := hud.row_at(event.position); hud.picked = n if n >= 0 else hud.picked
		elif not _drag_look or (event.button_mask & MOUSE_BUTTON_MASK_RIGHT) != 0:
			if _drag_look or not _is_jump(event.relative): _turn(-event.relative * 0.0022 * settings.sensitivity * (1.8 if _drag_look else 1.0))
	elif event is InputEventMouseButton:
		if settings.controls.is_for(event, "hands"): (_press() if event.pressed else _release())
		elif event.pressed and Controls.code_of(event) != 0: _act(event)
		elif event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: _far = clampf(_far + (0.12 if event.button_index == MOUSE_BUTTON_WHEEL_UP else -0.12), -0.4, 0.8)
	elif event is InputEventKey and not event.echo:
		if hud.list.is_empty() and settings.controls.is_for(event, "hands"): (_press() if event.pressed else _release())
		elif event.pressed: _key(event)


func _is_jump(moved: Vector2) -> bool:
	var s := get_viewport().get_visible_rect().size
	if absf(moved.x) < maxf(150.0, s.x * 0.25) and absf(moved.y) < maxf(150.0, s.y * 0.25): return false
	_jumps.append(_clock); _jumps = _jumps.filter(func(t: float) -> bool: return _clock - t < 0.5)
	if _jumps.size() >= 3: _drag_look = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; hud.tell("Mouse capture is not working here. Hold the right button and drag to look.", "warn")
	return true


func _turn(by: Vector2) -> void:
	if sighting: sim.intake.turn(Vector2(-by.x, by.y) * 0.3); return
	yaw = wrapf(yaw + by.x, -PI, PI); pitch = clampf(pitch + by.y, -1.45, 1.45)
	if dream.lying(): yaw = dream.faces() + clampf(wrapf(yaw - dream.faces(), -PI, PI), -MillDream.TURNS.x, MillDream.TURNS.x); pitch = clampf(pitch, -MillDream.TURNS.y, MillDream.TURNS.y)


func _key(event: InputEventKey) -> void:
	var code := event.physical_keycode
	if not hud.list.is_empty():
		if code in [KEY_ESCAPE, KEY_TAB]: _close_list()
		elif code == KEY_UP or settings.controls.is_for(event, "forward"): hud.picked = posmod(hud.picked - 1, hud.list.size())
		elif code == KEY_DOWN or settings.controls.is_for(event, "back"): hud.picked = posmod(hud.picked + 1, hud.list.size())
		elif code == KEY_ENTER or settings.controls.is_for(event, "use"): _make(hud.picked)
		elif code >= KEY_1 and code <= KEY_9: _make(code - KEY_1)
	elif code == KEY_ESCAPE and sighting: _sight(false)
	elif code == KEY_ESCAPE: open_menu()
	elif code >= KEY_1 and code <= KEY_4: _take(code - KEY_1)
	else: _act(event)


func _act(event: InputEvent) -> void:
	var c := settings.controls
	if not hud.list.is_empty(): return
	if dream.lying(): dream.key(event); return
	if c.is_for(event, "listen") and not sim.wears("PartSounder"): hud.tell("Nothing in this body to listen with."); return
	if c.is_for(event, "listen") and sim.wears("PartSounder") and rock.ready_to_listen(): rock.listen(rock.assay(sim.intake.way()).get("at", camera.position) if sighting else camera.position); return
	if sighting:
		if c.is_for(event, "use"): _sight(false)
		elif c.is_for(event, "hop") and hud.sight.has("rock"): _go(hud.sight.rock)
	elif c.is_for(event, "use"): use()
	elif c.is_for(event, "stow"): _stow()
	elif c.is_for(event, "lamp"): lamp.visible = not lamp.visible; air.at("click", camera.position, 0.4)
	elif c.is_for(event, "knock"): _knock()
	elif c.is_for(event, "hop"): _throw_or_hop()


func _press() -> void:
	if not hud.list.is_empty():
		var n := hud.row_at(_mouse)
		if n >= 0: _make(n)
		return
	if dream.lying(): return
	if sighting: var no := ask("lever", ["lance"]); if no != "": hud.tell(no, "warn"); return
	_pressed = _clock
	if carrying >= 0 or not holding.is_empty(): _latched = false; return
	match look.get("what", ""):
		"port":
			if not look.plug.is_empty(): _hold_cable(look.plug[0], look.plug[1])
			elif _has_cable(): use()
		"plug": _hold_cable(look.cable, look.end)
		"item": grab(look.item)
		"valve": _take_grip(look.valve)
		"wheel": _take_wheel(look.wheel)
		"line": floats.take(look.t, look.rope)
		"hook": _tom_does("hook", 0)
		"winding": _tom_does("winding", -1)
		"machine": if look.machine == "winch": _tom_does("winding", -1)
		"reel": _press_reel()
		"foot": _take_line()
		"piece": if look.wreck == MillSleds.RUNS: run.take(true)
		"": if look.is_empty(): _try_it()


## What goes into a socket.
const PLUGS: Array[String] = ["CableCoil", "Gyre"]
## Is what is in hand what is missing where one looks? Then letting go of it there puts it in.
func _fits() -> bool: var id: String = look.get("machine", ""); return carrying >= 0 and id not in ["", "ring", "phases"] and _spare(id) == carrying
## A quick click takes hold and keeps hold; click again to let go. Or hold the button and drag.
func _release() -> void:
	run.take(false)
	if _pressed < 0.0: return
	var quick := _clock - _pressed < 0.25; var took := _latched == false and (carrying >= 0 or not holding.is_empty()); _pressed = -1.0
	if not took: return
	if quick and not has_meta("had"): _latched = true; set_meta("had", true); return
	if look.get("what", "") == "port" and look.plug.is_empty() and (not holding.is_empty() or carrying >= 0 and sim.items[carrying].kind in PLUGS): use(); return
	if _fits(): use(); return
	let_go()


func grab(id: int) -> void:
	var t: MillItem = things[id]; if net != null and net.taken(id) and not sim.heavy(id): hud.tell("It is in somebody's hands.", "warn"); return
	if sim.items[id].where == "world": sim.items[id].at = t.position
	if sim.heavy(id): _haul(id); return
	var was: String = sim.items[id].where; var why := ask("take", [id])
	if why != "": hud.tell(why, "warn"); return
	# The pilot turns a canister loose and hands it out.
	if was.begins_with("pilot"): t.stand(Transform3D(MillMap.basis_of("pilot"), MillMap.place("pilot", MillMap.MOUTHS[int(was.right(1))] + Vector3(0, 0, 0.50)))); air.at("clank2", t.position, 0.5, 0.8)
	in_hand(id)


## A thing is in these hands now.
func in_hand(id: int) -> void:
	var t: MillItem = things[id]; if follows(): net.took(id)
	if sim.heavy(id) and not _unweighed(t): _tow = t.center_of_mass
	if t.kind == "Cores": hud.tell(MillPick.reads(sim.items[id].of))
	elif not _known.has(t.kind) and MillMap.tells(t.kind): _known[t.kind] = true; hud.tell("%s. %s." % [MillMap.ITEMS[t.kind][0], MillMap.ITEMS[t.kind][4]])
	remove_meta("had"); carrying = id; _latched = false; _far = 0.0; _strain = 0.0; t.loose(); t.carried = true; t.gravity_scale = 0.0; t.add_collision_exception_with(body); t.prise(self); _grip = stance().inverse() * t.basis; air.at("grab", t.global_position, 0.5, 1.1)


func climbing() -> bool: return climb.visible
func stance() -> Basis: return climb.frame * Basis(Vector3.UP, yaw)
## Where the eye is just now, whichever way up that is.
func eye_at() -> Vector3: return body.position + (stance() * MillClimb.EYE if climbing() else Vector3(0, EYE, 0))


## Put on a body.
func _be(what: String) -> void:
	var small := what == "climber"; if small: footing.now()
	climb.be(small); _capsule.set_deferred("disabled", small); body.collision_mask = 1 | 2 | MillReclaim.KEEP_OUT | (MillClimb.CLING if small else MillSolid.LEGS); arms.bare(small, climb.model.torch if small else null); body.velocity = Vector3.ZERO; lamp.light_energy = LAMP


## Take hold of one end of something too heavy to lift.
func _haul(id: int) -> void:
	var why := ask("haul", [id]); if why != "": hud.tell(why, "warn"); return
	if follows(): net.took(id)
	if _unweighed(things[id]): in_hand(id); return
	var t: MillItem = things[id]; var p := camera.position; var ask := PhysicsRayQueryParameters3D.create(p, p - camera.basis.z * (REACH + 0.6), 2); var hit := get_world_3d().direct_space_state.intersect_ray(ask); var where: Vector3 = hit.position if hit.get("collider") == t else t.to_global(t.center_of_mass)
	remove_meta("had"); carrying = id; _latched = false; _strain = 0.0; t.loose(); t.carried = true; t.add_collision_exception_with(body); t.prise(self); t.physics_material_override.friction = 0.45; _tow = t.to_local(where) if t is MillLength else _near_side(t, where); air.at("grab", where, 0.7, 0.7)


## Where hands at their own height meet a thing on the way to the place looked at: its near side. Drawn by its far one it would come over on top of whoever draws it.
func _near_side(t: MillItem, where: Vector3) -> Vector3:
	var to := t.to_local(where); var from := t.to_local(Vector3(body.position.x, tows_to().y, body.position.z)); var box := t.model.mesh.get_aabb() if t.model != null and t.model.mesh != null else AABB(); var into := t.model.transform if t.model != null else Transform3D()
	var at: Variant = box.intersects_segment(into.affine_inverse() * from, into.affine_inverse() * Vector3(to.x, lerpf(from.y, to.y, 0.5), to.z)) if box.has_volume() else null
	return into * (at as Vector3) if at != null else to


## What was just let go of may be touched again once it is clear of the droid. It may also have
## gone into the grinder by then.
func _part_from(id: int) -> void:
	var t: MillItem = things.get(id); if t == null or carrying == id: return
	t.remove_collision_exception_with(body); if not t.carried: t.settle()


## Let go, with so much of a throw, if any.
func let_go(going: Variant = null) -> void:
	var id := carrying; var end := holding; open_hand(); if id >= 0 and going != null: (things[id] as MillItem).linear_velocity = going
	if not follows(): return
	# What was cut through in these hands is gone from the ship already, and there is nothing to put down.
	if id >= 0 and sim.items.has(id) and things.has(id): var t: MillItem = things[id]; if sim.items[id].where == "world": net.ask("drop", [id, t.transform.orthonormalized(), t.linear_velocity])
	if id >= 0: net.let(id)
	if not end.is_empty(): net.ask("free", []); net.let(MillWire.end_code(end[0], end[1]))


func open_hand() -> void:
	remove_meta("had"); _latched = false
	if carrying >= 0:
		_tow = null; var t: MillItem = things[carrying]; t.carried = false; t.gravity_scale = 1.0; t.physics_material_override.friction = 0.75; t.linear_velocity = t.linear_velocity.limit_length(6.0); parasol.parted(t); carrying = -1; sleeves.set_down(t)
		get_tree().create_timer(0.6).timeout.connect(_part_from.bind(t.id))
	if not holding.is_empty(): var c: int = holding[0]; var e: int = holding[1]; holding = []; if ropes.has(c) and sim.cables.has(c): (ropes[c] as MillRope).hold(e, null); _seat(c)


## What was in these hands is no more.
func lost(id: int) -> void: if carrying == id: open_hand()


func _hold_cable(c: int, e: int) -> void: ask("unplug", [c, e]); end_in_hand(c, e)
## It is held without a button being held down.
func latch() -> void: _latched = true; set_meta("had", true)
func end_in_hand(c: int, e: int) -> void: remove_meta("had"); holding = [c, e]; _latched = false; (ropes[c] as MillRope).wake(); if follows(): net.took(MillWire.end_code(c, e))
func hand() -> Transform3D: return camera.global_transform * Transform3D(Basis.IDENTITY, Vector3(0.20, -0.17, -0.52))
func shaping() -> float: return _shaping


func _plug_in() -> void:
	var c: int = holding[0]; var e: int = holding[1]; var why := ask("plug", [c, e, look.machine, look.port])
	if why != "": hud.tell(why, "warn"); air.at("click", camera.position, 0.5, 0.6); return
	if follows(): net.let(MillWire.end_code(c, e))
	arms.gesture("plug", look.where); holding = []; remove_meta("had"); _latched = false; _seat(c)


const HOPS := 3.6
const CHEST := 1.4
## Among the rings in the ship's mouth there are holds all the way up: arms pull one over more than legs push one on to.
const HOLDS := AABB(Vector3(9.0, -0.5, 40.0), Vector3(8.6, 3.0, 8.2))
const HAULED := 2.1
var _clears := -INF  # what stands over one's head is gone up past, before going on
## The lowest way over from here, a little back from the rim if that is what it takes: how far back, and how high. Nothing is (0, 0).
func _hauls(way: Vector3) -> Vector2:
	var here := body.global_transform
	for high: float in [0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, HAULED]:
		for back: float in [0.0, 0.2, 0.4]:
			var off := here.translated(-way * back); var up := Vector3(0, high, 0)
			if (back > 0.0 and body.test_move(here, -way * back)) or body.test_move(off, up) or body.test_move(off.translated(up), way * (back + 0.5)): continue
			if body.test_move(off.translated(up + way * (back + 0.5)), Vector3(0, -0.5, 0)): return Vector2(back, high)
	return Vector2.ZERO
const AHEAD := Vector2(0.62, 0.95)  # a ledge is one that goes on: a rail is there to stop whoever comes to it
## Over a rail, for whoever means it: no higher than this, in the hall, and with a floor this far down at the most on the other side.
const RAIL := 1.26
const DROP := 9.5
func _over_rail(way: Vector3) -> bool:
	var foot := body.position; if not MillHall.INSIDE.has_point(foot) or foot.z > 94.0: return false
	var space := get_world_3d().direct_space_state; var seen := func(a: Vector3, b: Vector3, mask: int) -> Dictionary: var q := PhysicsRayQueryParameters3D.create(a, b, mask); q.exclude = [body.get_rid()]; return space.intersect_ray(q)
	if [0.5, 0.95].all(func(y: float) -> bool: return (seen.call(foot + Vector3(0, y, 0), foot + Vector3(0, y, 0) + way * 0.95, 1) as Dictionary).is_empty()): return false
	var past := foot + Vector3(0, RAIL + 0.1, 0) + way * 1.7; if not (seen.call(foot + Vector3(0, RAIL + 0.1, 0), past, 1 | 2 | MillReclaim.KEEP_OUT) as Dictionary).is_empty(): return false
	var down: Dictionary = seen.call(past, past - Vector3(0, RAIL + DROP, 0), 1 | MillReclaim.KEEP_OUT); var lift := Vector3(0, RAIL + 0.06, 0)
	return not down.is_empty() and (down.normal as Vector3).y > 0.7 and not body.test_move(body.global_transform, lift) and not body.test_move(body.global_transform.translated(lift), way * 1.5)


var _clambers := 0.0
## How hard the feet push: a hop, or as much as it takes to get up on what stands right ahead, if it is no higher than the chest and there is room on it.
func _push_off() -> float:
	var g9 := 9.8 * rock.pull(body.position); if carrying >= 0 or g9 < 4.0 or floats.footed: return HOPS
	var way := Basis(Vector3.UP, yaw) * Vector3.FORWARD
	if _over_rail(way): _clears = -INF; _clambers = 0.9; arms.gesture("fit", body.position + way * 0.6 + Vector3(0, 1.1, 0)); air.at("motion", camera.position, 0.35, 0.8); return sqrt(2.0 * g9 * (RAIL + 0.16))
	var space := get_world_3d().direct_space_state; var rise := INF; var foot := body.position; _clears = -INF
	if HOLDS.has_point(foot):
		var over := _hauls(way); if over == Vector2.ZERO: return HOPS
		body.position -= way * over.x; _clears = foot.y + over.y - 0.1; _clambers = 1.2; arms.gesture("fit", foot + way * 0.5 + Vector3(0, over.y, 0)); air.at("motion", camera.position, 0.35, 0.8); return maxf(HOPS, sqrt(2.0 * g9 * (over.y + 0.14)))
	for far: float in [AHEAD.x, AHEAD.y]:
		var at := foot + way * far; var ask := PhysicsRayQueryParameters3D.create(at + Vector3(0, CHEST + 0.3, 0), at + Vector3(0, 0.45, 0), 1); var hit := space.intersect_ray(ask)
		if hit.is_empty() or (hit.normal as Vector3).y < 0.7: return HOPS
		var up: float = (hit.position as Vector3).y - foot.y; if rise < INF and absf(up - rise) > 0.3: return HOPS
		rise = up if rise == INF else maxf(rise, up)
	var lift := Vector3(0, rise + 0.12, 0); var there := body.global_transform.translated(lift)
	if rise > CHEST or body.test_move(body.global_transform, lift) or body.test_move(there, way * 0.5): return HOPS
	_clambers = 0.9; arms.gesture("fit", foot + way * 0.5 + Vector3(0, rise, 0)); air.at("motion", camera.position, 0.35, 0.8); return maxf(HOPS, sqrt(2.0 * g9 * (rise + 0.14)))


func _throw_or_hop() -> void:
	if _tow != null: let_go()
	elif floats.jets.brought != MillJets.NOT: _hop = true
	elif floats.on >= 0.0 or (floats.loose() and (climbing() or floats.pushes())): _hop = true
	elif carrying >= 0: var t: MillItem = things[carrying]; var going := -camera.basis.z * clampf(110.0 / (t.mass + 8.0), 0.8, 7.0) if floats.loose() else -camera.basis.z * clampf(190.0 / (t.mass + 9.0), 2.2, 9.0) + Vector3(0, 1.3, 0); let_go(going + body.velocity * (1.0 if floats.loose() else 0.6)); floats.recoil(going, t.mass); air.at("motion", camera.position, 0.3, 1.8)
	elif floats.loose(): _hop = true
	elif climbing() or floats.footed: _hop = true
	elif body.is_on_floor(): body.velocity.y = _push_off()


## How far off the middle of a wheel one may look and still have hold of it: it, and what it stands on.
const WHEEL_WIDE := 0.48
const SEES := 6.0
## Nothing there to be used. A hand goes out to it all the same, and it gives back the sound of what it is.
## A lamp in hand has its button under the thumb, unless there is something before one that wants the same key.
func _at_lamp() -> bool: return carrying < 0 or look.is_empty() or look.get("what", "") == "item"


func _try_it() -> void:
	if carrying >= 0 or not holding.is_empty() or floats.loose(): return
	if _out_of_reach(): hud.tell("Too far to reach."); return
	var p := camera.position; var ask_ := PhysicsRayQueryParameters3D.create(p, p - camera.basis.z * SEES, 3); ask_.exclude = [body.get_rid()]; var hit := get_world_3d().direct_space_state.intersect_ray(ask_)
	if hit.is_empty(): return
	if p.distance_to(hit.position) > REACH:
		if (hit.collider as Node).has_meta("machine"): hud.tell("Too far to reach.")
		return
	var says := cabin.says(hit.position); if says.is_empty(): says = MillMap.shut(hit.position)
	arms.gesture("refuse", hit.position)
	if says.is_empty() or says[1] == "": air.at("clank%d" % randi_range(1, 3), hit.position, 0.16, 0.6, 6.0)
	else: air.at(says[1], hit.position, 0.5, 1.0, 8.0)
	if not says.is_empty(): hud.tell(says[0])


## Is it at something that could be picked up that one looks, only from too far off?
func _out_of_reach() -> bool:
	if carrying >= 0 or not holding.is_empty() or look.get("what", "") != "": return false
	var p := camera.position; var ask := PhysicsRayQueryParameters3D.create(p, p - camera.basis.z * SEES, 3); ask.exclude = [body.get_rid()]; var hit := get_world_3d().direct_space_state.intersect_ray(ask)
	return not hit.is_empty() and hit.collider is MillItem


func _stow() -> void:
	if floats.unties() and holding.is_empty() and look.get("what", "") != "item": _line_does("reel_free", []); return
	if _tow != null: hud.tell("Far too big for my back.", "warn"); return
	if not holding.is_empty():
		var c: int = holding[0]; var e: int = holding[1]; if follows() and sim.can_coil(c): net.ask("wind", []); arms.gesture("stow"); return
		var n := sim.coil(c)
		if n < 0: hud.tell("Free the other end first." if sim.cables[c].kind == "power" else "That lead belongs to the drive.", "warn"); return
		holding = []; (ropes[c] as Node).queue_free(); ropes.erase(c); sim.items[n].at = camera.position - camera.basis.z * 0.8; _embody(n)
		if sim.stow(n) == "": arms.gesture("stow"); _stand(n); hud.tell("Cable wound up and on your back.")
		else: grab(n)
		return
	var id: int = carrying if carrying >= 0 else (look.item if look.get("what", "") == "item" else -1)
	if id < 0:
		if _out_of_reach(): hud.tell("Too far to reach."); return
		# It only ever puts away. What took the last thing off one's back as well did so whenever the aim at something was a hand's breadth out.
		# But it says so: who missed by that much walked off without it.
		hud.tell("Nothing there to take along."); arms.gesture("shake")
		return
	if sim.items[id].where not in ["world", "tray_out"]: return
	var why := ask("stow", [id])
	if why != "": hud.tell(why, "warn"); return
	arms.gesture("stow")
	if carrying == id: let_go()
	_stand(id); air.at("grab", camera.position, 0.5, 0.8)


func _take(k: int) -> void: var n := sim.in_place(sim.pocket(k)); if n >= 0 and carrying < 0 and holding.is_empty(): _bring(n)
func _bring(n: int) -> void: var t: MillItem = things[n]; t.stand(Transform3D(stance(), camera.position - camera.basis.z * 0.7)); arms.gesture("bring"); grab(n); _latched = true; set_meta("had", true)


# --- what is under the eye --------------------------------------------------------------------

const SWEEP := REACH + 0.7
func _see_what() -> Dictionary:
	var p := camera.position; var d := -camera.basis.z; var ask := PhysicsRayQueryParameters3D.create(p, p + d * SWEEP, 3); var skip: Array[RID] = [body.get_rid()]
	if carrying >= 0: skip.append((things[carrying] as MillItem).get_rid())
	ask.exclude = skip; var hit := get_world_3d().direct_space_state.intersect_ray(ask); var wall: float = p.distance_to(hit.position) if not hit.is_empty() else SWEEP; var best := {}; var score := 1.0
	var off := func(q: Vector3, wide: float) -> float: var t := (q - p).dot(d); return INF if t < 0.15 or t > REACH or t > wall + 0.22 else (p + d * t).distance_to(q) / wide
	var hands := carrying < 0 and holding.is_empty(); var lead: bool = not holding.is_empty() or carrying >= 0 and sim.items[carrying].kind == "CableCoil"
	if hands or lead or sim.items[carrying].kind == "Gyre":
		for id: String in MillMap.MACHINES.keys() + ["ring", "phases"]:
			var at: Vector3 = MillMap.RING_AT if id == "ring" else MillMap.MACHINES["drive" if id == "phases" else id].at
			if at.distance_squared_to(p) > 40.0: continue
			for k in MillMap.ports(id):
				if lead and not sim.in_port(id, k).is_empty(): continue
				var t := MillMap.port(id, k); var s: float = off.call(t.origin + t.basis.z * 0.05, 0.5 if lead else 0.14)
				if s < score and t.basis.z.dot(p - t.origin) > 0.0: score = s; best = {"what": "port", "machine": id, "port": k, "plug": sim.in_port(id, k), "where": t.origin}
	if lead and best.is_empty() and not hit.is_empty() and wall < REACH + 0.2 and (hit.collider as Node).has_meta("machine"): best = _free_port((hit.collider as Node).get_meta("machine"), hit.position)
	if not holding.is_empty(): return best
	if hands:
		for c: int in ropes:
			for e in 2:
				if sim.cables[c].ends[e].machine != "" or (net != null and net.taken_end(c, e)) or sim.home.has_end(c, e): continue
				var s: float = off.call((ropes[c] as MillRope).plugs[e].position, 0.2)
				if s < score: score = s; best = {"what": "plug", "cable": c, "end": e, "where": (ropes[c] as MillRope).plugs[e].position}
		for id: int in things:
			var t: MillItem = things[id]
			if (t.position.distance_squared_to(p) > SWEEP * SWEEP and hit.get("collider") != t) or not t.visible or view.bays.any(func(b: MillReclaim) -> bool: return b.eating == id) or hauler.load_id == id or (net != null and net.taken(id) and not sim.heavy(id)) or (hauler.has(id) and hauler.state == "tip"): continue
			var s: float = 0.45 if hit.get("collider") == t and wall < REACH else (INF if t is MillLength else off.call(t.position, minf(t.size, 0.3) * 0.7 + 0.06) + 0.1)
			if s < score: score = s; best = {"what": "item", "item": id, "where": t.position}
		for k in 3:
			var s: float = off.call(view.windows.bar_at(k), 0.24)
			if s < score: score = s; best = {"what": "valve", "valve": k, "machine": "coolant", "where": view.windows.bar_at(k)}
		for k in MillLock.WHEELS.size():
			if k == MillTender.WHEEL and not sim.forty.moored(): continue
			var s: float = off.call(MillLock.grip(k), WHEEL_WIDE)
			if s < score: score = s; best = {"what": "wheel", "wheel": k, "where": MillLock.grip(k)}
		if MillKettle.within(p):
			for k in 2:
				var s: float = off.call(MillAftRoom.grip(k), 0.26)
				if s < score: score = s; best = {"what": "tap", "tap": k, "where": MillAftRoom.grip(k)}
		if MillFire.within(p):
			for k in MillFire.HOOPS:
				var s: float = off.call(gallery.grip(k), 0.24)
				if s < score: score = s; best = {"what": "link", "link": k, "where": gallery.grip(k)}
		if yards.here() and yards._built:
			for e: Array in yards.pour.offers():
				var s: float = off.call(e[1], e[2])
				if s < score: score = s; best = {"what": e[0], "where": e[1]}
		if parasol.here():
			for e: Array in parasol.offers():
				var s: float = off.call(e[1], e[2])
				if s < score: score = s; best = {"what": e[0], "where": e[1]}
		if gate.here():
			for e: Array in gate.offers():
				var s: float = off.call(e[1], e[2])
				if s < score: score = s; best = {"what": e[0], "where": e[1]}
		if p.y > 7.0 and p.x > 13.0 and p.z < 46.0:
			for e: Array in cabin.offers(p, d):
				var s: float = off.call(e[1], e[2])
				if s < score: score = s; best = {"what": e[0], "door": e[3], "where": e[1]}
		if panes.more():
			var s: float = off.call(MillPanes.at(), 0.55)
			if s < score: score = s; best = {"what": "pane", "where": MillPanes.at()}
		if MillGarden.by_it(body.position, MillGarden.PICKS) and sim.garden.ripe() > 0:
			var from := body.position - MillGarden.MIDDLE; var k := MillGarden.piece(Vector2(from.x, from.z).angle()); var s: float = off.call(MillGarden.handful(k), 0.6) if sim.garden.plots[k] >= 1.0 else INF
			if s < score: score = s; best = {"what": "bed", "where": MillGarden.handful(k)}
		for k in MillSleep.STALLS.size():
			if MillSleep.stool(k) and not sim.forty.waits(): continue
			var s: float = off.call(MillSleep.stall(k) * (Vector3(0, 0.46, 0) if k >= MillSleep.SITS else Vector3(0, 1.05, 0.12)), 0.55)
			# From behind, all there is to see of a chair is its back.
			if MillSleep.chair(k): s = minf(s, off.call(MillSleep.stall(k) * Vector3(0, 0.80, -0.36), 0.50))
			if s < score: score = s; best = {"what": "stall", "stall": k, "where": MillDream.sees(k)}
		for e: Array in ([["reel", MillReel.GRIP, 0.40]] if sim.reel.is_home() or sim.reel.fast or floats.minds() else []) + ([["foot", sim.reel.end, 0.24]] if sim.reel.fast else []):
			var s: float = off.call(e[1], e[2])
			if s < score: score = s; best = {"what": e[0], "where": e[1]}
	if hands and best.is_empty() and not (not hit.is_empty() and ((hit.collider as Node).has_meta("machine") or (hit.collider as Node).has_meta("wreck"))): best = _plug_beside(off)
	if best.is_empty(): var l := floats.seen(p, d, minf(REACH, wall + 0.3)); if not l.is_empty(): return {"what": "line", "t": l.t, "rope": l.rope, "where": (l.rope as MillSpan).at(l.t)}
	if best.is_empty() and not hit.is_empty() and wall < REACH + 0.2:
		var on: Node = hit.collider
		if on.has_meta("wreck"): return {"what": "piece", "wreck": on.get_meta("wreck"), "piece": on.get_meta("piece"), "where": hit.position}
		if on.has_meta("rock") and floats.tied(): return {"what": "rock", "where": hit.position}
		if on.has_meta("machine"): return {"what": "machine", "machine": on.get_meta("machine"), "where": hit.position}
	return best


## A loose end lies thin on a dark floor: with nothing else to take, one that lies beside where one looks will do.
const BESIDE := 0.34
func _plug_beside(off: Callable) -> Dictionary:
	var best := {}; var score := 1.0
	for c: int in ropes:
		for e in 2:
			if sim.cables[c].ends[e].machine != "" or (net != null and net.taken_end(c, e)) or sim.home.has_end(c, e): continue
			var at: Vector3 = (ropes[c] as MillRope).plugs[e].position; var s: float = off.call(at, BESIDE)
			if s < score: score = s; best = {"what": "plug", "cable": c, "end": e, "where": at}
	return best


## The nearest socket of a machine with nothing in it, for whoever stands before it with a lead in the hand and looks at any part of it.
const ANY_PART := 1.5
func _free_port(id: String, from: Vector3) -> Dictionary:
	var best := {}; var far := ANY_PART
	for k in MillMap.ports(id):
		var at := MillMap.port(id, k).origin; var d := at.distance_to(from)
		if d < far and sim.in_port(id, k).is_empty(): far = d; best = {"what": "port", "machine": id, "port": k, "plug": [], "where": at}
	return best


## A part in the hand or on the back that the thing being looked at will take.
func _spare(id: String) -> int:
	if id == "coolant" and carrying >= 0 and sim.items[carrying].kind == "Flask" and sim.in_place("rack") < 0: return carrying
	if id in MillTender.SEATS: return carrying if carrying >= 0 and sim.items[carrying].kind == MillTender.PLANT and sim.in_place(MillTender.seat(id)) < 0 else -1
	var wants := "Canister" if id == "pilot" else sim.lacks(id)
	if carrying >= 0 and id == "pilot" and sim.items[carrying].kind == "OreIce": return carrying
	if carrying >= 0: return carrying if wants != "" and sim.items[carrying].kind == wants else -1
	for n in sim.tray(): if sim.items[n].kind == wants: return n
	return -1


## Take the end of the line that is carried, off its reel or off what it is fast to.
func _take_line() -> void: _line_does("reel_take", [])


func _press_reel() -> void:
	if floats.minds(): _line_does("reel_mind", [MillReel.HOLDS if sim.reel.minds == MillReel.RUNS_OUT else MillReel.RUNS_OUT])
	else: _take_line()
func _use_reel() -> void:
	if floats.minds(): _line_does("reel_mind", [MillReel.HAULS if sim.reel.minds != MillReel.HAULS else MillReel.HOLDS])
	else: _line_does("reel_take" if sim.reel.is_home() else "reel_in", [])


## At the furnace: the hook put on or taken off, the winch, up or down, and the lever that lets go.
func _tom_does(what: String, way: int) -> void:
	var at: Vector3 = look.get("where", camera.position); var no := ""
	match what:
		"hook": no = ask("hook_off" if sim.pot.hooked else "hook_on", [])
		"throw": no = ask("let_go_pot", [])
		"winding": no = ask("winch", [way + 1])
	arms.gesture("refuse" if no != "" else "use", at); if no != "": hud.tell(no, "warn")


## Something done with that line, and what it looks and sounds like.
func _line_does(verb: String, args: Array) -> void:
	var at: Vector3 = look.get("where", camera.position); var no := ask(verb, args); arms.gesture("refuse" if no != "" else "use", at); if no != "": hud.tell(no, "warn"); return
	air.at("grab", at, 0.6, 0.8 if verb == "reel_take" else 0.6)


func use() -> void:
	match look.get("what", ""):
		"line": floats.take(look.t, look.rope); return
		"reel": _use_reel(); return
		"foot": _take_line(); return
		"stall": dream.lie(look.stall); return
		"bed": _pick(); return
		"pane": panes.next(); return
		"cab": arms.gesture("use", look.where); ask("cab", [look.door]); cabin.tried(look.door); return
		"log": arms.gesture("use", look.where); cabin.turn(); return
		"link": var no := ask("link", [look.link]); arms.gesture("refuse" if no != "" else "use", look.where); if no != "": hud.tell(no, "warn")
		"rock": _line_does("reel_fast", [look.where]); return
		"tap": var no := ask("tap", [look.tap]); arms.gesture("refuse" if no != "" else "use", look.where); if no != "": hud.tell(no, "warn")
		"mast", "lace", "wrist", "bolt", "unstrap", "peg": var no := ask("hook" if look.what == "peg" else look.what, []); arms.gesture("refuse" if no != "" else "use", look.where); if no != "": hud.tell(no, "warn")
	if look.get("what", "") in ["link", "tap", "mast", "lace", "wrist", "bolt", "unstrap", "peg"]: return
	if look.get("what", "") in ["hook", "throw", "winding"] or look.get("machine", "") == "winch" and look.what == "machine": _tom_does(look.what if look.what != "machine" else "winding", 0 if sim.pot.run != 0 else 1); return
	if look.get("what", "") == "port":
		if not holding.is_empty(): _plug_in(); return
		if carrying >= 0 and yard.fix(): return
		if carrying >= 0 and sim.items[carrying].kind == "CableCoil" and (look.plug as Array).is_empty(): _uncoil(); return
		if carrying >= 0 and sim.items[carrying].kind == "Gyre":
			var n := carrying; var no := ask("dock", [n, look.machine, look.port])
			if no != "": hud.tell(no, "warn")
			else: let_go(); _stand(n)
			return
		if carrying < 0 and look.plug.is_empty():
			for n in sim.tray(): if sim.items[n].kind == "CableCoil": _bring(n); _uncoil(); return
			var near := _coil_by(); if near >= 0: grab(near); if carrying == near: _latched = true; set_meta("had", true); _uncoil()
			if near >= 0: return
			hud.tell("You have no cable. Coils are lying about, and the printer makes more."); return
	if carrying >= 0 and yard.fix(): return
	if carrying >= 0 and sim.items[carrying].kind == MillParasol.FOIL: parasol.shades = not parasol.shades; air.at("servo", camera.position, 0.25, 1.7); return
	var arm: int = carrying if carrying >= 0 else (look.item if look.get("what", "") == "item" else -1)
	if arm >= 0 and sim.items[arm].kind == "PartArm" and not sim.armed: if carrying == arm: let_go()
	if arm >= 0 and ask("rearm", [arm]) == "": return
	if arm >= 0 and sim.items[arm].kind == MillLamps.KIND and _at_lamp(): ask("light", [arm]); arms.gesture("use", things[arm].to_global(MillLamps.GLASS)); return
	if _may_sow():
		sim.items[carrying].at = things[carrying].position; var no := ask("sow", [carrying]); arms.gesture("refuse" if no != "" else "use", MillGarden.MIDDLE + Vector3(0, 0.6, 0)); if no != "": hud.tell(no, "warn")
		return
	if arm >= 0 and sim.items[arm].kind in MillMap.WORN:
		if carrying == arm: let_go()
		var no := ask("wear", [arm]); if no != "": hud.tell(no, "warn")
		return
	if look.get("what", "") == "item" and carrying < 0: grab(look.item); _latched = true; set_meta("had", true); return
	if look.get("what", "") == "piece" and carrying >= 0 and sim.items[carrying].kind == "Flask":
		var no := ask("pour", [look.wreck, carrying]); if no != "": hud.tell(no, "warn"); arms.gesture("refuse")
		return
	if look.get("what", "") == "wheel": _take_wheel(look.wheel); return
	if look.get("what", "") == "" and floats.crosses() != MillOver.NOT:
		var no := floats.cross(); if no != "": hud.tell(no, "warn")
		return
	var id: String = look.get("machine", "")
	if id == "" and look.is_empty(): _try_it(); return
	if id in ["", "ring", "phases"]: return
	var part := _spare(id)
	if part >= 0:
		var why := ask("fit", [id, part])
		if why == "":
			arms.gesture("fit", look.where)
			if carrying == part: let_go()
			if sim.items[part].where == "gone": _forget(part)
			else: _stand(part)
			return
		hud.tell(why, "warn"); arms.gesture("refuse"); return
	if look.what == "valve": _take_grip(look.valve); return
	arms.gesture("use", look.where)
	if id == "hauler":
		if hauler.awake and not hauler.resting and hauler.shut_by >= 0: hud.tell("It cannot get by. " + yard.across(), "warn"); air.at("servo", hauler.position, 0.4, 0.5)
		elif hauler.awake:
			hud.tell("H-4 goes back to work." if hauler.resting else "H-4 stands down."); if follows(): net.ask("rest", [])
			else: hauler.resting = not hauler.resting
			air.at("servo", hauler.position, 0.7, 0.7)
		else: hud.tell(yard.keeps_down(), "warn"); air.at("servo", hauler.position, 0.4, 0.5); yard.heaves()
	elif id == "printer": _open_list()
	elif id == MillHeart.ID: _open_casts()
	elif id == "sight": _sight(true)
	elif _switched(id):
		var no := ask("lever", [id])
		if no != "": hud.tell(no, "warn"); air.at("click", look.where, 0.6, 0.6)
		elif id not in ["pilot", "dray"] and not sim.live(id): hud.tell(sim.dark(id), "warn") # Its switch goes off with nothing else to show for it.
		elif id == "bearings": get_tree().create_timer(0.5).timeout.connect(says_bearings) # as long as the word takes to come from the ship, for who is aboard as a guest


## Thrown on, and the wheels lie where they lay: why.
func says_bearings() -> void:
	if sim.on.bearings and sim.power.knows("bearings") and sim.working("bearings") and not sim.wheels.floats(sim): hud.tell("The wheels do not lift. What holds them up must never stop, and the mill can.", "warn")


## Is there a switch on it to throw?
func _switched(id: String) -> bool: return id in ["pilot", "dray", "wheels", "strike"] or (MillMap.MACHINES.get(id, {}).has("draws") and id not in MillMap.UNSWITCHED)


## Take hold of a cold line's grip. While it is held, the keys that walk push it and pull it.
func _take_grip(k: int) -> void:
	var no := sim.slide(k, 0.0); if no != "": hud.tell(no, "warn"); arms.gesture("refuse"); return
	grasp = k; _gripped = _clock; _moved = false; _notch = roundi(sim.valves[k] * 4.0); air.at("grab", view.windows.bar_at(k), 0.4, 0.8)


func _slide(dt: float) -> void:
	var c := settings.controls; var go := float(c.down("back")) - float(c.down("forward"))
	if not (c.down("hands") or c.down("use")) or not hud.list.is_empty() or view.windows.bar_at(grasp).distance_to(camera.position) > REACH + 0.5:
		if not _moved and _clock - _gripped < 0.5: hud.tell("It has to be held, and then pulled or pushed.")
		grasp = -1; return
	if go != 0.0: _moved = true; sim.slide(grasp, go * SLIDES * dt)
	var n := roundi(sim.valves[grasp] * 4.0); if n != _notch: _notch = n; air.at("click", view.windows.bar_at(grasp), 0.14, 0.45, 5.0)


## Lay hold of a wheel. It winds for as long as it is held.
func _take_wheel(k: int) -> void:
	var no := sim.lock.why(sim, k); if no != "": hud.tell(no, "warn"); arms.gesture("refuse"); return
	winding = k; air.at("grab", MillLock.grip(k), 0.4, 0.8); if k == MillVoyage.WHEEL: keep()


func _wind(dt: float) -> void:
	var c := settings.controls; if not playing or not (c.down("hands") or c.down("use")) or not hud.list.is_empty() or MillLock.grip(winding).distance_to(camera.position) > REACH + 0.3: winding = -1; return
	# On somebody else's ship it is their machine that winds it, for as long as it is told of hands on the wheel.
	var no := sim.lock.why(sim, winding) if follows() else sim.lock.turn(sim, winding, dt)
	if no != "": winding = -1; if no not in [MillLock.DONE, MillWheels.DRAWN]: hud.tell(no, "warn")


## Put your eyes to the lance's, or take them away.
func _sight(on: bool) -> void:
	if on and not sim.live("lance"): hud.tell("Dark. " + sim.dark("lance"), "warn"); air.at("click", camera.position, 0.5, 0.6); return
	if on == sighting: return
	if on and net != null and net.sight_taken(): hud.tell("Somebody is at it.", "warn"); return
	sighting = on; arms.visible = not on; camera.fov = 48.0 if on else 72.0; hud.sight = {"on": true} if on else {}; _assayed = 0.0; body.velocity = Vector3.ZERO; _was_at = body.position; air.at("servo", camera.position, 0.4, 1.4)


## Tell the ship to lie by another rock.
func _go(k: int) -> void:
	hud.sight = {"on": true}; if follows(): net.ask("go", [k]); return
	set_out(k)


func set_out(k: int) -> void:
	var no := rock.go(k); if no != "": hud.tell(no, "warn"); return
	air.passing = _passes(); air.at("groan%d" % randi_range(1, 4), camera.position, 0.9, 0.5, 60.0); air.at("thump", camera.position, 0.8, 0.5, 60.0); air.tremor = maxf(air.tremor, 0.35); air.passing = false


## A coil brought to a socket: one end goes in, the other is in your hand.
## A coil lying within a step, for whoever would plug in and has none on the back.
const BY_ONE := 1.9
func _coil_by() -> int:
	var best := -1; var far := BY_ONE
	for id: int in things:
		if sim.items[id].kind != "CableCoil" or sim.items[id].where != "world" or not (things[id] as MillItem).visible or (net != null and net.taken(id)) or hauler.has(id): continue
		var d := (things[id] as MillItem).position.distance_to(body.position); if d < far: far = d; best = id
	return best
func _has_cable() -> bool: return _coil_by() >= 0 or sim.tray().any(func(n: int) -> bool: return sim.items[n].kind == "CableCoil")


func _uncoil() -> void:
	if follows(): net.ask("uncoil", [carrying, look.machine, look.port]); return
	var id := carrying; var where := look; let_go(); var c := sim.uncoil(id)
	if c < 0: return
	_forget(id); var why := sim.plug(c, 0, where.machine, where.port); var a: Vector3 = where.where
	if why != "": hud.tell(why, "warn"); return
	sim.cables[c].ends[1].at = camera.position - camera.basis.z * 0.6; _string(c); holding = [c, 1]; _latched = true; set_meta("had", true); _seat(c); air.at("plugin", a, 0.7)


## The steel underfoot, if that is what is there.
func stands_on() -> MillLength:
	if climbing(): var h := climb._ray(body.position + climb.frame.y * 0.1, body.position - climb.frame.y * 0.2); return h.get("collider") as MillLength
	for k in body.get_slide_collision_count(): var c := body.get_slide_collision(k); if c.get_collider() is MillLength and c.get_normal().y > 0.5: return c.get_collider()
	return null


func free_hauler() -> void: hauler.awake = true; hud.tell("H-4 is up.", "good"); air.at("servo", hauler.position, 0.9, 0.6)


## The ship takes you in and gives you back another way: dark, and the ring going round, and light. Not what those hands held.
func _become(what: String) -> void:
	let_go(); first_sight.end(); _shaping = 2.3; hud.dark = 1.0; air.at("servo", view.head.global_position, 0.9, 0.5, 14.0); air.at("print", view.head.global_position, 0.8, 0.7, 10.0); var t := create_tween(); t.tween_interval(0.5); t.tween_callback(_step_out.bind(what))
## Blind for so many seconds, and a second more of seeing badly.
func shut_eyes(seconds: float) -> void: _shaping = maxf(_shaping, seconds + 1.0)
## It stands before what made it, and looks up at that.
func _step_out(what: String) -> void: _be(what); body.position = MillMap.place("printer", MillFirstSight.STANDS); _was_at = body.position; yaw = MillMap.MACHINES.printer.yaw * PI / 180.0; pitch = 0.0; first_sight.begin(what); _title((MillMap.SHAPES[what].name as String).to_upper(), 3.6)


func _forget(id: int) -> void:
	shards.forget(id)
	if not things.has(id): return
	var was: MillItem = things[id]; things.erase(id); var at := was.position; var wide := was.size; was.collision_layer = 0; was.queue_free(); _stir(at, wide)


## What leaned on a thing that is gone, or lay on it, is to notice: a body asleep hangs in the air where the other was. And once more when the
## other is out of the world for certain, for one that was only just dropping off went to sleep on what was no longer there.
const AGAIN := 0.12
func _stir(at: Vector3, wide: float, last := false) -> void:
	for n: int in things: var t: MillItem = things[n]; if not t.freeze and not t.carried and t.position.distance_to(at) < wide + t.size + 0.3: t.sleeping = false
	if not last: get_tree().create_timer(AGAIN).timeout.connect(_stir.bind(at, wide, true))


func _open_list() -> void:
	if not sim.live("printer"): hud.tell("The printer is dark. " + sim.dark("printer"), "warn"); return
	if sim.printing != "" or sim.in_place("tray_out") >= 0: hud.tell("It is busy." if sim.printing != "" else "Take what it made first."); return
	hud.lister = "printer"; _fill_list(); hud.picked = 0; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; air.at("click", camera.position, 0.5)


## What the cold pot can be asked for.
func _open_casts() -> void:
	var no := sim.heart.wants(sim); if no == "" and sim.heart.casting != "": no = "It is still pouring the last."
	if no != "": hud.tell(no, "warn"); return
	hud.lister = MillHeart.ID; _fill_list(); hud.picked = 0; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; air.at("click", camera.position, 0.5)


func _fill_casts() -> void:
	for c: String in MillHeart.CASTS: hud.list.append({"kind": "", "cast": c, "name": MillSteel.NAMES[c], "why": "%.1f m, %.0f kg. %s" % [MillHeart.CASTS[c], MillHeart.weighs(c), MillHeart.ABOUT[c]], "wanted": false, "cost": [["metal", MillHeart.costs(c), sim.store.metal]], "can": sim.store.metal >= MillHeart.costs(c)})


## Filled afresh every frame while it is open, so what is in store is never out of date.
func _fill_list() -> void:
	hud.list = []
	if hud.lister == MillHeart.ID: _fill_casts(); return
	for w in sim.shapes(): if w != sim.shape: hud.list.append({"kind": "", "shape": w, "name": "Become " + (MillMap.SHAPES[w].name as String).to_lower(), "why": MillMap.SHAPES[w].about, "wanted": false, "cost": [], "can": true})
	for w in sim.worn: hud.list.append({"kind": "", "off": w, "name": "Take off " + (MillMap.ITEMS[w][0] as String).to_lower(), "why": MillMap.ITEMS[w][4], "wanted": false, "cost": [], "can": true})
	for r in sim.wanted():
		var cost: Array = []; for m: String in MillMap.RECIPES[r][0]: cost.append([m, MillMap.RECIPES[r][0][m], sim.store[m]])
		var by := sim.needed(r); hud.list.append({"kind": r, "name": MillMap.ITEMS[r][0], "why": ("Wanted by " + ("you" if by == "you" else (MillMap.MACHINES[by].name as String).to_lower()) + (". " + sim.lacking(r) if sim.lacking(r) != "" else "")) if by != "" else MillMap.ITEMS[r][4], "wanted": by != "", "cost": cost, "can": sim.affords(r)})
	# It makes bodies too: that is the best thing about it, and for a whole hour nobody guessed.
	if sim.shapes().size() == 1: hud.list.append({"kind": "", "only": true, "name": "Become something else", "why": "It knows one shape, and you are in it. It learns from whatever it is fed whole.", "wanted": false, "cost": [], "can": false})


func _make(n: int) -> void:
	if n >= hud.list.size(): return
	if hud.list[n].has("only"): hud.tell("It has no other shape to give."); air.at("click", camera.position, 0.5, 0.6); return
	if hud.list[n].has("off") and follows(): net.ask("shed", [hud.list[n].off]); _close_list(); return
	if hud.list[n].has("off"): var what: String = hud.list[n].off; _close_list(); _embody(sim.shed(what, MillMap.place("printer", Vector3(0.9, 1.2, 2.9)))); _dress(); return
	var why := ask("cast", [hud.list[n].cast]) if hud.list[n].has("cast") else ask("become", [hud.list[n].shape]) if hud.list[n].has("shape") else ask("make", [hud.list[n].kind]); if why != "": hud.tell(why, "warn"); air.at("click", camera.position, 0.5, 0.6); return
	_close_list()


func _close_list() -> void: hud.list = []; _capture()


## What each cable lies among is looked up now and then: whatever stands near it, about as broad as it is long, and is not in anybody's hands. One that a
## thing was put down on wakes, and gets out from under.
const AMONG := 0.2
const BROAD := 0.7
var _amongst := 0.0
func _among(dt: float) -> void:
	_amongst -= dt; var look_ := _amongst <= 0.0; if look_: _amongst = AMONG
	var posts: Array = []; if look_: for id: int in things: var post := post_of(things[id]); if not post.is_empty(): posts.append(post)
	for c: int in ropes:
		var r: MillRope = ropes[c]
		for id: int in r.shoves: var t: MillItem = things.get(id); if t != null and not t.freeze and not t.carried and t.mass < MillMap.LIFTS and not follows(): t.sleeping = false; t.apply_central_impulse((r.shoves[id] as Vector3) * t.mass * 0.25)
		r.shoves.clear(); if not look_: continue
		var box := AABB(r.at[0], Vector3.ZERO); for p in r.at: box = box.expand(p)
		box = box.grow(MillRope.LINK); r.among = posts.filter(func(q: Array) -> bool: return box.grow(q[2]).has_point(q[1]) and not r.ends_on(q[1], q[2])); if r.asleep() and r.among.any(r.pierced): r.wake()
static func post_of(t: MillItem) -> Array:
	if t == null or not t.visible or t.carried or t.freeze or t is MillLength or t.model == null or t.model.mesh == null: return []
	var box := t.model.global_transform * t.model.mesh.get_aabb(); var small := minf(box.size.x, box.size.z) * 0.5; var large := maxf(box.size.x, box.size.z) * 0.5
	return [t.id, box.get_center(), small, box.position.y, box.end.y] if small > 0.05 and large < BROAD and large < small * 1.6 and box.size.y > 0.12 else []


# --- each frame --------------------------------------------------------------------------------

func _physics_process(dt: float) -> void:
	if not ready_to_play: return
	_was_at = body.position; _stride_was = _stride
	hud.frost = lerpf(hud.frost, pow(sim.chill.cold(), 1.1), minf(1.0, dt * 1.5)); if (sim.chill.pace() < 1.0) != _stiff: _stiff = not _stiff; if _stiff: hud.tell("Your joints are stiffening.", "warn")
	_shaping = maxf(0.0, _shaping - dt); hud.dark = maxf(maxf(dream.shut, clampf(_shaping - 1.0, 0.0, 1.0)), _unwoken()); _awake += 1
	var led := follows(); if net != null: net.step(dt)
	if runs():
		sim.me.at = _place(body.position, sim.me.at)
		if led: sim.drift(dt)
		else: sim.step(dt)
		if dream.lying() or sleeves.inside(): pass
		elif not sighting: _walk(dt)
		elif playing: _steer(dt)
		# No place at all: neither a saved game nor the other droid would take it for one.
		if not MillTurn.somewhere(body.position, MillWire.FAR): floats.over.leave(); floats.jets.leave(); wake_at(floats.stood)
		_carry(dt); cuts = []; if playing: _cut(dt)
		dream.step(dt)
	var space := get_world_3d().direct_space_state
	if not holding.is_empty(): (ropes[holding[0]] as MillRope).hold(holding[1], hand())
	_among(dt)
	for c: int in ropes: if not yards.waits(ropes[c]): (ropes[c] as MillRope).step(dt, space)
	if not runs(): return
	air.passing = _passes(); if not led: for b in view.bays: b.step(things, sim, dt)
	lamps.step(); view.pilot.draw(things, sim, dt); yard.step(dt); rock.step(dt); porch.step(dt); dray.step(dt); deep.step(dt); gallery.step(dt); yards.step(dt); hull.step(); arch.step(); kettle.step(dt); parasol.step(dt); gate.step(dt); forty.step(dt); lead.step(dt); sleeves.step(dt); plot.step(); caster.step(); line.step(dt); gas.step(dt); run.step(dt); _bits(dt)
	if led: vigil._notice(); return
	dread.step(dt); trail.goes(dt); feed.step(dt); vigil.step(dt); hauler.follow(things, view.bays, sim, carrying, nearest(hauler.position), dt); air.passing = false
	for id: int in things:
		# What somebody has hold of is not lost, however far off they are being taken.
		if id == carrying or net != null and net.taken(id): continue
		var t: MillItem = things[id]
		if sim.items[id].where != "world" or not (rock.lost(t.position) or (t.position.x < 21.0 and t.position.y < -3.0)) or rock.keeps(t.position) or MillWheels.within(t.position) or MillFire.within(t.position): continue
		# Too much for anybody to have brought back: it hangs where it got to. But what there is only one of is never lost.
		if t.position.x > MillReel.OVER and sim.heavy(id) and t.kind not in MillMap.WHOLE: t.linear_velocity = Vector3.ZERO; continue
		if t.position.x < 21.0 and t.position.y < 30.0: t.position = Vector3(-8.6, 1.5, 16.0)
		# Whatever goes adrift out there is found again where it fouled the line.
		elif t.position.x > MillTender.AWAY and t.position.y > MillRock.HEARS.end.y: t.position = MillTender.line(clampf(MillTender.nearest(t.position), 40.0, MillTender.LONG - 4.0)) - Vector3(0, 0.3 + t.size, 0)
		else: t.position = Vector3(24.4, 1.5, MillGround.PORT)
		t.linear_velocity = Vector3.ZERO; t.angular_velocity = Vector3.ZERO


## Standing at the sight: the keys that walk turn the lance instead.
func _steer(dt: float) -> void:
	if not sim.live("lance") or _shaping > 0.0: _sight(false); return
	var down := func(id: String) -> float: return float(settings.controls.down(id))
	var go := Vector2(down.call("right") - down.call("left") + Input.get_axis("ui_left", "ui_right"), down.call("forward") - down.call("back") + Input.get_axis("ui_down", "ui_up")).limit_length(1.0)
	if sim.belt.going():
		# It keeps its eye on where it is going.
		var to := MillIntake.aim_of(sim.belt.middle(sim.belt.bound)) - sim.intake.laid; sim.intake.turn(to * minf(1.0, dt * 0.8)); hud.sight = {"on": true, "going": sim.belt.went}; return
	if go != Vector2.ZERO: sim.intake.turn(go * dt * 0.16)
	_assayed -= dt; if _assayed <= 0.0: _assayed = 0.2; hud.sight = rock.assay(Basis.looking_at(-feed.sees().basis.z) * Vector3.FORWARD); hud.sight.on = true


func _walk(dt: float) -> void:
	var free := hud.list.is_empty() and playing; var keys := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_down", "ui_up")) if free else Vector2.ZERO
	if keys != Vector2.ZERO: _turn(Vector2(-keys.x, keys.y) * 1.8 * dt)
	var down := func(id: String) -> float: return float(settings.controls.down(id) and free)
	var go := Vector2(down.call("right") - down.call("left"), down.call("back") - down.call("forward")).limit_length(1.0); var fast := 5.6 if settings.controls.down("hurry") else 3.3
	# Cold joints drag, whatever one is at.
	go *= sim.chill.pace()
	if _tow != null: var two := net != null and net.both(carrying); fast = (3.2 if two else 2.1) * clampf(1.2 - (things[carrying] as MillItem).mass * lerpf(0.45, 1.0, rock.pull(body.position)) / (520.0 if two else 260.0), 0.5, 1.0) * clampf(1.9 - _slack, 0.15, 1.0)
	elif carrying >= 0: fast *= clampf(1.15 - (things[carrying] as MillItem).mass / 90.0, 0.45, 1.0)
	if grasp >= 0: _slide(dt); go = Vector2.ZERO
	if winding >= 0: _wind(dt); go = Vector2.ZERO
	floats.tether(); floats.feet(go, dt); var hop := _hop; climb.pull = 0.0 if floats.loose() else rock.pull(body.position); climb.aim = camera.global_basis * Vector3.FORWARD
	if floats.jets.brought != MillJets.NOT: _hop = false; floats.ride(hop, dt); _heard_moving(dt); return
	if floats.on >= 0.0: _hop = false; floats.climb_along(go, settings.controls.down("hurry"), hop, dt); _strayed(); _heard_moving(dt); return
	_head.disabled = climbing() or not floats.loose()
	if climbing(): floats.feel(dt); floats.paddle(go, dt); _crawl(go, dt); return
	if floats.footed and hop: floats.leap(); hop = false
	if floats.loose(): _hop = false; floats.drift(go, settings.controls.down("hurry"), hop, dt); _strayed(); _heard_moving(dt); return
	floats.near = false; _hop = false; body.motion_mode = CharacterBody3D.MOTION_MODE_GROUNDED
	_clambers = maxf(0.0, _clambers - dt); if _clambers > 0.0 and _clambers < 0.7 and body.is_on_floor(): _clambers = 0.0
	if _clambers > 0.0: go = Vector2(0, -1); fast = 2.4 if body.position.y > _clears else 0.0
	var want := Basis(Vector3.UP, yaw) * Vector3(go.x, 0, go.y) * fast; var flat := Vector3(body.velocity.x, 0, body.velocity.z).lerp(want, 1.0 - exp(-dt * ((9.0 if want.length_squared() > 0.01 else 13.0) if body.is_on_floor() or _clambers > 0.0 else (2.0 if not yards.here() else MillYards.STEERS))))
	if yards.here() and not body.is_on_floor(): flat += sim.turn.sideways(body.velocity) * Vector3(1, 0, 0) * dt
	# A cable run out to its end holds you back.
	if not holding.is_empty():
		var r: MillRope = ropes[holding[0]]; var over := r.strain() - MillRope.TAUT; var straight := r.at[0].distance_to(r.at[r.at.size() - 1]) > r.length * 0.8
		if over > 0.0:
			var back := r.pull(holding[1]); back.y = 0.0; back = back.normalized(); var out := -flat.dot(back)
			if out > 0.0: flat += back * out
			flat += back * minf(over * 14.0, 2.5)
			_pulls = _pulls + dt if out > 0.0 else 0.0
			if not straight and _pulls > 0.6 and _tells <= 0.0: _tells = 6.0; hud.tell("The cable is caught on something, or too short to go round it.")
			if straight and _tells <= 0.0: _tells = 6.0; hud.tell("That is all of this cable. Another can go on from a free socket on whatever it reaches.")
	flat += _tipping() * 2.6 * dt; _tells -= dt; body.velocity = Vector3(flat.x, body.velocity.y - (MillFloat.GRIPS_AT if floats.footed else 9.8 * rock.pull(body.position) * sleeves.bears_up()) * dt if not body.is_on_floor() or sleeves.bears_up() < 0.0 else maxf(body.velocity.y, 0.0), flat.z); if sleeves.bears_up() < 0.0: body.velocity.y = minf(body.velocity.y, MillSleeves.LIFTS)
	var before := body.position; var drop := -body.velocity.y; body.move_and_slide(); if drop > FALLS and body.is_on_floor(): _comes_down(drop)
	# What is loose is shoved along, slower the more it weighs, and you go at its pace: no stop and start.
	var shoving := false
	for i in body.get_slide_collision_count():
		var h := body.get_slide_collision(i); var r := h.get_collider() as RigidBody3D
		if run.rides() and run.ours(h.get_collider()): shoving = true
		# Its mouth is shut to whoever still goes about, and says so.
		if _tells <= 0.0 and h.get_collider() is StaticBody3D and (h.get_collider() as StaticBody3D).collision_layer == MillReclaim.KEEP_OUT and (h.get_collider() as Node).get_parent() is MillReclaim and want.dot(-h.get_normal()) > 1.0: _tells = 8.0; hud.tell("It takes what has stopped. You have not."); air.at("click", camera.position, 0.5, 0.5)
		if r == null or h.get_normal().y > 0.7 or (r.freeze and not (follows() and r is MillItem)): continue
		var way := -h.get_normal(); way.y = 0.0; way = way.normalized()
		if follows() and r.freeze: if want.dot(way) > 0.0 and sim.items[r.id].where == "world": net.push = [r.id, way, want.dot(way)]
		if r.freeze: continue
		# What weighs nothing can be put in motion by anybody, but it is no less to set going.
		var pace := want.dot(way) * maxf(clampf(1.0 - r.mass / 90.0, 0.0, 0.85), ADRIFT if floats.at_loose(r.position) else 0.0)
		if pace <= 0.0: continue
		shoving = true; MillItem.shove(r, way, pace, dt, want.length() > HURRIES or floats.at_loose(r.position))
		if body.velocity.dot(way) < pace: body.velocity += way * (pace - maxf(0.0, body.velocity.dot(way)))
	# Over a kerb or a cable tray.
	if body.is_on_wall() and not shoving and want.length() > 0.5 and body.velocity.y <= 0.1:
		var up := body.global_transform.translated(Vector3(0, 0.3, 0))
		if not body.test_move(body.global_transform, Vector3(0, 0.3, 0)) and not body.test_move(up, want.normalized() * 0.16): body.position += Vector3(0, 0.07, 0) + want.normalized() * 0.015
	_strayed()
	var moved := Vector2(body.position.x - before.x, body.position.z - before.z).length(); _stride += moved; _pad += moved
	if _pad > 0.62: _pad = 0.0; if body.is_on_floor(): air.at("pad%d" % randi_range(1, 3), body.position, 0.16 if fast < 4.0 else 0.24, 1.15, 4.0)
	air.own("motion", clampf(moved / dt / 5.6, 0.0, 1.0) * 0.16 + (0.05 if carrying >= 0 else 0.0), 0.75 + moved / dt * 0.09 - (0.12 if carrying >= 0 else 0.0), dt)


## Which way down has tipped where you stand, and how far.
func _tipping() -> Vector3:
	for b in view.bays: var much := b.tips(body.position); if much > 0.0: return b.inward() * much
	return Vector3.ZERO


## Out of the ship's hearing there is no droid, only a body. You wake where you last stood.
func _strayed() -> void:
	if not rock.lost(body.position) and not floats.stranded():
		if (floats.on >= 0.0 or floats.near or (climb.grips if climbing() else body.is_on_floor())) and body.position.distance_to(_firm) > 1.0: _firm = body.position
		return
	if body.position.x > MillRock.OUT_X or MillRock.over_holds(body.position): floats.fetched(); return
	wake_at(_firm if not rock.lost(_firm) else Vector3(-5.4, 8.1, 2.4))


## The same place, told another way: what is held comes too, and nobody is to see it.
func moved_to(p: Vector3, turned: Basis) -> void:
	if carrying >= 0: var t: MillItem = things[carrying]; t.transform = Transform3D(turned * t.basis, p + turned * (t.position - body.position)); t.linear_velocity = Vector3.ZERO; t.reset_physics_interpolation()
	body.position = p; _was_at = p; _firm = p; body.reset_physics_interpolation()


## What was up is down. One goes on looking at the same thing, and the head comes round to the right way up.
func lolled(by: Basis) -> void:
	var was := by * Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch); var way := -was.z; pitch = clampf(asin(clampf(way.y, -1.0, 1.0)), -1.5, 1.5); yaw = atan2(-way.x, -way.z)
	var now := (Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)).inverse() * was; loll = atan2(now.x.y, now.x.x)


## Come to at a place, after a moment of nothing.
func wake_at(p: Vector3, why := "The ship lost you out there.") -> void:
	body.position = p; body.velocity = Vector3.ZERO; _was_at = body.position; shut_eyes(1.2); hud.tell(why, "warn"); if carrying >= 0: let_go()
	floats.woke()


## What is heard of a body going hand over hand.
func _heard_moving(dt: float) -> void:
	var pace := absf(floats.pace) if floats.on >= 0.0 else body.velocity.length() * float(floats.near); _pad += pace * dt; if _pad > MillFloat.GRIPS: _pad = 0.0; air.at("grab", camera.position, 0.10, 1.3, 3.0)
	air.own("motion", clampf(pace / 5.0, 0.0, 1.0) * 0.10, 0.8, dt)


## Nothing falls here, for this thing and for who has hold of it.
func _unweighed(t: MillItem) -> bool: return floats.at_loose(t.position) and (floats.on >= 0.0 or floats.at_loose(floats.middle()))
## What is held is more than one body lifts.
func _burdened() -> bool: return carrying >= 0 and sim.heavy(carrying)


## A heavy thing is held before you where nothing falls, and drawn along the floor where it does.
func _reweigh() -> void:
	if not _burdened(): return
	var t: MillItem = things[carrying]; var none := floats.on >= 0.0 or _unweighed(t)
	if none and _tow != null: _tow = null; t.gravity_scale = 0.0; _grip = stance().inverse() * t.basis; _strain = 0.0
	elif not none and _tow == null:
		if not MillMap.SHAPES[sim.shape].drags: hud.tell(MillSim.BEYOND, "warn"); let_go(); return
		_tow = t.center_of_mass; t.gravity_scale = 1.0; t.physics_material_override.friction = 0.45; _strain = 0.0


## Down off something high. A droid takes no harm by it, and everybody hears: how fast it came is how hard the hall rings.
const FALLS := 5.0
const FAR_DOWN := 11.0
func _comes_down(fast: float) -> void:
	var hard := clampf((fast - FALLS) / 9.0, 0.0, 1.0); air.at("thump", body.position, 0.5 + 0.5 * hard, 1.0 - 0.35 * hard, 18.0 + 30.0 * hard); air.at("clank%d" % randi_range(1, 3), body.position, 0.25 + 0.6 * hard, 0.9 - 0.3 * hard, 16.0 + 20.0 * hard); air.tremor = maxf(air.tremor, 0.14 + 0.34 * hard)
	_jolt = maxf(_jolt, 0.35 + 0.65 * hard); if fast > FAR_DOWN and not has_meta("fell"): set_meta("fell", true); hud.tell("A long way down. Nothing in this body minds.")


## The same, on six feet and any side of anything.
func _crawl(go: Vector2, dt: float) -> void:
	var slow := 1.0; if carrying >= 0: slow = clampf(1.1 - (things[carrying] as MillItem).mass / 40.0, 0.5, 1.0)
	if not holding.is_empty():
		var r: MillRope = ropes[holding[0]]; var over := r.strain() - MillRope.TAUT; if over > 0.0 and (stance() * Vector3(go.x, 0, go.y)).dot(r.pull(holding[1])) < 0.0: slow = 0.0
	_tells -= dt; var before := body.position; yaw = climb.step(go, settings.controls.down("hurry"), _hop, yaw, slow, dt, (things[carrying] as MillItem).get_rid() if carrying >= 0 else RID()); _hop = false
	if climb.landed > FALLS: _comes_down(climb.landed)
	elif climb.landed > 0.6: air.at("pad%d" % randi_range(1, 3), body.position, clampf(climb.landed * 0.12, 0.1, 0.6), 1.3, 8.0)
	_strayed()
	var moved := body.position.distance_to(before); _stride += moved; air.own("motion", clampf(moved / dt / 4.4, 0.0, 1.0) * 0.10, 1.35 + moved / dt * 0.10, dt)


func _carry(dt: float) -> void:
	var rub := 0.0; floats.lags = Vector3.ZERO; _reweigh()
	if _tow != null:
		var t: MillItem = things[carrying]; rub = clampf(Vector2(t.linear_velocity.x, t.linear_velocity.z).length() / 1.4, 0.0, 1.0)
		var to := tows_to(); var gap := to - t.to_global(_tow); _slack = Vector2(gap.x, gap.z).length()
		# With two at it, it is the ship that says where it goes.
		if follows() and net.both(carrying): t.freeze = true
		else:
			if t.freeze: t.loose()
			tow(t, _tow, to)
		_strain = _strain + dt if _slack > 1.7 else 0.0
		if _strain > 0.7: hud.tell("It caught on something. Your hands came off it.", "warn"); let_go()
	air.own("scrape", rub * 0.5, 0.75 + rub * 0.35, dt)
	if carrying < 0 or _tow != null: return
	var t: MillItem = things[carrying]; var far := clampf(0.62 + t.size * 0.95, 0.75, 1.9) + _far; var to := eye_at() + camera.basis * Vector3(0, -0.10 - t.size * 0.12 - arms.sag, -far); var middle := t.to_global(t.center_of_mass); var gap := to - middle; var quick := clampf(26.0 / (t.mass + 6.0), 0.5, 1.6)
	if follows() and net.both(carrying): t.freeze = true; return
	if t.freeze: t.loose()
	# On the line it hangs under you, and goes where you go.
	if floats.on >= 0.0: to = floats.rope.at(floats.on) - floats.rope.side(floats.on) * (0.35 + t.size); gap = to - middle
	# Out on the deck nothing weighs anything: what catches on an edge is lifted over that.
	elif floats.footed:
		_lift = move_toward(_lift, OVER_IT, dt * 2.4) if t.get_contact_count() > 0 and gap.slide(body.up_direction).length() > SNAGS else move_toward(_lift, 0.0, dt); to += body.up_direction * _lift; gap = to - middle
	else: _lift = 0.0
	var wants := stance() * _grip; var as_held: Variant = parasol.held(t); if as_held == null: as_held = sleeves.held(t, to)
	if as_held == null: as_held = lamps.held(t)
	if as_held != null: wants = (as_held as Transform3D).basis; to = (as_held as Transform3D).origin; gap = to - middle
	t.linear_velocity = (gap * 11.0 * quick).limit_length(9.0 * quick) + body.velocity * (1.0 if climb.pull < 0.05 or floats.on >= 0.0 else 0.6); var turn := (wants * t.basis.inverse()).orthonormalized().get_rotation_quaternion(); var a := turn.get_angle(); a = a - TAU if a > PI else a
	t.angular_velocity = turn.get_axis() * clampf(a * 7.0, -5.0, 5.0) if absf(a) > 0.01 else Vector3.ZERO; _strain = _strain + dt if gap.length() > 1.5 else 0.0
	floats.lags = gap; if _strain > (MillFloat.CLINGS if _burdened() or floats.on >= 0.0 or floats.at_loose(floats.middle()) else 0.45): let_go()


## Where the hands are that have hold of something heavy.
func tows_to() -> Vector3: return body.position + Basis(Vector3.UP, yaw) * Vector3(0, 0, -0.95) + Vector3(0, 0.72 + pitch * 0.35, 0)


## Draw a heavy thing by one place on it. That end is in the hands and comes up a little; the rest is on the floor, and stays there.
static func tow(t: MillItem, by: Vector3, to: Vector3) -> void:
	var held := t.to_global(by); var speed := t.linear_velocity + t.angular_velocity.cross(held - t.to_global(t.center_of_mass)); var pull := ((to - held) * 60.0 - speed * 11.0) * t.mass * 0.6
	t.sleeping = false; t.apply_force(Vector3(pull.x, 0, pull.z).limit_length(t.mass * 11.0) + Vector3(0, clampf(pull.y, -t.mass * 2.0, t.mass * 5.6), 0), held - t.global_position)


## A flame that ends in the air before what one means to cut. Said once for each time the key goes down.
var _short := 0.0
func _falls_short(dt: float) -> void:
	if _short < 0.0: return
	_short += dt; if _short < 0.7: return
	var p := camera.position; var ask := PhysicsRayQueryParameters3D.create(p, p - camera.basis.z * SEES, 3); ask.exclude = [body.get_rid()]; var hit := get_world_3d().direct_space_state.intersect_ray(ask)
	if not hit.is_empty(): _short = -1.0; hud.tell("Too far to reach.")


## One tool for all of it. Whatever the beam touches sparks and scorches; what is loose or
## broken comes apart, and what still works is left alone.
func _cut(dt: float) -> void:
	var asked := (settings.controls.down("cut") and not (_drag_look and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT))); var click: Variant = settings.controls.down("hands") and _pressed >= 0.0 and look.get("what", "") == "piece" and not (look.wreck == MillSleds.RUNS and run.rides())
	_cutting = false; hud.progress = -1.0; if not asked: _short = 0.0
	asked = asked and not sighting and not dream.lying()
	if asked and not sim.armed and sim.bite().is_empty() and carrying < 0 and _refused != -2: _refused = -2; hud.tell("Your cutter is gone. The ship could make another.", "warn"); arms.gesture("refuse")
	var boring := false
	if (asked or click) and (sim.armed or not sim.bite().is_empty()) and carrying < 0 and holding.is_empty() and hud.list.is_empty():
		var p := camera.position; var ask := PhysicsRayQueryParameters3D.create(p, p - camera.basis.z * (REACH + 0.5), 3); ask.exclude = [body.get_rid()]; var hit := get_world_3d().direct_space_state.intersect_ray(ask)
		if not hit.is_empty() and sim.armed: _cutting = true; _bite(hit, dt)
		if hit.is_empty() and asked and sim.armed: arms.burn(p - camera.basis.z); _falls_short(dt)
		else: arms.cut(_cutting, hit.get("position", Vector3.ZERO), hit.get("normal", Vector3.ZERO))
		arms.bore(boring, hit.get("position", Vector3.ZERO))
	else: arms.cut(false, Vector3.ZERO); arms.bore(false, Vector3.ZERO); _refused = -1 if not asked else _refused; sim.rest_saw()


func _bite(hit: Dictionary, dt: float) -> void:
	var on: Node = hit.collider; cuts = ["ship", 0, hit.position, 0]
	if on is MillLength:
		cuts = ["steel", on.id, hit.position, 0]; if follows(): sim.mark(on.id, on.to_local(hit.position), dt)
		else: yard.cut(on, hit.position, dt)
		return
	if on is MillItem:
		var why := sim.uncuttable(on.id)
		if why != "":
			if _refused != on.id: _refused = on.id; hud.tell(why, "warn")
			return
		shards.heat(on as MillItem, hit.position, dt, sim.takes(on.id)); cuts = ["thing", on.id, hit.position, 0]; if follows(): return
		if (on as MillItem).freeze and not (sim.items[on.id].where as String).begins_with("grate:"): (on as MillItem).loose()
		(on as MillItem).sleeping = false
		if sim.apart(on.id, dt): pass
	elif on.has_meta("wreck"):
		cuts = ["piece", MillMap.WRECKS.keys().find(on.get_meta("wreck")), hit.position, on.get_meta("piece")]; if follows(): return
		if sim.cut(on.get_meta("wreck"), on.get_meta("piece"), dt): _part(on.get_meta("wreck"), on.get_meta("piece"))
	elif on.has_meta("leaf"):
		cuts = ["leaf", 0, hit.position, 0]; if not follows(): sim.home.saw(sim, dt)
	elif on.has_meta("jaw") or on.has_meta("bent"):
		var jaw := on.has_meta("jaw"); var k: int = on.get_meta("jaw" if jaw else "bent"); cuts = ["jaw" if jaw else "bent", k, hit.position, 0]; if follows(): return
		if jaw: sim.pot.saw(sim, k, dt)
		else: sim.pot.shear(sim, k, dt)
	elif on.has_meta("hoar"):
		cuts = ["hoar", on.get_meta("hoar"), hit.position, 0]; if not follows(): sim.kettle.chip(on.get_meta("hoar"), dt)
	elif on.has_meta("skin"):
		cuts = ["skin", 0, hit.position, 0]; if not follows(): sim.parasol.slit(sim, hit.position, dt)
	elif on.has_meta("floe"):
		var n := MillFloe.at((hit.position as Vector3) - (hit.normal as Vector3) * 0.12 - MillKettle.AT); if n < 0: return
		cuts = ["floe", n, hit.position, 0]; if not follows(): kettle.long_way.hew(n, hit.normal, dt)
	else: arms.scorch(hit.position, hit.normal); if on.has_meta(MillFortyRoom.CUT): forty.cut()


func _part(w: String, k: int) -> void:
	var at := view.cut_away(w, k); _stir(at.origin, 1.4); var id := sim.add(MillMap.CAR[k][0], at.origin); sim.items[id].turn = at.basis.get_rotation_quaternion(); _embody(id); var t: MillItem = things[id]; t.linear_velocity = Vector3(randf_range(-0.6, 0.6), 0.6, randf_range(-0.6, 0.6)); air.at("strike", at.origin, 0.9, 0.8, 16.0); air.at("clank%d" % randi_range(1, 3), at.origin, 0.6, 0.7, 20.0); air.tremor = maxf(air.tremor, 0.2)
	if MillMap.CLAMPS.has(k) and view.cars[w][MillMap.CLAMPS[k]] != null: _part(w, MillMap.CLAMPS[k])


## What falls out of a thing cut up. It lies for a moment, and then the magnets in the droid's back have it.
const DRAWN := 7.7
func _bits(dt: float) -> void:
	for b in _billets:
		b.wait -= dt
		if b.node == null and b.wait <= 0.0:
			var r := RigidBody3D.new(); var m := view.hall.put({"metal": "Billet", "copper": "BilletCopper", "chips": "BilletChip", "resin": "BilletResin"}[b.what], Vector3.ZERO, 0, true); m.reparent(r, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = m.mesh.get_aabb().size; c.shape = s; r.add_child(c); r.collision_layer = 8; r.collision_mask = 1 | 8; r.mass = 1.5; add_child(r); r.position = b.at + Vector3(randf_range(-0.3, 0.3), 0, 0); r.rotation = Vector3(randf(), randf(), randf()) * TAU; r.linear_velocity = Vector3(randf_range(-0.8, 0.8), 1.2, randf_range(-0.8, 0.8)); b.node = r; b.left = 9.0; air.at("bump%d" % randi_range(1, 3), r.position, 0.4, 1.6, 9.0)
		elif b.node != null:
			b.left -= dt; var bit := b.node as RigidBody3D; var to := camera.position + Vector3(0, -0.55, 0) - bit.position
			if b.left < DRAWN and to.length() < 7.0:
				bit.collision_mask = 0; bit.gravity_scale = 0.0; bit.linear_velocity = to.normalized() * minf((DRAWN - b.left) * 9.0, 8.0)
				if to.length() < 0.45: b.done = true; bit.queue_free(); air.at("clank3", camera.position, 0.22, 2.1, 5.0); continue
			if b.left < 0.6: for m in (b.node as Node).get_children(): if m is MeshInstance3D: m.scale = Vector3.ONE * maxf(0.02, b.left / 0.6)
			if b.left <= 0.0: (b.node as Node).queue_free(); b.done = true
	_billets = _billets.filter(func(b: Dictionary) -> bool: return not b.has("done"))


func _process(dt: float) -> void:
	if not ready_to_play: return
	dt = minf(dt, 0.1); _clock += dt; if net != null: net.listen(dt)
	if not ready_to_play: return
	_see(dt); _news(); if net != null: net.settle(dt)
	view.propped = view._crew_open > 0.0 and (ropes.values().any(func(r: MillRope) -> bool: return Array(r.at).any(func(q: Vector3) -> bool: return MillView.between(q, 0.1))) or things.values().any(func(t: MillItem) -> bool: return t.visible and MillView.between(t.position, t.size * 0.4)))
	view.follow(sim, camera.position, dt, folk().slice(1).map(func(f: Dictionary) -> Vector3: return f.at))
	for h: Array in view.heard: air.at(h[0], h[1], h[2], h[3], h[4])
	view.heard.clear(); yard.show_as(dt); cabin.show_as(dt); dread.show_as(dt); trail.show_as(dt); rock.show_as(dt); boats.show_as(dt); porch.show_as(dt); plot.show_as(dt); dray.show_as(dt); deep.show_as(dt); gallery.show_as(dt); yards.show_as(dt); kettle.show_as(dt); parasol.show_as(dt); sleeves.show_as(dt); gate.show_as(dt); forty.show_as(dt); caster.show_as(dt); tom.show_as(dt); hull.show_as(dt); lee.show_as(dt); arch.show_as(dt); nurse.show_as(dt); line.show_as(dt); feed.show_as(dt); run.show_as(dt); vigil.show_as(dt); dream.show_as(dt); panes.show_as(dt); seen.show_as(dt); Air.settle(camera.position); for b in view.bays: b.show_as(sim, things, dt)
	for id: int in things: var t: MillItem = things[id]; if t.wheel != null: t.wheel.rotation.z += sim.items[id].fuel * 38.0 * dt
	air.follow(sim, camera.position, view.bays, hauler.position, hauler.moves, dt); air.own("cutting", 0.35 if _cutting else 0.0, 1.0, dt); air.own("grind", 0.5 if arms.boring() else 0.0, 1.5, dt); air.outside(1.0 if rock.outside(camera.position) else porch.thin(camera.position), dt)
	for c: int in ropes:
		var k: Dictionary = sim.cables[c]; var r: MillRope = ropes[c]
		if k.kind == "phase": var on: Variant = sim.on.drive and sim.live("drive") and k.ends[1].machine != ""; r.show_flow(sim.live("drive"), 5.0 if on else 0.0, 0.0, dt)
		else: var id: String = k.ends[0].machine if k.ends[0].machine != "" else k.ends[1].machine; r.show_flow(id != "" and sim.live(id), sim.flow.get(c, 0.0), sim.load_of(id) if id != "" else 0.0, dt, sim.heat(c))
	if playing: look = _see_what() if hud.list.is_empty() and not sighting and not first_sight.on() and not dream.lying() and not sleeves.inside() else {}
	_reach(dt); _write(dt)
	if playing:
		_saved += dt
		if _saved > 20.0: _saved = 0.0; save()
		if not sandbox: _tune.watch(dt, get_viewport(), settings, func() -> void: _apply(); hud.tell("Graphics set to %s for this machine. Change it in the menu." % Settings.QUALITY[settings.quality].to_lower()))


func _see(dt: float) -> void:
	var smooth := _was_at.lerp(body.position, Engine.get_physics_interpolation_fraction()); var pace := Vector2(body.velocity.x, body.velocity.z).length(); var shake := air.tremor * air.tremor * 0.03 + absf(sim.spin) * 0.0006 * float(body.position.z < 60.0)
	if first_sight.on(): first_sight.show_as(dt); if first_sight.on(): _eye = INF; _stance = Basis(Vector3.UP, yaw); _open_eyes(dt); return
	if sleeves.inside(): camera.transform = sleeves.eye(); _eye = INF; _open_eyes(dt); return
	if sighting: camera.transform = feed.sees(); camera.position += Vector3(sin(sim.time * 41.0), sin(sim.time * 37.1), sin(sim.time * 29.3)) * (0.004 if sim.intake.cutting(sim) else 0.0); _open_eyes(dt); return
	arms.visible = not dream.lying()
	if dream.lying(): camera.transform = Transform3D(Basis.from_euler(Vector3(pitch, yaw, 0)), dream.eye()); _stance = Basis(Vector3.UP, yaw); _eye = INF; _open_eyes(dt); return
	if climbing(): _peer(smooth, shake, dt); _open_eyes(dt); return
	# Steps and lips are taken by the legs: the eye rises over them instead of jumping.
	var hangs := floats.on >= 0.0 or floats.loose(); _hung = lerpf(_hung, float(hangs), 1.0 - exp(-dt * 1.5)); _eye = smooth.y if absf(_eye - smooth.y) > 0.9 or hangs else lerpf(_eye, smooth.y, 1.0 - exp(-dt * (14.0 if body.is_on_floor() else 26.0))); var walked := lerpf(_stride_was, _stride, Engine.get_physics_interpolation_fraction()); _nod = lerpf(_nod, minf(pace, 3.6) * float(body.is_on_floor()), 1.0 - exp(-dt * 6.0))
	camera.position = Vector3(smooth.x, _eye + EYE + sin(walked * 5.2) * 0.0055 * _nod, smooth.z) + Vector3(sin(sim.time * 41.0) + sin(sim.time * 29.3), sin(sim.time * 37.1) + sin(sim.time * 23.9), 0) * 0.5 * shake; camera.rotation = Vector3(pitch, yaw, sin(walked * 2.6) * 0.0016 * _nod)
	if _hung > 0.004: camera.basis *= Basis(Vector3.BACK, sin(_clock * 0.43) * 0.022 * _hung) * Basis(Vector3.RIGHT, sin(_clock * 0.31) * 0.012 * _hung)
	# On plates that tip which way is down, the eye takes the floor to be a slope.
	_tip = _tip.lerp(_tipping(), 1.0 - exp(-dt * 3.0)); if _tip.length() > 0.004: camera.basis = Basis(Vector3.UP.cross(-_tip).normalized(), _tip.length() * 0.10) * camera.basis
	_jolt *= exp(-dt * 5.0); _gives = lerpf(_gives, _jolt * 0.24, 1.0 - exp(-dt * 24.0)); camera.position.y -= _gives
	_stance = Basis(Vector3.UP, yaw); _rolled(smooth); _open_eyes(dt)
	if loll != 0.0: loll = move_toward(loll * exp(-dt * 1.5), 0.0, dt * 0.05); camera.basis *= Basis(Vector3.BACK, loll)


## Turned along with what one is on the way to, head and all.
func _rolled(about: Vector3) -> void:
	if floats.over.on == MillOver.NOT: return
	var b := floats.over.turned(sim.turn); camera.position = about + b * (camera.position - about); camera.basis = b * camera.basis; _stance = b * _stance


## Through S-6's own eyes, low and close to whatever it is on.
func _peer(smooth: Vector3, shake: float, dt: float) -> void:
	var stands := climb.seen(dt) * Basis(Vector3.UP, yaw); _stance = climb.levelled() * Basis(Vector3.UP, yaw); var pace := body.velocity.length(); _eye = INF
	camera.position = smooth + _stance * (MillClimb.EYE + Vector3(0, sin(_stride * 9.0) * 0.004 * minf(pace, 2.0), 0)) + Vector3(sin(sim.time * 41.0), sin(sim.time * 37.1), 0) * shake; camera.position = climb.clear_eye(smooth, camera.position, dt); camera.basis = _stance * Basis(Vector3.RIGHT, pitch); _rolled(smooth)
	for n in climb.show_as(smooth, stands, pace, dt): air.at("pad%d" % randi_range(1, 3), body.position, 0.05, 1.9, 3.0)


## What gets past the edge of the lamp's own beam: hardly anything, and from no edge at all.
func _spill() -> void:
	var s := SpotLight3D.new(); s.spot_angle = 80; s.spot_angle_attenuation = 0.3; s.spot_range = 11; s.spot_attenuation = 1.0; s.light_color = lamp.light_color; s.light_energy = 0.16; s.light_specular = 0.0; s.light_volumetric_fog_energy = 0.0; s.light_cull_mask = lamp.light_cull_mask; lamp.add_child(s)


## What comes back off whatever the lamp falls on. In a shut room where nothing burns that is all there is to see the rest of the room by, and
## no light worked out beforehand can know of it. The patch it comes from is as wide as the wall is far, so it is put half way there: nearer the
## wall it would burn a spot of its own.
const ECHO := 0.13
const ECHO_REACH := 10.0
var _echo := OmniLight3D.new()
var _echo_far := 2.0

## Whether the sun is on a place: asked of what is solid.
func _sun_at(p: Vector3) -> bool:
	if parasol.here(): return sim.parasol.glare.falls(p - parasol.position) > 0.5
	return _bare > 0.0 and get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + sun.global_basis.z * 400.0, 1, rock.unseen + [body.get_rid()])).is_empty()


## Whether it is on what a lamp is pointed at.
func _sun_where(l: SpotLight3D) -> bool:
	if not parasol.here() and _bare == 0.0: return false
	var p := l.global_position; var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, p - l.global_basis.z.normalized() * LAMP_LOOKS, 1, [body.get_rid()]))
	return not hit.is_empty() and _sun_at(hit.position + hit.normal * 0.06)


## How much of the other's lamp is left to see, by the same rule as one's own.
func left_of(l: SpotLight3D) -> float:
	return lerpf(1.0, lerpf(1.0, LAMP_IN_SUN, float(_sun_at(l.global_position))) * lerpf(1.0, LAMP_ON_SUN, float(_sun_where(l))), lee.lets)


## Whether it is on whoever looks, and on what the lamp is pointed at: asked a few times a second.
func _feels_sun(dt: float) -> void:
	var glare := 1.0 if _crew < 0.5 else Commons.GLARE * float(Commons.sun_seen(camera.global_position - view.crew.position)); if glare != _glare: _glare = glare; (world.environment.sky.sky_material as ShaderMaterial).set_shader_parameter("glare", glare)
	_asks -= dt
	if _asks <= 0.0:
		_asks = 0.2; _in_sun = _sun_at(camera.global_position); _falls_there = _sun_where(lamp)
	_on_sun = move_toward(_on_sun, float(_falls_there) * lee.lets, dt * 1.5)
	_sunned = move_toward(_sunned, float(_in_sun) * lee.lets, dt * 1.5)


func _echoes(dt: float) -> void:
	if not _echo.is_inside_tree(): _echo.omni_range = ECHO_REACH; _echo.omni_attenuation = 0.7; _echo.light_specular = 0.0; _echo.light_volumetric_fog_energy = 0.0; _echo.light_cull_mask = lamp.light_cull_mask; _echo.top_level = true; add_child(_echo)
	var shut := lamp.visible and (kettle.here() or MillTender.aboard(camera.position) and not sim.tender.alive(sim)); _echo.visible = shut
	if not shut: return
	var p := lamp.global_position; var way := -lamp.global_basis.z; var ask := PhysicsRayQueryParameters3D.create(p, p + way * ECHO_REACH, 1); ask.exclude = [body.get_rid()]; var hit := get_world_3d().direct_space_state.intersect_ray(ask)
	var far := p.distance_to(hit.position) if not hit.is_empty() else ECHO_REACH; _echo_far = lerpf(_echo_far, far, 1.0 - exp(-dt * 8.0)); _echo.global_position = p + way * _echo_far * 0.5
	_echo.light_color = lamp.light_color; _echo.light_energy = lamp.light_energy * ECHO * _held_down / maxf(_turned_down, 0.01)


## How far the lamp turns itself down, by how far off each thing is that it looks at.
static func eased(fars: Array[float], thin := LAMP_NEAR) -> float:
	var lit := 0.0
	for k in fars.size(): lit += maxf(pow(LAMP_NEAR / maxf(fars[k], 0.05 if k == 0 else LAMP_BESIDE), LAMP_SHUTS), 1.0) / fars.size()
	return maxf(1.0 / maxf(lit, LAMP_MINDS * pow(LAMP_NEAR / maxf(thin, LAMP_FEELS), LAMP_SHUTS)), LAMP_LEAST)


func _ahead() -> Array[float]:
	var fars: Array[float] = []; var p := lamp.global_position; var b := lamp.global_basis.orthonormalized(); var space := get_world_3d().direct_space_state
	for aside: Vector2 in [Vector2.ZERO, Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN, Vector2.LEFT * LAMP_HANDS, Vector2.RIGHT * LAMP_HANDS]:
		var ask := PhysicsRayQueryParameters3D.create(p, p + b * Vector3(aside.x * LAMP_ASIDE, aside.y * LAMP_ASIDE, -1.0).normalized() * LAMP_NEAR, 1 | 4 | MillSolid.SEEN); ask.exclude = [body.get_rid()]
		var hit := space.intersect_ray(ask); fars.append(LAMP_NEAR if hit.is_empty() else p.distance_to(hit.position))
	return fars


## How far off the nearest thing is that lies in the middle of the beam, however thin it is.
func _feels_ahead() -> float:
	if _feeler == null: _feeler = PhysicsShapeQueryParameters3D.new(); var s := SphereShape3D.new(); s.radius = LAMP_FEELS; _feeler.shape = s; _feeler.collision_mask = 1; _feeler.exclude = [body.get_rid()]
	_feeler.transform.origin = lamp.global_position; _feeler.motion = -lamp.global_basis.z.normalized() * LAMP_NEAR; return get_world_3d().direct_space_state.cast_motion(_feeler)[0] * LAMP_NEAR + LAMP_FEELS


func _open_eyes(dt: float) -> void:
	# Eyes open to the dark, and close again when the lamps come up.
	var share := 1.0
	if climbing(): share = LAMP_CLIMBS
	elif carrying >= 0 and (things[carrying] as MillItem).size > LAMP_BIG: share = LAMP_CARRIES
	_held_down = move_toward(_held_down, share, dt * 5.0)
	if lamp.visible: share = minf(share, eased(_ahead(), _feels_ahead()))
	_turned_down = lerpf(_turned_down, share, 1.0 - exp(-dt * 7.0))
	var e := world.environment; _lit = move_toward(_lit, 1.0 if sim.working("hall") else 0.0, dt * 0.25); _crew = move_toward(_crew, 1.0 if camera.position.z > 104.0 and MillPorch.aboard(camera.position) else 0.0, dt * 0.7); e.ambient_light_energy = lerpf(lerpf(0.13, 0.10, _lit), 0.05, _crew); e.tonemap_exposure = lerpf(lerpf(1.52, 1.10, _lit), lerpf(0.95, Commons.EYES, smoothstep(-4.0, -1.0, camera.position.y)), _crew) * eye.gives(_lit, _crew * smoothstep(-4.0, -1.0, camera.position.y) * float(sim.working("commons"))); eye.show_as("lance" if sighting else sim.shape, dt); e.volumetric_fog_density = lerpf(lerpf(0.0042, 0.0026, _lit), 0.0018, _crew); lamp.light_energy = lerpf(LAMP, LAMP_BY_DAY, maxf(_lit, _crew * float(sim.working("commons")))) * _turned_down
	var inside := MillHall.INSIDE.has_point(camera.position)
	if inside != (sun.directional_shadow_max_distance < 110.0): Hall.reach(sun, inside)
	_indoors = move_toward(_indoors, 1.0 if inside else 0.0, dt * 0.8); sun.light_energy = lerpf(Hall.SUNLIGHT, lerpf(MillHall.SUN_DARK, MillHall.SUN_LIT, _lit), _indoors) * lerpf(1.0, Commons.GLASS, _crew) * lee.lets * yards.sunny(); sun.light_volumetric_fog_energy = Hall.SUN_IN_DUST * Hall.SUNLIGHT / sun.light_energy
	# Out there it is hard black and hard light: nothing hangs in it.
	_bare = move_toward(_bare, 1.0 if rock.outside(camera.position) else 0.0, dt * 1.2); e.volumetric_fog_density *= lerpf(1.0, 0.12 * (1.0 - smoothstep(28.0, 40.0, camera.position.x)), _bare); e.volumetric_fog_enabled = e.volumetric_fog_density > 1.0e-6; e.ambient_light_energy = lerpf(e.ambient_light_energy, 0.20, _bare); lamp.light_energy *= lerpf(1.0, lerpf(1.25, LAMP_IN_SUN, _sunned) * lerpf(1.0, LAMP_ON_SUN, _on_sun), _bare) * float(not sighting); _echoes(dt)
	eye.balances(_lit * (1.0 - _crew) * _indoors, _bare); _feels_sun(dt)
	# Behind the welded door the air has gone round through a filter for a hundred years, and there is next to nothing in it.
	_clean = move_toward(_clean, 1.0 if MillFortyRoom.within(camera.position) else 0.0, dt * 0.8); e.volumetric_fog_density *= lerpf(1.0, CLEAN, _clean)
	if sim.flags.has("commons") and not sim.flags.has("shoot") and camera.position.distance_to(view.shoot.global_position) < 4.5 and (view.shoot.global_position - camera.position).normalized().dot(-camera.basis.z) > 0.9: sim.flags.shoot = true; _title("Somebody has been watering it.", 6.0); air.at("ping", view.shoot.global_position, 0.5, 0.6)


## The door has answered. The dark, the ship's name, and then it is all yours again.
func _the_end() -> void: shut_eyes(7.0); _title("HARROW\nSomebody is awake.", 7.0)


const _WORN := {"PartDrill": "ROCK DRILL\n%s bores through stone.", "PartSounder": "ROCK SOUNDER\n%s to listen.", "PartCoat": "BRIGHT COAT\nIt keeps in what warmth you make."}
## Show what is worn.
func _dress() -> void: arms.wear(sim.worn); climb.coat(MillMap.COAT in sim.worn)


func _title(text: String, seconds: float) -> void: hud.title = text; _title_left = seconds


## A wheel as whoever winds it has it: the rim square on to them, and how many turns it has been wound.
func wheel(k: int) -> Array: return [porch.rim(k), dray.turns() if k == MillTender.WHEEL else (yards.pour.round_of() if k == MillPour.WHEEL else kettle.round_of(k) if k >= MillKettleRoom.FIRST else gallery.round_of(k) if k >= MillFire.FIRST else deep.round_of(k) if k > MillTender.WHEEL else porch.round_of(k))]


func _reach(dt: float) -> void:
	var left := Vector3.INF; var right := Vector3.INF; var into := camera.global_transform.affine_inverse()
	if carrying >= 0: var t: MillItem = things[carrying]; var at := into * t.global_transform.origin; var w := clampf(t.size * 0.62, 0.05, 0.42); left = at + Vector3(-w, -0.02, w * 0.4 + 0.05); right = at + Vector3(w, -0.02, w * 0.4 + 0.05)
	elif not holding.is_empty(): right = Vector3(0.20, -0.19, -0.42)
	elif _cutting: right = Vector3(0.24, -0.24, -0.55)
	elif grasp >= 0: var bar := into * view.windows.bar_at(grasp); left = bar + Vector3(-0.09, 0.03, 0.05); right = bar + Vector3(0.09, 0.03, 0.05)
	arms.round = winding >= 0 and carrying < 0 and holding.is_empty() and not _cutting
	if arms.round: var on := wheel(winding); arms.rim = on[0]; arms.turned = on[1]
	arms.given = nurse.palm() if sim.parasol.nurse.has(sim.acting) and floats.on < 0.0 else Vector3.INF
	if floats.on >= 0.0 and winding < 0: var on := floats.hands(); left = into * on[0]; right = into * on[1]
	var held: Node3D = things[carrying] if carrying >= 0 and floats.on < 0.0 else ((ropes[holding[0]] as MillRope).plugs[holding[1]] if not holding.is_empty() else null)
	sim.story.lamp = vigil.lit(); arms.hushed = sim.story.may_come(sim) and body.position.z > MillView.CREW
	arms.by = _tow if _tow != null else Vector3.INF; arms.sunned(maxf(_sunned * _bare, _crew * 0.5 * float(_glare > 0.0 and _crew >= 0.5)))
	arms.follow(left, right, clampf(Vector2(body.velocity.x, body.velocity.z).length() / 5.0, 0, 1), dt, held)


# --- telling ----------------------------------------------------------------------------------

func _news() -> void:
	for e in sim.events:
		if net != null: net.heard(e)
		if e.what in MillWire.OWN and e.get("by", 0) != sim.acting: continue
		var at := camera.position; var m: String = e.get("machine", ""); if MillMap.MACHINES.has(m): at = MillMap.MACHINES[m].at + Vector3(0, 1, 0)
		match e.what:
			"plug": air.at("plugin", at, 0.8); _seat(e.cable)
			"unplug": air.at("click", at, 0.8, 0.6); _seat(e.cable)
			"fit": air.at("grab", at, 0.8, 0.7)
			"lever": air.at("breaker", at, 0.6, 1.1)
			"valve": air.at("valve", at, 0.7)
			"print": air.at("servo", at, 0.6, 0.8)
			"casts": air.at("breaker", at, 0.7, 0.7)
			"lifts": air.at("servo", MillHeart.PLATE, 0.8, 0.5, 18.0)
			"sinks_in": air.at("clank2", MillHeart.AT, 0.9, 0.5, 24.0); if e.has("item"): _forget(e.item)
			"poured": _embody(e.item); caster.poured(); hud.tell("%s cast. It lies in the bed." % sim.called(e.item), "good"); air.at("strike", MillHeart.BED, 0.8, 0.5, 26.0)
			"melted": air.at("good", MillHeart.AT, 0.5, 0.6, 18.0)
			"printed": _embody(e.item); hud.tell("%s ready in the printer." % sim.called(e.item), "good"); air.at("good", at, 0.5)
			"ground":
				hud.store_shown = 9.0; var said: Array[String] = []
				for x: String in e.got:
					said.append("%d %s" % [e.got[x], x])
				hud.tell("The ship takes back " + ", ".join(said) + ".")
			"apart":
				var was: MillItem = things.get(e.item); var here: Vector3 = was.to_global(was.center_of_mass) if was != null else camera.position
				if was != null: shards.burst(was)
				_forget(e.item); air.at("clank%d" % randi_range(1, 3), here, 0.8, 0.8, 18.0); air.at("strike", here, 0.6, 1.2, 14.0)
				for n: int in e.made: 
					if not follows(): sim.items[n].at = here + ((sim.items[n].at as Vector3) - (sim.items[e.item].at as Vector3)) + Vector3(0, -0.3, 0)
					_embody(n)
				for x: String in e.got: hud.store_shown = 6.0; for k in int(e.got[x]): _billets.append({"what": x, "wait": k * 0.08, "node": null, "at": here})
			"sawn": yard.parted(e.item, e.made, e.at)
			"burst": yard.burst(e.at, e.way)
			"bang": _bang(e.at)
			"joined":
				for n: int in e.from: _forget(n)
				_embody(e.item)
			"sprung": if not follows() and things.has(e.item): (things[e.item] as MillItem).linear_velocity += (e.way as Vector3) * MillPick.SPRINGS
			"gave": air.at("strike", e.at, 1.0, 0.7, 22.0); air.at("bump%d" % randi_range(1, 3), e.at, 0.9, 0.6, 22.0); air.tremor = maxf(air.tremor, 0.3); view.smoulder(e.at)
			"ore": for n: int in e.made: _embody(n); var lump: MillItem = things[n]; lump.linear_velocity = Vector3(randf_range(-0.7, 0.7), 0.9, randf_range(-0.7, 0.7)); lump.angular_velocity = Vector3(randf(), randf(), randf()) * 3.0
			"wore": _forget(e.item); _dress(); arms.gesture("shake"); air.at("plugin", camera.position, 0.9, 0.7); var worn: String = _WORN[e.kind]; _title(worn % settings.controls.named("cut" if e.kind == "PartDrill" else "listen") if "%s" in worn else worn, 5.0)
			"chilled", "settled", "stopped", "filled": run.heard(e)
			"melt": air.at("steam", at, 0.7, 1.2, 12.0)
			"berthed": rock.arrived(); come_upon(); air.tremor = maxf(air.tremor, 0.3); air.at("thump", camera.position, 0.7, 0.45, 60.0)
			"port": air.at("thump", MillRock.PORT_AT, 1.0, 0.7, 40.0); air.tremor = maxf(air.tremor, 0.3)
			"became": _become(e.shape)
			"learned": _title("%s\nThe ship knows its shape now." % ("CLIMBER" if e.kind == "Husk" else (MillMap.ITEMS[e.kind][0] as String).to_upper()), 6.0); air.at("good", MillMap.MACHINES.printer.at, 0.8, 0.7, 40.0)
			"disarmed": arms.lose(true); climb.lit_torch(false); air.at("strike", camera.position, 1.0, 0.8, 8.0)
			"rearmed": _forget(e.item); arms.lose(false); climb.lit_torch(true); arms.gesture("shake"); air.at("plugin", camera.position, 0.9, 0.8); hud.tell("Whole again.", "good")
			"stirs": air.at("servo", hauler.position, 1.0, 0.32, 60.0); air.at("groan2", hauler.position, 0.7, 1.3, 40.0); hud.tell("H-4 stirs.", "good")
			"slipped": air.at("breaker", at, 0.9, 0.7, 24.0); hud.tell(yard.slipped(), "warn"); yard.sifts()
			"trip": hud.tell("The cell cannot carry that. It asks for %.0f kW and there are 2." % e.asked if e.has("cell") else "Breaker open. %.0f kW asked, %.0f kW given. Turn something off or add a canister, then reset the pilot." % [e.asked, e.had], "warn"); air.at("breaker", at, 1.0, 0.7, 40.0)
			"groan": air.at("groan%d" % randi_range(1, 4), at, 1.0, 0.8, 30.0); air.tremor = maxf(air.tremor, 0.25); if not sim.flags.has("told_groan"): sim.flags.told_groan = true; hud.tell("Too much is asked of it. Something will let go.", "warn")
			"shed": air.at("breaker", at, 1.0, 0.65, 40.0); air.at("thump", at, 0.6, 0.8, 30.0); hud.tell("%s let go. %.0f kW asked, %.0f given." % [MillMap.MACHINES[m].name, e.asked, e.had], "warn")
			"ail": air.at("spark" if e.has("cable") else "servo", _where(e), 0.5, 0.6, 14.0)
			"hot": air.at("spark", _where(e), 0.7, 0.8, 16.0); view.smoulder(_where(e))
			"eased": air.at("steam", _where(e), 0.35, 1.4, 9.0)
			"dock": air.at("plugin", at, 1.0, 0.6)
			"drawn": air.at("plugin", at, 1.0, 0.45, 14.0); air.at("breaker", at, 0.8, 0.5, 16.0); air.tremor = maxf(air.tremor, 0.12)
			"hatch": air.at("clank2", MillLock.grip(MillTender.WHEEL), 0.7, 0.6, 14.0)
			"down": air.at("clank2", MillDeep.WAY, 0.9, 0.5, 20.0); air.tremor = maxf(air.tremor, 0.15)
			"drawn_stop": air.at("breaker", MillWheels.PITS[e.which], 0.9, 0.45, 20.0); air.at("thump", MillWheels.PITS[e.which], 0.8, 0.5, 20.0); air.tremor = maxf(air.tremor, 0.2)
			"brim": if not sim.sleep.asleep: hud.tell(MillSleep.BRIM, "good")
			"sank": hud.tell("Nothing floats the wheels now. They are down on their stops, and slowing.", "warn"); air.at("groan2", MillWheels.AT, 1.0, 0.5, 60.0); air.tremor = maxf(air.tremor, 0.3)
			"rolls": air.at("door", MillGallery.WAY, 1.0, 0.45, 40.0); air.at("groan1", MillGallery.WAY, 0.8, 0.6, 40.0); air.tremor = maxf(air.tremor, 0.15)
			"covered": air.at("clank2", MillFire.hoop(MillGallery.OPENED) + MillGallery.LID, 1.0, 0.5, 24.0); air.at("thump", MillFire.hoop(MillGallery.OPENED), 0.8, 0.6, 24.0)
			"vented": air.at("steam", MillLock.grip(MillFire.FIRST + 1), 1.0, 0.5, 40.0); air.tremor = maxf(air.tremor, 0.15)
			"empty": if MillFire.within(camera.position): hud.tell("The vessel is as empty as the dark is.", "good")
			"cold": if not sim.sleep.asleep: hud.tell("Every hoop is cold.", "good")
			"link": air.at("breaker", MillFire.grip(e.which), 0.9, 0.6 if e.out else 0.8, 16.0); air.at("clank2", MillFire.grip(e.which), 0.5, 0.8)
			"struck": gallery.struck(); air.at("breaker", MillMap.MACHINES.strike.at + Vector3(0, 1, 0), 1.0, 0.4, 60.0); air.at("charge", MillFire.AT + Vector3(0, 3, 0), 1.0, 0.35, 90.0); air.at("bank", MillFire.AT + Vector3(0, 3, 0), 1.0, 0.4, 90.0); air.tremor = 1.0; get_tree().create_timer(MillGallery.CATCHES).timeout.connect(func() -> void: if sim.fire.lit: _title("THE LONG FIRE IS LIT", 7.0); air.at("thump", camera.position, 1.0, 0.4, 60.0))
			"course": hud.tell("Bound for %s." % MillVoyage.NAMES[sim.voyage.bound] if sim.voyage.bound != sim.voyage.here else "She stays where she is."); air.at("click", MillMap.place("strike", Vector3(0, 1.1, 0.3)), 0.5, 0.7)
			"sails": leave_behind(); rock.sails(); boats.look(); air.tremor = 0.8; air.at("breaker", MillLock.grip(MillVoyage.WHEEL), 1.0, 0.35, 60.0); air.at("groan2", camera.position, 0.8, 0.35, 90.0); hud.tell("She is moving. Nobody could feel it yet.", "good")
			"arrived": come_upon(); boats.look(); air.tremor = maxf(air.tremor, 0.2); get_tree().create_timer(4.5).timeout.connect(func() -> void: _title(MillVoyage.NAMES[sim.voyage.here].to_upper(), 6.0))
			"died": hud.tell("The fire is out. The hoops were too warm to hold it.", "warn"); air.at("groan2", MillFire.AT, 1.0, 0.4, 90.0)
			"jaw": air.at("strike", MillTurn.STILL + MillPour._jaw_at(e.which), 1.0, 0.6, 30.0); air.tremor = maxf(air.tremor, 0.2)
			"bar": air.at("strike", MillTurn.STILL + Vector3(3.0, MillPot.BENT[e.which], 0), 1.0, 0.7, 30.0); air.at("clank2", MillTurn.STILL + Vector3(2.4, MillPot.BENT[e.which] - 4.0, 0), 0.8, 0.6, 30.0)
			"hung": air.at("clank2", MillPour.hook_at(sim.pot), 0.9, 0.7 if e.on else 0.9, 24.0)
			"winch": air.at("breaker", look.get("where", MillTurn.STILL + Vector3(0, MillPour.FLOOR, -9.0)), 0.6, 0.8, 20.0)
			"snags": air.at("groan2", sim.pot.at(), 1.0, 0.7, 90.0); air.at("bump1", sim.pot.at(), 1.0, 0.5, 90.0); air.tremor = maxf(air.tremor, 0.3); hud.tell(sim.pot.stuck, "warn")
			"slips": air.at("groan1", sim.pot.at(), 1.0, 0.6, 60.0)
			"landed": air.at("thump", sim.pot.at(), 1.0, 0.35, 90.0); air.at("bump2", sim.pot.at(), 1.0, 0.4, 90.0); air.tremor = maxf(air.tremor, 0.8)
			"latched", "froze", "freed": kettle.hears(e.what, e.which)
			"tap": air.at("clank2", MillAftRoom.grip(e.which), 0.5, 0.7, 16.0); air.at("steam", MillAftRoom.grip(e.which), 0.35, 0.5, 20.0)
			"mast", "stitch", "snip", "holed", "cracks", "wakes", "wristed", "led_home", "raps", "answered": parasol.hears(e)
			"bolt", "unstrap", "hook": gate.hears(e)
			"knock": air.at("knock", e.at, 1.3, 0.85, 50.0); dread.knocked(e.at)
			"heard", "unwelded", "roused", "boards", "think_again", "in_boat", "cast_off", "went", "came_back": forty.hears(e)
			"thaws": if kettle.long_way != null: kettle.long_way.fellow.thaws()
			"follows": hud.tell("K-2 has come after you.", "good"); air.at("clank2", MillGarden.MIDDLE + Vector3(MillFellow.ROUND, 1, 0), 0.8, 0.7, 40.0)
			"sown": hud.tell("Half of it. The rest is for whoever comes next.", "good"); air.at("grit2", MillGarden.MIDDLE + Vector3(0, 0.5, 0), 0.6, 1.2, 14.0)
			"picked":
				_embody(e.item); air.at("grit1", sim.items[e.item].at, 0.5, 1.5, 9.0); if e.get("by", 0) == sim.acting and carrying < 0 and things.has(e.item): grab(e.item)
			"soaked": air.at("drip", MillGarden.MIDDLE + Vector3(0, 0.3, 0), 0.6, 0.6, 14.0)
			"hewn": if kettle.long_way != null: kettle.long_way.hears(e.at)
			"seized": wake_at(MillParasolRoom.WAKES if parasol.here() else MillKettleRoom.WAKES, "You stopped. Your line wound you back.")
			"tuck": air.at("servo", sim.home.stands() + Vector3(0, 1, 0), 0.9, 0.6, 14.0)
			"made": air.at("grab", sim.home.stands(), 0.4, 0.6, 9.0)
			"lastlock": air.at("strike" if e.cut else "good", yards.homes.door_at(), 0.8, 0.7, 20.0); air.at("door", yards.homes.door_at(), 0.8, 0.8, 24.0)
			"letting": air.at("door", MillTurn.STILL + MillPour.LEAF, 0.9, 0.5, 40.0)
			"thrown": yards.pour.threw(); air.at("breaker", MillPour.lever_at(), 1.0, 0.6, 30.0); air.at("groan1", MillPour.lever_at(), 0.8, 0.5, 60.0); air.tremor = maxf(air.tremor, 0.4)
			"missed": hud.tell("It went by me. I have it marked. It is a day away.", "warn")
			"pot_home": hud.tell("I have it. Four tonnes, and still cold.", "good")
			"undock": air.at("click", at, 0.9, 0.5)
			"lit": if things.has(e.item): air.at("click", things[e.item].position, 0.6, 1.3, 10.0)
			"still": hud.tell("A flywheel has run down. It fills again in any socket with power to spare.", "warn")
			"spent": hud.tell("A canister is spent. It still gives half.", "warn")
			"clear": hud.tell(MillMap.CLEARED[e.wreck], "good")
			"backwards": hud.tell("The mill turned the wrong way and shut itself off. Swap any two of the phase leads.", "warn"); air.at("breaker", Vector3(8, 1, 43), 1.0, 0.6, 40.0); air.tremor = 0.6
			"halted": hud.tell("Mill 1 has stopped. " + e.why, "warn")
			"mill": _title("MILL 1 IS TURNING\nIt feeds the hall now, and has nothing to grind.", 6.0); air.at("bank", Vector3(3, 6, 30), 1.0, 0.7, 60.0)
			"remember": hud.remember(e.text)
			"ended": get_tree().create_timer(2.2).timeout.connect(_the_end)
			"bottle": _embody(e.item)
			"bite": if follows(): rock.bite(e.at, e.along, e.wide)
			"came": feed.came(e.kind, e.much)
			"jam": feed.jammed(e.item)
			"cabin": hud.tell("The light in the control cabin has gone out.")
			"first": if m == "hall": _title("MILL HALL 4", 5.5)
			"opened": air.at("thump", Vector3(0, 4, 96), 1.0, 0.6, 60.0); air.tremor = 0.8
	sim.events.clear()


## A live lead cut through.
func _bang(at: Vector3) -> void:
	air.at("bank", at, 1.0, 1.5, 40.0); air.at("spark", at, 1.0, 0.7, 30.0); air.tremor = maxf(air.tremor, 0.6); view.smoulder(at); var l := OmniLight3D.new(); l.light_color = Color(0.6, 0.8, 1.0); l.light_energy = 30.0; l.omni_range = 16.0; add_child(l); l.position = at; var w := create_tween(); w.tween_property(l, "light_energy", 0.0, 0.35); w.tween_callback(l.queue_free)
	MillSparks.pop(self, at, Color(0.8, 0.9, 1.0) * 1.7); hud.tell("That lead was live. The hall lights are off.", "warn")


## The place an event tells of: a machine, or the worse end of a cable.
func _where(e: Dictionary) -> Vector3:
	if e.has("cable") and ropes.has(e.cable): var r: MillRope = ropes[e.cable]; return r.plugs[0].global_position
	return MillMap.MACHINES[e.machine].at + Vector3(0, 1, 0) if MillMap.MACHINES.has(e.get("machine", "")) else camera.position


func _write(dt: float) -> void:
	hud.aim = dream.aim() if dream.lying() else (yards.aim() if yards.here() else net.aim(sim.aim()) if net != null else sim.aim()); hud.store = sim.store; hud.recall = settings.controls.down("aim") or dream.lying(); hud.tray = []
	# Who asks is told what still lies there, and that is less each time something has come off.
	if hud.recall and not hud.aim.is_empty() and hud.aim[0] == MillSim.ALIVE and (hud.aim[1] as String).begins_with(MillSim.LIES): var lies := yard.lies_on(); if lies != "": hud.aim = [MillSim.ALIVE, MillSim.LIES + " " + lies]
	for k in MillSim.TRAY: var n := sim.in_place(sim.pocket(k)); hud.tray.append(sim.called(n) if n >= 0 else "")
	if hud.tray.all(func(t: String) -> bool: return t == ""): hud.tray = []
	if _title_left > 0.0: _title_left -= dt; if _title_left <= 0.0: hud.title = ""
	if not hud.list.is_empty(): _fill_list()
	hud.hot = not look.is_empty(); hud.plumb = camera.global_basis.inverse() * Vector3.DOWN if climbing() and climb.pull > 0.05 and not first_sight.on() and climb.frame.y.y < 0.8 else Vector3.ZERO; hud.progress = -1.0; hud.keys = []
	if not playing or not hud.list.is_empty() or hud.title != "": return
	if (MillMap.BAYS + ["printer"]).any(func(m: String) -> bool: return body.position.distance_to(MillMap.MACHINES[m].at) < 9.0): hud.store_shown = maxf(hud.store_shown, 1.0)
	if hud.recall and not dream.lying() and not settings.asked: settings.asked = true; if not sandbox: settings.store()
	if not settings.asked and settings.hints > 0 and hud.says_aim(): hud.keys.append([settings.controls.named("aim"), "Aim"])
	if not settings.knocked and settings.hints > 0 and net != null and not net.alone() and net.mate.at.distance_to(body.position) > 12.0: hud.keys.append([settings.controls.named("knock"), "Knock"])
	_offer()


## What can be done to what is in view, a word each, with the key that does it now.
func _offer() -> void:
	if settings.hints == 0: return
	var what: String = look.get("what", ""); var id: String = look.get("machine", ""); var can: Array = []
	if dream.lying(): can.append_array(dream.offers())
	elif sighting:
		can.append(["hands", "Stop" if sim.on.lance else "Cut"]); if sim.wears("PartSounder"): can.append(["listen", "Listen"])
		if hud.sight.has("rock"): can.append(["hop", "Go"])
		can.append(["use", "Leave"])
	elif not holding.is_empty():
		can.append(["hands", "Plug" if what == "port" and look.plug.is_empty() else "Drop"]); can.append(["stow", "Wind"])
	elif _tow != null:
		can.append(["hands", "Fit" if _fits() else "Drop"])
	elif carrying >= 0:
		var kind: String = sim.items[carrying].kind
		if kind == "PartArm" and not sim.armed: can.append(["use", "Fit"])
		elif not _fits() and not yard.touching.is_empty(): can.append(["use", "Fix"])
		if kind == "Flask" and what == "piece": can.append(["use", "Fill"])
		if what == "line": can.append(["use", "Hold"])
		can.append(["hands", "Plug" if what == "port" and look.plug.is_empty() and kind in PLUGS else "Fit" if _fits() else "Drop"])
		if floats.on < 0.0 and not (floats.loose() and floats.pushes()): can.append(["hop", "Throw"])
		if kind == MillLamps.KIND and _at_lamp(): can.append(["use", "Off" if MillLamps.burns(sim, carrying) else "On"])
		if MillMap.ITEMS[kind][2]: can.append(["stow", "Stow"])
		if _may_sow(): can.append(["use", "Sow"])
	elif what == "line": can.append(["hands", "Hold"])
	elif what == "reel":
		if floats.minds(): can.append(["hands", "Brake" if sim.reel.minds == MillReel.RUNS_OUT else "Free"]); can.append(["use", "Haul" if sim.reel.minds != MillReel.HAULS else "Stop"])
		else: can.append(["hands", "Take"] if sim.reel.is_home() else ["use", "Call in"])
	elif what == "foot": can.append(["hands", "Take"])
	elif what == "bed": can.append(["use", "Pick"])
	elif what == "cab": can.append(["use", cabin.word(look.door)])
	elif what == "log": can.append(["use", "Turn"])
	elif what == "stall": can.append(["use", "Sit" if look.stall >= MillSleep.SITS else "Rest"])
	elif what == "pane": can.append(["use", "Next"])
	elif what == "hook": can.append(["use", "Unhook" if sim.pot.hooked else "Hook"])
	elif what == "throw": can.append(["use", "Let go"])
	elif what == "winding" or (id == "winch" and what == "machine"): can.append(["use", "Stop" if sim.pot.run != 0 else "Up"]); can.append(["hands", "Down"])
	elif what == "tap": can.append(["use", "Turn"])
	elif what == "mast": can.append(["use", "Free" if sim.parasol.held else "Brake"])
	elif what == "lace": can.append(["use", "Lace"])
	elif what == "bolt": can.append(["use", "Bolt"])
	elif what == "unstrap": can.append(["use", "Strap"])
	elif what == "peg": can.append(["use", "Stone"])
	elif what == "wrist": can.append(["use", "Let go" if sim.parasol.nurse.what == MillNurse.HOLDS else "Wrist"])
	elif what == "link": can.append(["use", "Join" if sim.fire.out[look.link] else "Bypass"])
	elif what == "plug": can.append(["hands", "Take"])
	elif what == "port" and not look.plug.is_empty(): can.append(["hands", "Unplug"])
	elif what == "port":
		if _has_cable(): can.append(["hands", "Plug"])
	elif what == "piece":
		if look.wreck == MillSleds.RUNS and run.rides(): can.append(["hands", "Drag"])
		can.append(["cut", "Cut"])
	elif what == "item":
		if (not sim.items[look.item].has("steel") or not yard.fixed(look.item)) and (sim.beyond(look.item) == "" or _unweighed(things[look.item])): can.append(["hands", "Drag" if sim.heavy(look.item) and not _unweighed(things[look.item]) else "Take"])
		if MillMap.ITEMS[sim.items[look.item].kind][2]: can.append(["stow", "Stow"])
		if sim.items[look.item].kind in MillMap.WORN: can.append(["use", "Wear"])
		elif sim.items[look.item].kind == MillLamps.KIND: can.append(["use", "Off" if MillLamps.burns(sim, look.item) else "On"])
		elif sim.items[look.item].kind == "PartArm" and not sim.armed: can.append(["use", "Fit"])
		if sim.uncuttable(look.item) == "" and sim.armed: can.append(["cut", "Cut"])
	elif grasp >= 0: can.append(["back", "Pull"]); can.append(["forward", "Push"])
	elif what == "valve": can.append(["hands", "Grip"])
	elif what == "wheel": can.append(["hands", "Wind"])
	elif id != "" and _spare(id) >= 0: can.append(["use", "Fit"])
	elif id == "printer": can.append(["use", "Make"])
	elif id == MillHeart.ID: can.append_array([["use", "Cast"]] if sim.heart.here(sim) else [])
	elif id == "sight": can.append(["use", "Look"])
	elif id == "hauler": can.append_array([["use", "Ask" if not hauler.awake else "Rest" if not hauler.resting else "Work"]])
	elif id == "strike": can.append(["use", "Course" if sim.fire.lit else "Strike"])
	elif _switched(id): can.append(["use", "Off" if sim.on[id] else "On"])
	if what == "rock" and carrying < 0: can.append(["use", "Fasten"])
	if what == "" and holding.is_empty() and floats.crosses() != MillOver.NOT: can.append(["use", "Cross"])
	if floats.unties() and holding.is_empty() and what != "item": can.append(["stow", "Untie"])
	if floats.on >= 0.0: can.append(["hop", "Let go"])
	elif floats.lets_go(): can.append(["hop", "Let go"])
	elif floats.jets.brought == MillJets.NOT and floats.loose() and not floats.near: can.append(["forward", "Gas %d%%" % ceili(floats.jets.gas / MillJets.FULL * 100.0)])
	elif floats.near and floats.loose() and not sighting and (carrying < 0 or floats.pushes()): can.append(["hop", "Push"])
	for c: Array in can: hud.keys.append([settings.controls.named(c[0]), c[1]])
