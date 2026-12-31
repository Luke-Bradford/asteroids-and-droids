class_name MillParasolRoom
extends Node3D
## The Parasol as one is aboard her. Her deck, the stores, the mast and the shade it carries, and the ward.

## Where one comes to who has stopped.
const LOCK := Vector3(8, 0, -18)
const WAKES := MillParasol.AT + Vector3(6.9, 0.05, -15.5)
const WARM := Color(1.0, 0.95, 0.88)
## The shaft is one lamp, high over the middle of the tear, going round with it, with a slide in it the shape of the tear. The engine's own sun
## cannot be got through a slit sixty metres up. How high, how much it takes in either way, and how bright full sun is there.
const UP := 120.0
const TAKES := 25.5
## Points along each side of the slide in the lamp.
const SLIDE := 256
const BRIGHT := 14.0
## How a sheet is held: low and before one to send light, or flat overhead.
const LOW := -0.72
const AHEAD := 0.95
const OVERHEAD := 0.34
const FAR := 50.0
## In how many pieces the shade is that hands hold to, how near one is to it when they are made, and stitches in the whole of the tear.
const SLICES := 15
const NIGH := 22.0
const STITCHES := 60
## In how many pieces the aisle of the ward throws light back.
const THROWS := 6

var game: MillGame
## Held up against the sun, and not turned to send it.
var shades := false
## All of it that is looked at and not bumped into. Whoever is on the way over sees her somewhere else and turned, and that is where it stands then;
## what is solid stays where it is.
var _seen := Node3D.new()
var _built := false
## Where what she is made of lies, and what of it is being read.
const MODELS: Array[String] = ["res://assets/models/parasol_deck/", "res://assets/models/parasol_ground/", "res://assets/models/parasol_left/", "res://assets/models/ward_shell/"]
var _wants: Array[String] = []
var _here := false
## Shown to somebody who is on the way: how she lies out there, or null.
var _from_afar: Variant = null
var _afar := false
## What the engine lights like anything else, the ward and what is in it.
var _plain: Array[GeometryInstance3D] = []
var _hub := Node3D.new()
var _shaft: SpotLight3D
var _glow: OmniLight3D
var _thrown: Array[OmniLight3D] = []
var _shell: WardShell
var _leaf: AnimatableBody3D
var _door: Node3D
var _sent: Array[SpotLight3D] = []
var _drawn := []
var _lever: Node3D
var _hold: AnimatableBody3D
var _slices: Array[CollisionShape3D] = []
var _known: Array[Array] = []
var _cords: MultiMeshInstance3D
var _skin_paint := ShaderMaterial.new()
## How all of it looks out here, and the drum one comes in by.
var _looks: MillParasolDeck
var _drum: Node3D
var _back: MillShade
## Where the light that sheets send on comes down, and how much of it.
var _lands := []


func setup(g: MillGame) -> void: game = g; position = MillParasol.AT; add_child(_seen); _seen.add_child(_hub)


func here() -> bool: return MillParasol.within(game.body.position)
func anybody() -> bool: return here() or game.net != null and game.net.mate.here and MillParasol.within(game.net.mate.at)


## How this thing is to be held, if it is a sheet of foil: turned so that the sun goes where one looks, or flat over one's head.
func held(t: MillItem) -> Variant:
	if t.kind != MillParasol.FOIL: return null
	var eye := game.eye_at(); var look := -game.camera.global_basis.z; var ahead := Vector3(look.x, 0, look.z).normalized(); var side := Vector3.UP.cross(ahead)
	if shades: return Transform3D(Basis(side, Vector3.UP.cross(side), Vector3.UP), eye + Vector3(0, OVERHEAD, 0) + ahead * 0.12)
	# It is held lower than the eye, and is turned so that what it sends lands on what the eye is on.
	var at := eye + Vector3(0, LOW, 0) + ahead * AHEAD; var ask := PhysicsRayQueryParameters3D.create(eye, eye + look * FAR, 1 | 2, [t.get_rid(), game.body.get_rid()]); var hit := get_world_3d().direct_space_state.intersect_ray(ask); var on: Vector3 = hit.get("position", eye + look * FAR)
	var faces := MillGlare.aimed(on - at if on.distance_to(at) > 0.6 else look); var across := MillGlare.across(faces); return Transform3D(Basis(across, faces.cross(across), faces), at)


