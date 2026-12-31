class_name MillHomes
extends Node3D
## The homes at Long Tom as they are seen, heard and bumped into: the roof with its water, the stair, the bunks, the table, the window in the
## floor, the last lock, and the droid of the house. A part of MillYards, drawn with the deck at 0. What is so of it is MillHome's business.

const PATH := "res://assets/models/homes/homes.glb"
## What is seen of it: a set of pieces drawn for skins of their own (tools/blender/berths.py). What is bumped into is still what PATH says.
const SEEN := "berths"
const FILTH := 0.16
## The walls across, the bunks from the first out, the rows they stand in and which way each looks, and which of all of them was never made.
const DOOR_X := 12.4
const FIRST := -4.80
const EVERY := 2.18
const IN_ROW := 5
const ROWS: Array = [[-6.95, 0.0], [-3.2, 0.0], [3.2, 180.0], [6.95, 180.0]]
const LAST := [2, 1]
const PANE := Vector3(8.3, 0, 0)
const TABLES := {"HomeTableA": -4.7, "HomeTableB": 4.7}
const HOOKS: Array = [["HomeHooksA", Vector3(14.9, 0, -7.38), 0.0], ["HomeHooksB", Vector3(14.9, 0, 7.38), 180.0], ["HomeHooksC", Vector3(17.28, 0, -4.4), -90.0]]
## What only hangs or stands in front of what is solid.
const ROOMS: Array[String] = ["HomeWallsA", "HomeWallsB", "HomeWallsC", "HomeWallsD", "HomeOverA", "HomeOverB", "HomeOverC", "HomeOverD", "HomeWays", "HomeString"]
## The colour of every lamp on the one line, and where those are that were strung up from it afterwards. The one between the bunks is dead.
const LAMPLIGHT := Color(1.0, 0.875, 0.72)
const STRING: Array[Vector3] = [Vector3(2.34, 2.53, -1.26), Vector3(-4.55, 2.29, -1.316), Vector3(-12.72, 2.61, -1.40), Vector3(-6.02, 2.61, -4.55), Vector3(-10.44, 2.61, 4.60), Vector3(14.98, 2.61, -0.30), Vector3(11.40, 2.61, 1.05), Vector3(14.98, 2.61, 4.10), Vector3(2.34, 2.61, 4.30), Vector3(7.18, 2.61, -4.30), Vector3(-2.86, 2.61, 4.30)]
const STRUNG := 1.8  # with a slow fall, or a bulb a hand from the wall burns the wall white and is lost in it
## The last of them hangs a hand from a wall, and is a smaller one.
const SMALLER := {10: 0.5}
## Bare metal has nothing to shine with but what stands round it, so each room is seen once in a mirror of its own: from where it starts to where it ends,
## and where in it the mirror looks from, clear of what stands there.
const MIRRORS: Array = [[-15.0, -3.4, Vector3(-9.35, 1.7, 0.0)], [-3.4, 3.4, Vector3(2.9, 1.7, -2.4)], [3.4, 12.4, Vector3(10.9, 1.7, 0.0)], [12.4, 17.35, Vector3(14.9, 1.7, -1.2)]]
const ROOM := Vector2(3.3, 15.4)
## So many lamps throw shadows here that some are put in the finest quarter of the page they are drawn on, whose pieces are too small for a room, and
## their edges come out in teeth. While one is here that quarter is cut no finer than the one before it.
const FINEST := 3
## Told how big they are, the engine guesses at each edge how soft it is, from too few dots for a room, and the edges come out in teeth and stripes. So
## every edge is as soft as every other: so many dots of a page this big, and fewer of a smaller one.
const EDGE := 2.0
const PAGE := 8192.0
const PALM := Vector3(12.20, 1.16, 1.42)
const SLIDES := 1.62
## How far over the middle of the board its cord goes over the nail.
const NAIL := 0.458
## From one line on it to the next.
const ROW := 0.052
## From the top of the stair to its foot.
const STAIR := [Vector3(-2.35, 4.0, 0), Vector3(2.20, 0.0, 0)]
const WIDE := 1.36
const BURNS := 16.0
const TICKS := 1.7
const SAYS := "ALL OUT. DAY 212.\n\nBOAT 1   31 ABOARD\nBOAT 2   29 ABOARD\n\nTHE COLD, FOR WATER.\nTHEN THE GATE.\n\nTUCK WON'T COME. IT SAYS\nTHERE ARE BEDS TO MAKE.\nTHE LAMP IS LEFT ON."
const NAMES: Array[String] = ["OKAFOR", "LINDQVIST", "REYES", "HADDAD", "MBEKI", "TANAKA", "PRICE", "SORENSEN", "ACHTERBERG", "NOVAK", "DUARTE", "OYELARAN", "KIM", "FERRARI", "WALSH", "IBRAHIM", "PETROV", "CHAUDHRY", "LAMB", "ESTEVEZ", "NGUYEN", "BRANDT", "KAMARA", "SILVA", "DOYLE", "RAHMAN", "HOLT", "YILMAZ", "COHEN", "ABARA", "FOURNIER", "GILL", "MORITA", "SANTOS", "VANCE", "KOWALSKI", "ADEYEMI", "BLOM", "TORRES", "QUILL"]

