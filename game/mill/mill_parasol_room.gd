class_name MillParasolRoom
extends Node3D
## The Parasol as one is aboard her. So far a bare deck, a shed and a door that runs off the sun, to find out what carrying light is like.

## Where one comes to who has stopped.
const WAKES := MillParasol.AT + Vector3(25.2, 0.05, -21.0)
const WARM := Color(1.0, 0.95, 0.88)
## The shaft is one lamp, high over the middle of the tear, going round with it, with a slide in it the shape of the tear. The engine's own sun
## cannot be got through a slit sixty metres up. How high, how much it takes in either way, and how bright full sun is there.
const UP := 120.0
const TAKES := 25.5
const BRIGHT := 14.0
## How a sheet is held: low and before one to send light, or flat overhead.
const LOW := -0.72
const AHEAD := 0.95
const OVERHEAD := 0.34
const FAR := 50.0

var game: MillGame
## Held up against the sun, and not turned to send it.
var shades := false
var _built := false
var _here := false
var _hub := Node3D.new()
var _shaft: SpotLight3D
var _glow: OmniLight3D
var _leaf: AnimatableBody3D
var _sent: Array[SpotLight3D] = []
var _drawn := [-1.0, -1]


func setup(g: MillGame) -> void: game = g; position = MillParasol.AT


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
	_built = true; _solids(); _light()
	var a := Area3D.new(); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = MillParasol.SPACE.size; c.shape = x; a.add_child(c); a.position = MillParasol.SPACE.get_center(); a.priority = 3; a.gravity_space_override = Area3D.SPACE_OVERRIDE_REPLACE; a.gravity = 0.0; a.collision_mask = 2 | 8; a.collision_layer = 0; add_child(a)


func _box(from: Vector3, to: Vector3, paint: String, on: Node3D = self, solid := true) -> MeshInstance3D:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = (to - from).abs(); m.mesh = b; m.position = (from + to) * 0.5; m.material_override = Hall.paint(paint, false, 0.25, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)
	if solid: MillSolid.box(on, b.size, m.position)
	return m


func _solids() -> void:
	for i in 7: for j in 13: if Vector2(24 + i * 3.6, -21.6 + j * 3.6).x < 47: _box(Vector3(22.1 + i * 3.6, -0.25, -23.4 + j * 3.6), Vector3(25.62 + i * 3.6, 0, -19.86 + j * 3.6), "liner" if (i * 3 + j) % 4 else "deck")
	# The shed.
	_box(Vector3(22, 0, -26), Vector3(28.4, 2.7, -25.7), "liner"); _box(Vector3(22, 0, -26), Vector3(22.3, 2.7, -19), "liner"); _box(Vector3(28.1, 0, -26), Vector3(28.4, 2.7, -19), "liner"); _box(Vector3(22, 2.7, -26), Vector3(28.4, 3.0, -19), "frame"); _box(Vector3(22, -0.25, -26), Vector3(28.4, 0, -23.4), "deck")
	# The house, with a way in, under its eave.
	for side: Array in [[-22.0, 7.4], [8.6, 22.0]]: _box(Vector3(44, 0, side[0]), Vector3(44.3, 3.1, side[1]), "liner")
	_box(Vector3(44, 2.2, 7.4), Vector3(44.3, 3.1, 8.6), "liner"); _box(Vector3(42.4, 3.1, -22), Vector3(54.4, 3.5, 22), "frame"); _box(Vector3(44, -0.25, 2), Vector3(54, 0, 14), "deck"); _box(Vector3(53.7, 0, 2), Vector3(54, 3.1, 14), "liner"); for z: float in [2.0, 13.7]: _box(Vector3(44.3, 0, z), Vector3(53.7, 3.1, z + 0.3), "liner")
	for z in 7: _box(Vector3(43.86, 0, -21 + z * 7.0), Vector3(44.0, 3.1, -20.8 + z * 7.0), "frame", self, false)
	_leaf = AnimatableBody3D.new(); _leaf.sync_to_physics = false; add_child(_leaf); _box(Vector3(44.05, 0.02, 7.4), Vector3(44.2, 2.18, 8.6), "accent", _leaf, false); var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(0.15, 2.16, 1.2); c.shape = b; c.position = Vector3(44.12, 1.1, 8.0); _leaf.add_child(c)
	for e: Array in MillParasol.CELLS: var m := _box((e[0] as Vector3) - Vector3(0.0, 0.36, 0.36), (e[0] as Vector3) + Vector3(0.08, 0.36, 0.36), "shadow", self, false); m.position.x = 43.96
	_box(Vector3(33, 0, -4), Vector3(34.4, 1.1, -2.2), "frame"); _box(Vector3(38, 0, 3), Vector3(39.2, 2.3, 4.2), "liner_dark")