# --- as it is built ---------------------------------------------------------------------------------

func _build() -> void:
	var held := _wants.map(func(f: String) -> Resource: return ResourceLoader.load_threaded_get(f)); _looks = MillParasolDeck.new(_seen, _hub); await game.ahead.breath(); _solids(); await game.ahead.breath(); _light(); await _looks.build(game.ahead, _lever, _door, _drum); for n: GeometryInstance3D in _seen.find_children("*", "GeometryInstance3D", true, false): if n.layers == 1: _plain.append(n)
	var a := Area3D.new(); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = MillParasol.SPACE.size; c.shape = x; a.add_child(c); a.position = MillParasol.SPACE.get_center(); a.priority = 3; a.gravity_space_override = Area3D.SPACE_OVERRIDE_REPLACE; a.gravity = 0.0; a.collision_mask = 2 | 8; a.collision_layer = 0; add_child(a); _built = true


func _box(from: Vector3, to: Vector3, paint: String, on: Node3D = _seen, solid := true) -> MeshInstance3D:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = (to - from).abs(); m.mesh = b; m.position = (from + to) * 0.5; m.material_override = Hall.paint(paint, false, 0.25, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)
	if solid: MillSolid.box(self, b.size, m.position)
	return m


## What stands in the way of light and of bodies, and is not seen itself: MillParasolDeck draws what is.
func _bars(from: Vector3, to: Vector3, on: Node3D = _seen, solid := true) -> MeshInstance3D: var m := _box(from, to, "frame", on, solid); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; return m


func _solids() -> void:
	# The deck, in the dark round the mast and then along her side, with a rail between them that has three gaps in it.
	for r: Array in [[Vector3(-9, 0, -26), Vector3(22, 0, 14)], [Vector3(22, 0, -22), Vector3(36, 0, 22)]]: MillSolid.box(self, Vector3(r[1].x - r[0].x, 0.25, r[1].z - r[0].z), (r[0] + r[1]) * 0.5 - Vector3(0, 0.125, 0))
	MillSolid.box(self, Vector3(7.7, 0.25, 38.4), Vector3(39.85, -0.125, -1.2))
	for r: Array in [[-22.0, -13.0], [-10.5, -3.6], [-1.4, 9.0], [11.4, 22.0]]:
		MillSolid.box(self, Vector3(0.07, 0.07, r[1] - r[0]), Vector3(22.035, 0.985, (r[0] + r[1]) * 0.5))
	# The lock one comes in by: a drum on its side, open towards the mast.
	var way := Vector3(-LOCK.x, 0, -LOCK.z).normalized(); _drum = Node3D.new(); var drum := _drum; drum.position = LOCK; drum.basis = Basis.looking_at(-way); _seen.add_child(drum); var felt := Node3D.new(); felt.transform = drum.transform; add_child(felt)
	for k in 12: var a := k * TAU / 12.0; var m := _bars(Vector3(-0.33, 1.15, -1.3), Vector3(0.33, 1.3, 1.3), drum, false); m.transform = Transform3D(Basis(Vector3.BACK, a), Vector3(0, 1.15, 0)) * m.transform; MillSolid.box(felt, (m.mesh as BoxMesh).size, m.position, m.rotation)
	var lid := _bars(Vector3(-1.2, 0, -1.42), Vector3(1.2, 2.35, -1.3), drum, false); MillSolid.box(felt, (lid.mesh as BoxMesh).size, lid.position)
	_stores(); _mast(); _ward(); _side(); _over(); MillParasolLeft.solids(self)