var game: MillGame
var tuck: DroidModel
var _head: MeshInstance3D
var _body := AnimatableBody3D.new()
var _leaf := AnimatableBody3D.new()
var _spread: MeshInstance3D
var _fold: MeshInstance3D
var _lamp := SpotLight3D.new()
var _warm := OmniLight3D.new()
var _slap: Array[OmniLight3D] = []
var _strung: Array[OmniLight3D] = []
var _mirrors: Array[ReflectionProbe] = []
var _taken := 0.0
var _cut := -1
var _soft := 0.0
var _lit := -1.0
var _rooms := {}
var _air: Air
const SKINS := "res://assets/models/homes_skins/"
## So many places on its way round has the sun been followed in from (halls/dress.json), and so finely is it told between two of them.
const SUNS := 24
const FINE := 1.0 / 32.0
var _said := false
var _bears := 1.0
var _stride := 0.0
var _effort := 0.0
var _yaw := 0.0
var _was := -1.0
var _open := -1.0
var _woke := false
var _tick := 0.0
var _pads := 0.0
var _look := 0.0


## Its own from the start, or a game that never goes there leaves them behind.
func _init() -> void: for n: Node in [_body, _leaf, _lamp, _warm]: add_child(n)


func setup(g: MillGame) -> void:
	game = g; var hall := g.view.hall; var was := hall.filth; hall.filth = FILTH; if Commons.baked() and Air.kept(SKINS): _air = Air.new(SKINS, MillHome.at(0, 0)); _air.rest = Hall.AIR * 0.08
	# The lamp on the roof has to throw a shadow here, or it lights the rooms below straight through the roof.
	await game.ahead.breath(); await MillSolid.slowly(_put("HomeShell", Vector3.ZERO), game.ahead); await game.ahead.breath(); _head = head(hall, self, Transform3D.IDENTITY); (_head.get_node("Burns") as OmniLight3D).shadow_enabled = true; await game.ahead.breath(); await MillSolid.slowly(_put("HomeDeck", Vector3.ZERO), game.ahead); await game.ahead.breath(); _put("HomeStair", Vector3.ZERO); MillSolid.like(_put("HomePane", PANE)); _slope()
	for n in ROOMS: await game.ahead.breath(); _rooms[n] = _put(n, Vector3.ZERO)
	(_rooms.HomeString as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # its cages stand round the very lights
	for n: String in TABLES: await game.ahead.breath(); _like("HomeTable", _put(n, Vector3(PANE.x - 0.4, 0, TABLES[n])))
	MillSolid.like(_put("HomeCounter", Vector3(PANE.x, 0, -7.02))); for e: Array in HOOKS: await game.ahead.breath(); _like("HomeHooks", _put(e[0], e[1], e[2]))
	_put("HomeNail", MillHome.HANGS + Vector3(-0.005, NAIL, 0), -90.0); await game.ahead.breath(); _beds(); await game.ahead.breath(); _put("HomePalm", PALM, -90.0); _put("HomeLeaf", Vector3.ZERO, 0.0, true).reparent(_leaf, false)
	_leaf.sync_to_physics = false; _leaf.collision_mask = 0; _leaf.set_meta("leaf", true); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = Vector3(0.12, 2.3, 1.72); c.shape = x; c.position.y = 1.13; _leaf.add_child(c); _leaf.position = Vector3(DOOR_X, 0, 0)
	await game.ahead.breath(); _house(); await game.ahead.breath(); hall.filth = was
	_lamp.position = Vector3(6.41, 1.30, 0); _lamp.rotation_degrees = Vector3(-82, -90, 0); _lamp.spot_angle = 62; _lamp.spot_range = 9.0; _lamp.light_color = LAMPLIGHT; _lamp.light_energy = BURNS; _lamp.set_meta("throws", ["lamp", BURNS]); _lamp.shadow_enabled = true; _lamp.light_specular = 0.4
	_warm.position = Vector3(7.1, 0.9, 0); _warm.light_color = LAMPLIGHT; _warm.omni_range = 9.5; _warm.light_specular = 0.0
	for at: Vector3 in ([Vector3(8.3, 2.3, 0), Vector3(0.6, 2.2, 0)] if _air == null else []): var l := OmniLight3D.new(); l.position = at; l.light_color = Color(0.92, 0.94, 1.0); l.omni_range = 11.0; l.light_specular = 0.0; add_child(l); _slap.append(l)
	for k in STRING.size(): var l := OmniLight3D.new(); var full: float = STRUNG * SMALLER.get(k, 1.0); l.position = STRING[k]; l.light_color = LAMPLIGHT; l.light_energy = full; l.omni_range = 8.0; l.omni_attenuation = 0.8; l.light_specular = 0.4; l.shadow_enabled = true; l.set_meta("throws", ["lamp", full]); add_child(l); _strung.append(l)
	for l: Light3D in [_warm] + _slap: l.set_meta("throws", ["", 0.0])  # they stand for light that comes off things
	for e: Array in MIRRORS:
		var p := ReflectionProbe.new(); p.size = Vector3(e[1] - e[0], ROOM.x, ROOM.y); p.position = Vector3((e[0] + e[1]) * 0.5, ROOM.x * 0.5, 0); p.origin_offset = (e[2] as Vector3) - p.position; p.box_projection = true; p.interior = true; p.enable_shadows = true; p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; p.update_mode = ReflectionProbe.UPDATE_ONCE; p.max_distance = 30.0; add_child(p); _mirrors.append(p)


## What is on the roof that nobody can stand on: what the ropes are made fast to, the lamp by the way down, and whose roof it is, painted there for
## whoever comes down to it. It is seen from the shaft, from the ship and by whoever is on it, so each of those hangs up its own.
const SIGN := [Vector3(-0.45, 4.012, 1.62), 0.72]
const ROOF_LAMP := Vector3(1.47, 5.72, 1.15)
static func head(hall: Hall, on: Node3D, stands: Transform3D, moves := false) -> MeshInstance3D:
	var was := hall.filth; var air := hall.aired; var had := hall.group; hall.filth = FILTH; hall.aired = false; hall.group = ""
	var m := hall.put("HomeHead", Vector3.ZERO, 0.0, moves); hall.filth = was; hall.aired = air; hall.group = had; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(on, false); m.transform = stands
	var l := OmniLight3D.new(); l.name = "Burns"; l.position = ROOF_LAMP; l.light_color = LAMPLIGHT; l.light_energy = 4.0; l.omni_range = 18.0; l.omni_attenuation = 1.2; l.light_specular = 0.4; m.add_child(l)
	var s := hall._painted("LONG TOM", SIGN[0], 0.0, SIGN[1]); s.rotation_degrees.x = -90.0; s.reparent(m, false); return m


## Its line is the one the lamp below is on.
static func burn(m: MeshInstance3D, on: bool) -> void:
	var l := m.get_node("Burns") as Node3D
	if l.visible == on: return
	l.visible = on; _bulb(m, on)


static func _bulb(m: MeshInstance3D, on: bool) -> void:
	for k in m.mesh.get_surface_count(): if m.mesh.surface_get_material(k).resource_name == "bulb": m.set_surface_override_material(k, Hall.lamp("bulb", on))


func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, yaw, moves, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(self, false); return m


## One of several that are looked at as different things and bumped into as the same one.
func _like(plain: String, m: MeshInstance3D) -> void: m.set_meta(MillSolid.PLAIN, game.view.hall.pieces[plain]); MillSolid.like(m)


## Feet go down a slope and not a stair, and a hand on either side keeps them on it.
func _slope() -> void:
	var a: Vector3 = STAIR[0]; var b: Vector3 = STAIR[1]; var long := a.distance_to(b); var lean := atan2(b.y - a.y, b.x - a.x); var mid := (a + b) * 0.5; var up := Vector3(-sin(lean), cos(lean), 0)
	MillSolid.box(self, Vector3(long, 0.12, WIDE), mid - up * 0.06, Vector3(0, 0, lean)); for s: float in [-1.0, 1.0]: MillSolid.box(self, Vector3(long * 0.86, 0.9, 0.06), mid + up * 0.45 + Vector3(0.15, 0, s * 0.72), Vector3(0, 0, lean))


static func bunk(row: int, k: int) -> Vector3: return Vector3(FIRST - k * EVERY, 0, ROWS[row][0])


func _beds() -> void:
	var n := 0; var hall := game.view.hall
	for r in ROWS.size():
		for k in IN_ROW:
			var last: bool = LAST == [r, k]; var at := bunk(r, k); var yaw: float = ROWS[r][1]; _like("HomeBunkLast" if last else ("HomeBunkB" if (r * 3 + k * 2) % 5 < 2 else "HomeBunk"), _put("HomeBunk%02d" % (r * IN_ROW + k), at, yaw))
			for y: float in [0.52, 1.60]:
				var l := hall._painted(NAMES[n], at + Basis(Vector3.UP, deg_to_rad(yaw)) * Vector3(0.12, y - 0.142, 0.4735), yaw, 0.036); l.modulate = Color(0.10, 0.10, 0.11, 0.85); l.reparent(self, false); n += 1
	var at := bunk(LAST[0], LAST[1]); _spread = _put("HomeSpread", at, ROWS[LAST[0]][1])


## The droid of the house. One of the same make as oneself.
func _house() -> void:
	tuck = DroidModel.make("repair", [DroidModel.HOUSE]); tuck.scale = Vector3.ONE * MillArms.SIZE; add_child(tuck); for l: Label3D in tuck.find_children("*", "Label3D", true, false): l.text = "TUCK"
	tuck.wake(false); _fold = _put("HomeFold", Vector3.ZERO, 0.0, true); _body.sync_to_physics = false; _body.collision_layer = 4; _body.collision_mask = 0; var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 0.27; s.height = 1.3; c.shape = s; c.position.y = 0.67; _body.add_child(c)
	for id: String in ["keep", "lamp", "stall"]: (game.view.bodies[id] as StaticBody3D).get_parent().add_to_group("homes")


## The line of the lamp, from the plant round by the stair and in at the door, as whoever left it on laid it.
func strings(c: int) -> void:
	var on: Array = game.sim.cables[c].ends.map(func(e: Dictionary) -> String: return e.machine); if "keep" not in on or "lamp" not in on: return
	var by: Array[Vector3] = [MillHome.at(2.0, 4.1, 0.03), MillHome.at(2.75, 1.1, 0.03), MillHome.at(3.4, 0.62, 0.03), MillHome.at(4.5, 0.58, 0.03)]; if on[0] == "lamp": by.reverse()
	(game.ropes[c] as MillRope).lay(by)


## Written where it can be read, and taken with the thing it is written on.
static func written(t: MillItem) -> void:
	# A label drops its empty lines, so each part of it is one of its own.
	var parts := SAYS.split("\n\n"); var rows := parts.size() - 1.0; for one in parts: rows += one.count("\n") + 1
	var y := (rows - 1.0) * 0.5
	for one in parts:
		var n := one.count("\n") + 1; var l := Label3D.new(); l.text = one; l.font = load("res://assets/fonts/B612Mono-Bold.ttf"); l.font_size = 72; l.pixel_size = 0.040 / 72.0; l.line_spacing = 0; l.shaded = true; l.outline_size = 0; l.modulate = Color(0.10, 0.09, 0.09); l.double_sided = false
		l.position = Vector3(0, (y - (n - 1) * 0.5) * ROW - 0.01, 0.0125); t.model.add_child(l); y -= n + 1.0


# --- as it goes -------------------------------------------------------------------------------------

## On the clock of the physics: what is solid, and the line it has in its hand.
func step() -> void:
	var h := game.sim.home; var at := h.stands() - MillTurn.HEAD - Vector3(0, MillHome.DECK, 0); _body.position = at
	if h.lock != _open: _open = h.lock; _leaf.position = Vector3(DOOR_X, 0, SLIDES * smoothstep(0.0, 1.0, h.lock))
	if h.carries.size() == 2 and game.ropes.has(h.carries[0]) and not game.follows(): var f := h.facing(); (game.ropes[h.carries[0]] as MillRope).hold(h.carries[1], Transform3D(Basis(Vector3.UP, f), h.hand()))


func show_as(dt: float) -> void:
	var s := game.sim; var h := s.home; var at := h.stands() - MillTurn.HEAD - Vector3(0, MillHome.DECK, 0)
	if _was < 0.0: _was = h.along; _yaw = h.facing()
	var went := absf(h.along - _was); _was = h.along; _stride += went; _pads += went; _effort = lerpf(_effort, clampf(went / maxf(dt, 0.001) / 2.0, 0.0, 0.6), minf(1.0, dt * 6.0)); _yaw = lerp_angle(_yaw, h.facing(), 1.0 - exp(-dt * 4.0))
	var stance := Basis(Vector3.UP, _yaw); tuck.transform = Transform3D(stance.scaled(Vector3.ONE * MillArms.SIZE), at); tuck.pose(_stride / 1.5, _effort)
	if h.awake != _woke: _woke = h.awake; tuck.wake(_woke)
	# Asleep its head hangs. Awake it looks round at whoever is near, but not for long.
	var near := game.body.position - h.stands(); var look := 0.0; if h.awake and near.length() < 4.5 and h.bed > 0.0 and h.bed < 1.0 == false: look = clampf(wrapf(atan2(-near.x, -near.z) - _yaw, -PI, PI), -0.9, 0.9)
	_look = lerpf(_look, look, 1.0 - exp(-dt * 3.0)); tuck.head.rotation = Vector3(lerpf(tuck.head.rotation.x, 0.0 if h.awake else -0.55, 1.0 - exp(-dt * 1.2)), _look, 0)
	# The blanket: in its arms until it is on the bed, drawn out from the foot to the head.
	var laid := smoothstep(0.0, 1.0, h.bed); _spread.visible = laid > 0.02; _spread.scale = Vector3(maxf(0.02, laid), 1, 1); var bed := bunk(LAST[0], LAST[1]); var turn := Basis(Vector3.UP, deg_to_rad(ROWS[LAST[0]][1])); _spread.position = bed + turn * Vector3(0.97 * (1.0 - laid), 0, 0)
	_fold.visible = h.bed < 0.98; var hold := at + stance * Vector3(0, 0.84, -MillHome.AHEAD); _fold.transform = Transform3D(stance.scaled(Vector3(1, maxf(0.15, 1.0 - laid * 0.85), 1)), hold); if h.bed > 0.0: hold = bed + turn * Vector3(0.97 - 1.5 * laid, 0.62, 0.30); _fold.position = hold
	var busy := _fold.visible or not h.carries.is_empty() or (h.goes == MillHome.PALM and h.there(MillHome.PALM) and h.lock < 1.0); _bears = move_toward(_bears, float(busy), dt * 3.0)
	if not h.carries.is_empty(): hold = h.hand() - MillTurn.HEAD - Vector3(0, MillHome.DECK, 0)
	elif h.goes == MillHome.PALM and h.there(MillHome.PALM): hold = PALM - Vector3(0.06, 0, 0)
	if _bears > 0.0: for a in tuck.arms: MillMate.put_hand(a, to_global(hold + stance * Vector3((0.17 if _fold.visible else 0.05) * signf((a.upper as Node3D).position.x), 0, 0.04)), _bears)
	if _pads > 0.8: _pads = 0.0; game.air.at("pad%d" % randi_range(1, 3), h.stands(), 0.35, 1.05, 9.0)
	_shine(dt)


## The lamp, what the sun throws up through the floor, and the plant ticking to itself.
func _shine(dt: float) -> void:
	var s := game.sim; var on := s.pace("lamp"); burn(_head, on > 0.01); _lamp.light_energy = BURNS * on; _lamp.visible = on > 0.01; _warm.light_energy = 1.5 * on; _warm.visible = _lamp.visible and _air == null
	if _strung[0].visible != _lamp.visible or not _said: _said = true; _bulb(_rooms.HomeString, _lamp.visible)
	for l in _strung: l.light_energy = l.get_meta("throws")[1] * on; l.visible = _lamp.visible
	if _air != null: _air.throw(_burning(on))
	_mirror(on); _finely()
	_tick -= dt; if _tick <= 0.0: _tick = TICKS; game.air.at("click", MillMap.MACHINES.keep.at + Vector3(0, 0.6, 0), 0.10, 0.5, 12.0)
	if _air != null: return
	var way := -game.sun.basis.z; _slap[0].light_energy = 3.2 * smoothstep(0.25, 0.9, way.y); _slap[1].light_energy = 2.0 * smoothstep(0.35, 0.95, -way.y)
	# It lights the room from where it falls: on the ceiling, over and to one side of the window it came in by.
	if way.y > 0.2: var on_it := way * (2.2 / way.y); _slap[0].position = PANE + Vector3(clampf(on_it.x, -3.8, 3.2), 2.0, clampf(on_it.z, -5.5, 5.5))
	if way.y < -0.2: var on_floor := way * (3.4 / -way.y); _slap[1].position = Vector3(clampf(-0.45 + on_floor.x, -2.6, 2.6), 0.9, clampf(on_floor.z, -5.5, 5.5))
	for l in _slap: l.visible = l.light_energy > 0.01


## A mirror is taken again when what it shows has stopped changing. Until then it goes down with the lamp.
func _mirror(on: float) -> void:
	if not is_equal_approx(on, _lit): _lit = on; for p in _mirrors: p.intensity = 1.0 if on >= _taken else on / _taken
	elif not is_equal_approx(on, _taken): _taken = on; for p in _mirrors: p.intensity = 1.0; p.update_mode = ReflectionProbe.UPDATE_ALWAYS; p.update_mode = ReflectionProbe.UPDATE_ONCE


## How far each lot of light is on: the lamp, and the sun between the two places it was followed in from that are nearest to where it stands now.
func _burning(lamp: float) -> Dictionary:
	var round := fposmod(game.sim.turn.lies(game.body.position), TAU) / TAU * SUNS; var k := int(round) % SUNS; var past := snappedf(round - int(round), FINE)
	return {"": Color.WHITE, "lamp": Color.WHITE * lamp, "sun%d" % k: Color.WHITE * (1.0 - past), "sun%d" % ((k + 1) % SUNS): Color.WHITE * past}


func leave() -> void:
	if _air != null: _air.leave()
	if _cut >= 0: get_viewport().set_positional_shadow_atlas_quadrant_subdiv(FINEST, _cut as Viewport.PositionalShadowAtlasQuadrantSubdiv); _cut = -1


func _finely() -> void:
	var v := get_viewport(); var soft := EDGE * v.positional_shadow_atlas_size / PAGE
	if soft != _soft: _soft = soft; for l in _strung: l.shadow_blur = soft
	if _cut < 0: _cut = v.get_positional_shadow_atlas_quadrant_subdiv(FINEST); v.set_positional_shadow_atlas_quadrant_subdiv(FINEST, v.get_positional_shadow_atlas_quadrant_subdiv(FINEST - 1))


## What can be cut here, from outside this file: the last door.
func door_at() -> Vector3: return MillTurn.HEAD + Vector3(DOOR_X, MillHome.DECK + 1.2, 0)