func _light() -> void:
	add_child(_hub); var middle := (MillGlare.IN + MillGlare.OUT) * 0.5
	_shaft = SpotLight3D.new(); _shaft.position = Vector3(middle, UP, 0); _shaft.basis = Basis(Vector3.RIGHT, -PI * 0.5); _shaft.light_color = WARM; _shaft.light_energy = BRIGHT; _shaft.spot_attenuation = 0.0; _shaft.spot_angle_attenuation = 0.01; _shaft.spot_range = UP + 30.0; _shaft.spot_angle = rad_to_deg(atan(TAKES / UP)); _shaft.shadow_enabled = true; _shaft.shadow_bias = 0.06; _shaft.shadow_normal_bias = 0.6; _shaft.shadow_blur = 0.6; _hub.add_child(_shaft)
	# From so high up, shadows in sixteen bits are a metre out: while anybody is here they are kept in more.
	# What a pale deck throws back up.
	_glow = OmniLight3D.new(); _glow.position = Vector3(middle, 3.0, 0); _glow.light_color = WARM; _glow.light_energy = 1.1; _glow.omni_range = 24.0; _glow.omni_attenuation = 1.2; _glow.light_specular = 0.0; _hub.add_child(_glow)


## The slide in the lamp: the tear, and whatever holes there are, as they are now.
func _slide() -> void:
	var g := game.sim.parasol.glare; var now := [snappedf(g.laced, 0.01), g.holes.size()]; if now == _drawn: return
	_drawn = now; var i := Image.create(256, 256, true, Image.FORMAT_L8); var middle := (MillGlare.IN + MillGlare.OUT) * 0.5; var was := g.turn; g.turn = 0.0
	for a in 256: for b in 256: i.set_pixel(a, b, Color.WHITE * g._through(Vector2(middle + ((a + 0.5) / 128.0 - 1.0) * TAKES, ((b + 0.5) / 128.0 - 1.0) * TAKES), MillGlare.BLURS * MillGlare.HIGH))
	g.turn = was; i.generate_mipmaps(); _shaft.light_projector = ImageTexture.create_from_image(i)


# --- as it is lived in ------------------------------------------------------------------------------

func step(_dt: float) -> void:
	if not _built and anybody(): _build()
	if not anybody(): return
	# Where sheets are, the rules are told each step, for light is that quick.
	for id: int in game.things: var t: MillItem = game.things[id]; if t.kind == MillParasol.FOIL and game.sim.items[id].where == "world" and not game.follows(): game.sim.items[id].at = t.position; game.sim.items[id].turn = t.quaternion.normalized()
	_leaf.position.z = 1.18 * smoothstep(0.0, 1.0, game.sim.parasol.door)


## Let go of where nothing falls, a sheet stays as it was held.
func parted(t: MillItem) -> void: if t.kind == MillParasol.FOIL and MillParasol.within(t.position): t.linear_velocity = Vector3.ZERO; t.angular_velocity = Vector3.ZERO


func show_as(_dt: float) -> void:
	var now := here(); if now != _here: _here = now; game.sun.visible = not now; get_viewport().positional_shadow_atlas_16_bits = not now; game.rock.visible = not now; game.boats.visible = not now
	visible = _built and anybody(); if not visible: return
	var g := game.sim.parasol.glare; _slide(); _hub.rotation.y = -g.turn; var sent := g.beams(); while _sent.size() < sent.size(): _sent.append(_beam())
	for k in _sent.size(): _sent[k].visible = k < sent.size(); if k < sent.size(): _aim(_sent[k], sent[k])
	_glow.light_energy = 1.1 * (1.0 - g.laced)


func _beam() -> SpotLight3D:
	var l := SpotLight3D.new(); l.light_color = WARM; l.spot_attenuation = 0.0; l.spot_angle_attenuation = 0.01; l.spot_range = 60.0; l.shadow_enabled = true; l.shadow_bias = 0.03; l.light_projector = _creased(); add_child(l); return l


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
	var wide: float = b.wide + MillGlare.SPREADS * far; var high: float = b.high + MillGlare.SPREADS * far; var most := maxf(wide, high)
	l.transform = Transform3D(Basis(b.side, b.up, -way) if (b.side as Vector3).cross(b.up).dot(-way) > 0.0 else Basis(-(b.side as Vector3), b.up, -way), from); l.spot_angle = clampf(rad_to_deg(atan(most * 0.5 / 0.70 / far)), 0.5, 60.0); l.light_energy = BRIGHT * minf(2.0, b.watts / MillGlare.spread(b, far) / MillGlare.SUN * 1.6)