func _stores() -> void:
	var here_ := func(c: Vector3) -> bool: return c.x < 23.0
	for b: AABB in MillParasol.ROOFS + MillParasol.WALLS: if here_.call(b.get_center()): _bars(b.position, b.end)
	_bars(Vector3(12.7, 0, -26), Vector3(13, 2.7, -14)); _bars(Vector3(13, 0, -14.3), Vector3(15.2, 2.7, -14)); _bars(Vector3(17.2, 0, -14.3), Vector3(22, 2.7, -14)); _bars(Vector3(15.2, 2.3, -14.3), Vector3(17.2, 2.7, -14))
	for x: float in [12.95, 15.1, 17.3, 19.5]: MillSolid.box(self, Vector3(0.08, 2.2, 1.4), Vector3(x + 0.04, 1.1, -25.2))
	for y: float in [0.65, 1.95]: MillSolid.box(self, Vector3(6.63, 0.05, 1.4), Vector3(16.265, y + 0.025, -25.2))


## The round house, the mast in its collar, the lever, and all that turns above that.
func _mast() -> void:
	for k in 12:
		var a := (k + 0.5) * TAU / 12.0; if absf(angle_difference(a, atan2(LOCK.z, LOCK.x))) < TAU / 12.0 * 1.1 or absf(angle_difference(a, 0.0)) < TAU / 12.0 * 0.6: continue
		var m := _bars(Vector3(-0.96, 0, -0.1), Vector3(0.96, 2.3, 0.1), _seen, false); m.transform = Transform3D(Basis(Vector3.UP, PI * 0.5 - a), Vector3(cos(a), 0, sin(a)) * 3.5) * m.transform; MillSolid.box(self, (m.mesh as BoxMesh).size, m.position, m.rotation)
	_drums([[0.0, 2.6, 0.62], [2.6, 3.4, 1.0], [3.4, MillGlare.HIGH, 0.45], [MillGlare.HIGH - 2.6, MillGlare.HIGH - 1.2, 1.05]]) # its foot, its collar, itself, and something to hold to where the cord ends
	var l := MillParasol.LEVER; MillSolid.box(self, Vector3(0.32, l.y - 0.3, 0.32), Vector3(l.x, (l.y - 0.3) * 0.5, l.z)); _lever = Node3D.new(); _lever.position = l - Vector3(0, 0.34, 0); _seen.add_child(_lever)


## Round solids about the mast: from how high, to how high, and how wide.
func _drums(all: Array) -> void:
	for d: Array in all: var b := StaticBody3D.new(); var s := CollisionShape3D.new(); var c := CylinderShape3D.new(); c.radius = d[2]; c.height = d[1] - d[0]; s.shape = c; b.add_child(s); b.collision_mask = 0; b.position = Vector3(0, (d[0] + d[1]) * 0.5, 0); add_child(b)


func _side() -> void:
	var there := func(c: Vector3) -> bool: return c.x > 34.0 and c.x < 36.0
	for b in MillParasol.ROOFS: if there.call(b.get_center()): _bars(b.position, b.end)
	for z: float in [-13.0, -10.12, 2.0, 4.88]: _bars(Vector3(34.6, 0, z), Vector3(36, 2.6, z + 0.12))
	for z: float in [12.4, 17.88]: MillSolid.box(self, Vector3(0.12, 2.9, 0.12), Vector3(34.46, 1.45, z + 0.06))
	MillSolid.box(self, Vector3(1.6, 0.12, 1.8), Vector3(27.0, 0.36, -8.0)); for z: float in [-8.85, -7.15]: MillSolid.box(self, Vector3(0.1, 1.28, 0.1), Vector3(26.25, 1.06, z))


func _ward() -> void:
	# What one meets is the very boxes the light is stopped by. What one sees is the lining, and it sees to its own shadows.
	for b: AABB in MillParasol.ROOFS + MillParasol.WALLS: if b.get_center().x >= 36.0: MillSolid.box(self, b.size, b.get_center())
	_leaf = AnimatableBody3D.new(); _leaf.sync_to_physics = false; add_child(_leaf); var f := MillParasol.LEAF; _door = Node3D.new(); _seen.add_child(_door); _bars(f.position, f.end, _door, false); var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = f.size; c.shape = b; c.position = f.get_center(); _leaf.add_child(c)
	_shell = WardShell.new(); _shell.fill(_seen, _door)
	# Twelve beds a side with their heads to the walls, and beyond each a stool. Whoever sits at the last is not furniture: see MillNurseBody.
	var set_ := WardSet.new(); var solid := Vector3(0.96, 0.62, 2.10)
	for n in range(1, WardSet.BEDS + 1):
		var bed := set_.bed(n); bed.transform = WardSet.place(n); _seen.add_child(bed); var b_ := MillSolid.box(self, solid, Vector3.ZERO); b_.transform = bed.transform * Transform3D(Basis.IDENTITY, Vector3(0, solid.y * 0.5, solid.z * 0.5))
		var stool := set_.stool(n); stool.transform = WardSet.beside(n, WardSet.SITS if n == WardSet.BEDS else WardSet.STOOL); _seen.add_child(stool)


## The shade, as the rules have it, and something to take hold of that has the same tear in it, and the same holes.
func _over() -> void:
	told_skin(); _back = MillShade.new(_hub, _skin_paint, _looks.skins)
	_hold = AnimatableBody3D.new(); _hold.sync_to_physics = false; _hold.set_meta("skin", true); add_child(_hold); for k in SLICES: var c := CollisionShape3D.new(); _hold.add_child(c); _slices.append(c); _known.append([])
	# Stitches in the tear, over and back, as many of them as have been put in.
	var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; many.mesh = MillShade.dressed("Stitch", _looks.skins); many.instance_count = STITCHES; _cords = MultiMeshInstance3D.new(); _cords.multimesh = many; _cords.layers = MillParasolDeck.LAYER; _cords.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _hub.add_child(_cords)
	for k in STITCHES: var r := lerpf(MillGlare.IN, MillGlare.OUT, (k + 0.5) / STITCHES); var w := 0.45; var lean := 0.5 * (1.0 if k % 2 else -1.0); var d := Vector3((MillGlare.OUT - MillGlare.IN) / STITCHES, 0, lean).normalized(); many.set_instance_transform(k, Transform3D(Basis(d * w * 2.0, Vector3.UP, d.cross(Vector3.UP)), Vector3(r, MillGlare.HIGH - 0.06, 0)))


## One slice of what hands hold to, made again when what is cut in it has changed.
func _slice(k: int) -> void:
	var g := game.sim.parasol.glare; var wide := TAU / SLICES; var middle := k * wide; var now: Array = [snappedf(g.laced, 0.001) if k == 0 else 0.0]; for h in g.holes: if absf(angle_difference(h.angle(), middle)) < wide * 0.5 + 2.0 / maxf(h.length(), 2.0): now.append(h)
	if now == _known[k]: return
	_known[k] = now; var tris := PackedVector3Array(); var r := 0.0; var shut := lerpf(MillGlare.IN, MillGlare.OUT, g.laced)
	while r < MillGlare.OVER:
		var on := minf(r + 1.0, MillGlare.OVER); var n := maxi(1, ceili((r + 1.0) * wide))
		for i in n:
			var a := middle + wide * (float(i) / n - 0.5); var b := a + wide / n; var mid := Vector2.from_angle((a + b) * 0.5) * (r + on) * 0.5
			if k == 0 and mid.x > 0.0 and absf(mid.angle()) < MillGlare.WIDE and mid.length() > shut and mid.length() < MillGlare.OUT or now.any(func(h: Variant) -> bool: return h is Vector2 and mid.distance_to(h) < MillGlare.HOLE): continue
			var p := Vector3(cos(a) * r, MillGlare.HIGH, sin(a) * r); var q := Vector3(cos(a) * on, MillGlare.HIGH, sin(a) * on); var s := Vector3(cos(b) * r, MillGlare.HIGH, sin(b) * r); var t := Vector3(cos(b) * on, MillGlare.HIGH, sin(b) * on); tris.append_array([p, q, t, p, t, s])
		r = on
	var shape := ConcavePolygonShape3D.new(); shape.backface_collision = true; shape.set_faces(tris); _slices[k].shape = shape


func _light() -> void:
	var middle := (MillGlare.IN + MillGlare.OUT) * 0.5
	_shaft = SpotLight3D.new(); _shaft.position = Vector3(middle, UP, 0); _shaft.basis = Basis(Vector3.RIGHT, -PI * 0.5); _shaft.light_color = WARM; _shaft.light_energy = BRIGHT; _shaft.spot_attenuation = 0.0; _shaft.spot_angle_attenuation = 0.01; _shaft.spot_range = UP + 30.0; _shaft.spot_angle = rad_to_deg(atan(TAKES / UP)); _shaft.shadow_enabled = true; _shaft.shadow_bias = 0.0004; _shaft.shadow_normal_bias = 0.8; _shaft.shadow_blur = 0.6; _shaft.light_cull_mask = ~MillParasolOutside.LAYER; _hub.add_child(_shaft)
	# From so high up, shadows in sixteen bits are a metre out: while anybody is here they are kept in more.
	# And the lamp reaches so far that more bias than this puts them off by the height of a roof, and no roof keeps anything off.
	# What a pale deck throws back up.
	_glow = OmniLight3D.new(); _glow.position = Vector3(middle, 3.0, 0); _glow.light_color = WARM; _glow.light_energy = 1.1; _glow.omni_range = 24.0; _glow.omni_attenuation = 1.2; _glow.light_specular = 0.0; _glow.light_cull_mask = ~(MillParasolDeck.LAYER | MillParasolDeck.INSIDE | MillParasolOutside.LAYER); _hub.add_child(_glow)


## One row of it: how much of the sun gets by at each point.
static func _row(g: MillGlare, b: int) -> PackedByteArray:
	var out := PackedByteArray(); out.resize(SLIDE); var middle := (MillGlare.IN + MillGlare.OUT) * 0.5; var half := SLIDE * 0.5
	for a in SLIDE: out[a] = roundi(clampf(g._through(Vector2(middle + ((a + 0.5) / half - 1.0) * TAKES, ((b + 0.5) / half - 1.0) * TAKES), MillGlare.BLURS * MillGlare.HIGH), 0.0, 1.0) * 255.0)
	return out


## The slide in the lamp: the tear, and whatever holes there are, as they are now.
func _slide() -> void:
	var g := game.sim.parasol.glare; var now := [snappedf(g.laced, 0.001), g.holes.duplicate()]; if now == _drawn: return
	# It is drawn anew at every pull of the cord, and is four pictures' work for one: so each row is given to whoever is free, and all are waited for.
	_drawn = now; var was := g.turn; g.turn = 0.0; var rows: Array[PackedByteArray] = []; rows.resize(SLIDE)
	WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(func(b: int) -> void: rows[b] = _row(g, b), SLIDE, -1, true))
	var all := PackedByteArray(); for r in rows: all.append_array(r)
	var i := Image.create_from_data(SLIDE, SLIDE, false, Image.FORMAT_L8, all)
	# The last slide is held until the lamp has let go of it, or the engine looks for it when it is gone.
	g.turn = was; i.generate_mipmaps(); var last := _shaft.light_projector; _shaft.light_projector = ImageTexture.create_from_image(i); last = null
	told_skin(); _cords.multimesh.visible_instance_count = roundi(g.laced * STITCHES)


## The shade as it is now, told to whatever is painted with it: on her deck, and on her as the ship sees her.
func told_skin() -> void: var g := game.sim.parasol.glare; MillShade.fits(_skin_paint); MillShade.now(_skin_paint, g); if _back != null: _back.is_now(g)


# --- as it is lived in ------------------------------------------------------------------------------

func step(dt: float) -> void:
	if not _built and anybody(): game.ahead.now(self)
	if _built and not here() and game.body.position.distance_to(MillParasol.AT) < MillParasol.STRAYS: game.wake_at(WAKES, "Your line wound you back.")
	if not anybody(): return
	var p := game.sim.parasol; for id: int in game.sim.items: if game.sim.items[id].kind == MillParasol.FOIL and not game.things.has(id) and not game.follows() and game.sim.items[id].where == "world": game._embody(id)
	# Where sheets are, the rules are told each step, for light is that quick.
	for id: int in game.things: var t: MillItem = game.things[id]; if t.kind == MillParasol.FOIL and game.sim.items.has(id) and game.sim.items[id].where == "world": game.sim.items[id].at = t.position; game.sim.items[id].turn = t.quaternion.normalized()
	_leaf.position.z = -1.24 * smoothstep(0.0, 1.0, p.door); _door.position = _leaf.position; _hold.rotation.y = -p.glare.turn; if here(): _round(p, dt)


## Whoever holds to the shade, or to the cord that hangs from it, goes round with it.
func _round(p: MillParasol, dt: float) -> void:
	var f := game.floats; var q := f.middle(); if q.y > MillGlare.HIGH - NIGH: for k in SLICES: _slice(k)
	if f.on >= 0.0 and f.rope == MillParasol.LINE: _faces(-p.glare.rate * dt); return
	if f.on >= 0.0 or not (f.near or f.footed or game.climb.grips): return
	var by := p.goes_round(q, dt); if by != Vector3.ZERO: game.body.position += by; game._was_at += by; _faces(-p.glare.rate * dt)
func _faces(by: float) -> void:
	if game.climbing(): game.climb.turned(Basis(Vector3.UP, by))
	else: game.yaw = wrapf(game.yaw + by, -PI, PI)


## What there is to do by hand here just now: what it is, where, and how near one has to look.
func offers() -> Array:
	if not _built: return []
	var out: Array = [["mast", position + MillParasol.LEVER, 0.30]]; var p := game.sim.parasol; var q := game.floats.middle() - position; if p.nurse.what == MillNurse.WAITS or p.nurse.what == MillNurse.HOLDS and p.nurse.who == game.sim.acting: out.append(["wrist", p.nurse.at + Vector3(0, 1.05, 0), 0.55])
	if q.y < MillGlare.HIGH - 4.0: return out
	if p.glare.laced < 1.0: out.append(["lace", position + p.lace_at(), 0.9])
	for h in p.glare.holes: var w := h.rotated(p.glare.turn); out.append(["lace", position + Vector3(w.x, MillGlare.HIGH, w.y), MillGlare.HOLE])
	return out


## What has just happened aboard her.
func hears(e: Dictionary) -> void:
	var a := game.air; var lever := position + MillParasol.LEVER; var last := position + MillParasol.SITS + Vector3(0, 1, 0)
	match e.what:
		"mast": a.at("breaker", lever, 0.8, 0.6, 24.0); a.at("groan1" if e.on else "groan2", position + Vector3(0, 6, 0), 0.9, 0.5, 70.0)
		"stitch": a.at("scrape", game.camera.position, 0.35, 1.5, 8.0)
		"snip": a.at("crack", e.at, 0.6, 1.5, 20.0)
		"holed": a.at("strike", e.at, 0.5, 1.4, 24.0)
		"cracks": game.nurse.cracks(); a.at("crack", last, 1.0, 0.8, 40.0)
		"wakes": a.at("ping", last, 0.5, 0.5, 24.0)
		"wristed": a.at("servo", game.sim.parasol.nurse.at + Vector3(0, 1, 0), 0.5, 0.7, 10.0); a.at("pad1", game.sim.parasol.nurse.at + Vector3(0, 1, 0), 0.5, 0.8, 8.0)
		"led_home": game.hud.tell("S-1 is aboard. It still has hold of you.", "good"); a.at("clank2", MillNurse.WAY[0], 0.6, 0.7, 30.0)
		"raps": game.nurse.raps(); a.at("knock", e.at + Vector3(0, 1.3, 0.6), 0.95, 0.85, 34.0)
		"answered": a.at("knock", e.at + Vector3(0, 1.0, 1.6), 1.0, 0.62, 34.0); a.tremor = maxf(a.tremor, 0.10)


## Let go of where nothing falls, a sheet stays as it was held.
func parted(t: MillItem) -> void: if t.kind == MillParasol.FOIL and MillParasol.within(t.position): t.linear_velocity = Vector3.ZERO; t.angular_velocity = Vector3.ZERO


## She will be built before long: have what she is made of read meanwhile by a thread that nobody waits for.
func readies() -> void:
	if _built or _wants: return
	for d in MODELS:
		for f in ResourceLoader.list_directory(d): if f.get_extension() in ["glb", "png", "exr"]: _wants.append(d + f); ResourceLoader.load_threaded_request(d + f)


## And now build her, a quarter of a second's work: while she is still small and far, and not under somebody's feet.
func built() -> void: game.ahead.now(self)


## Somebody is on the way here and can see her: `lies` is how she lies out there. Or nobody is, and it is null.
func from_afar(lies: Variant) -> void:
	_from_afar = lies; if lies == null: return
	game.ahead.now(self)
	if not _afar or not visible: show_as(0.0)


## Where all that is looked at stands. Out there the ship's own sun, which is as strong as it is where the eye is, passes it by; the shaft does not. The
## shade and its lacing are drawn by MillParasolHull then.
func _stands(at: Transform3D, afar: bool) -> void:
	if _seen.global_transform.is_equal_approx(at) and _afar == afar: return
	_afar = afar; _seen.global_transform = at; _seen.reset_physics_interpolation(); _looks.stands(at); _back.hide_as(afar); _back.is_now(game.sim.parasol.glare); _cords.visible = not afar
	for m in _plain: m.layers = MillParasolOutside.LEE if afar else 1


func show_as(dt: float) -> void:
	var now := here(); if now != _here: _here = now; game.sun.visible = not now; get_viewport().positional_shadow_atlas_16_bits = not now; game.rock.visible = not now; game.boats.visible = not now
	var afar := _from_afar != null and not now; visible = _built and (anybody() or afar); if not visible: return
	_stands(_from_afar if afar else Transform3D(Basis.IDENTITY, MillParasol.AT), afar)
	_lever.rotation.x = lerp_angle(_lever.rotation.x, 0.6 if game.sim.parasol.held else -0.6, 1.0 - exp(-dt * 8.0))
	var g := game.sim.parasol.glare; _slide(); _hub.rotation.y = -g.turn; _back.turns(g.turn); var sent := g.beams(); while _sent.size() < sent.size(): _sent.append(_beam())
	_lands.clear(); for k in _sent.size(): _sent[k].visible = k < sent.size() and not afar; if k < sent.size() and not afar: _aim(_sent[k], sent[k])
	_looks.lit(g, BRIGHT, _lands)
	for id: int in game.things: var t: MillItem = game.things[id]; if t.kind == MillParasol.FOIL and game.sim.items.has(id): _looks.shows(t, clampf(1.0 - game.sim.items[id].fuel, 0.0, 1.0))
	_glow.light_energy = 1.1 * (1.0 - g.laced); _throws(g)


## What the floor of the ward throws back of the light that comes down through its roof on to the aisle: that is what the room is seen by, and
## it goes down the aisle with the blade.
func _throws(g: MillGlare) -> void:
	_shell.thrown_back(WardShell.on_aisle(g))
	while _thrown.size() < THROWS:
		var l := OmniLight3D.new(); l.light_color = WARM; l.omni_range = 11.0; l.omni_attenuation = 0.9; l.light_specular = 0.25; l.light_volumetric_fog_energy = 0.0; l.light_cull_mask = ~(MillParasolDeck.LAYER | MillParasolOutside.LAYER); _seen.add_child(l); _thrown.append(l)
	var aisle := MillNurse.WARD.position.y + 3.2; var end := MillNurse.WARD.end.y - 3.2
	for k in THROWS:
		var z := lerpf(aisle, end, (k + 0.5) / THROWS); var l := _thrown[k]; var much := 0.0; for j in 3: much += g.falls(Vector3(39.7, 0.02, z + (j - 1) * (end - aisle) / THROWS / 3.0)) / 3.0
		l.position = Vector3(39.7, 0.55, z); l.light_energy = 1.5 * much; l.visible = much > 0.01


func _beam() -> SpotLight3D:
	var l := SpotLight3D.new(); l.light_color = WARM; l.spot_attenuation = 0.0; l.spot_angle_attenuation = 0.01; l.spot_range = 60.0; l.shadow_enabled = true; l.shadow_bias = 0.002; l.light_projector = _creased(); add_child(l); return l


## Light off a sheet that has been folded: a patch the shape of the sheet, with its creases in it.
static var _patch: ImageTexture
static func _creased() -> ImageTexture:
	if _patch != null: return _patch
	var i := Image.create(256, 256, true, Image.FORMAT_L8); var n := FastNoiseLite.new(); n.seed = 3; n.frequency = 0.018; n.fractal_octaves = 3
	for x in 256: for y in 256:
		var u := (x - 127.5) / 127.5; var v := (y - 127.5) / 127.5; var warp := n.get_noise_2d(x, y) * 0.05; var in_ := minf(0.70 - absf(u + warp), 0.70 - absf(v - warp)); var fold := absf(fposmod(u * 3.0 + 0.5 + warp * 2.0, 1.0) - 0.5) + 0.0; var ridge := exp(-pow((0.5 - fold) * 16.0, 2.0))
		i.set_pixel(x, y, Color.WHITE * clampf(smoothstep(-0.02, 0.05, in_) * (0.62 + 0.55 * n.get_noise_2d(x * 1.7 + 90.0, y * 1.7) + 0.35 * ridge), 0.0, 1.0))
	i.generate_mipmaps(); _patch = ImageTexture.create_from_image(i); return _patch


## The lamp stands at the sheet, and is opened just so far that its patch is as big as it should be where it lands.
func _aim(l: SpotLight3D, b: Dictionary) -> void:
	var from: Vector3 = b.from; var way: Vector3 = b.way; var ask := PhysicsRayQueryParameters3D.create(position + from + way * 0.05, position + from + way * 60.0, 1 | 2); var hit := get_world_3d().direct_space_state.intersect_ray(ask); var far := maxf(0.4, (hit.position as Vector3).distance_to(position + from)) if not hit.is_empty() else 60.0
	if far < 60.0: _lands.append([from + way * (far - 0.05), b.watts])
	var wide: float = b.wide + MillGlare.SPREADS * far; var high: float = b.high + MillGlare.SPREADS * far; var most := maxf(wide, high)
	l.transform = Transform3D(Basis(b.side, b.up, -way) if (b.side as Vector3).cross(b.up).dot(-way) > 0.0 else Basis(-(b.side as Vector3), b.up, -way), from); l.spot_angle = clampf(rad_to_deg(atan(most * 0.5 / 0.70 / far)), 0.5, 60.0); l.light_energy = BRIGHT * minf(2.0, b.watts / MillGlare.spread(b, far) / MillGlare.SUN * 1.6)
