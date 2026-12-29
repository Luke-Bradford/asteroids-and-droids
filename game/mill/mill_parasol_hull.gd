class_name MillParasolHull
extends Node3D
## The Parasol from outside: a black round thing with a burning rim, seen from the ship that lies in its shadow, and the ship seen from her deck.
## It is also what the sky is like at the Bright, for the sun there is right aft, behind her, and only the tear lets any of it by. Built when the
## ship first makes for her, or somebody comes to her. Plain so far.

## Within this all of her is drawn; beyond, she is a speck.
const FULL := 6000.0
## Which way sunlight goes there, as the ship sees it; how much more of it there is than at Earth, that far in; and the most of it that eyes
## can tell apart, having shut themselves down as far as they go. On the walk there is never much: her own deck and ward are in the way.
const DOWN := Vector3(0, 0, -1)
const MORE := 11.0
const BLINDS := 2.4
## How little is let by where nothing is, so that nothing is ever divided by nothing.
const LEAST := 0.004
## What of the ship there is to be lit: the eye may be far out to one side of her, in the full of it, and she still in the dark.
const HULL := AABB(Vector3(-56, -40, -350), Vector3(82, 60, 900))
## How far beyond her end the light that falls on the eye is all that counts.
const PAST := 60.0
## The light comes along the ship and hardly touches the walk, but whatever faces it is struck so hard that the rest is lit from that: how
## much, and which way. And for how long afterwards plates that have been warmed go on ticking, in seconds, and how often at first.
const WASH := 5.0
const WASHES := Vector3(-0.45, -0.38, -0.81)
const TICKS := 40.0
const OFTEN := 0.7

var game: MillGame
## How much of the sun the ship has, just now, against what she has anywhere else.
var lets := 1.0
var _built := false
var _all := Node3D.new()
var _her := Node3D.new()
var _shade := Node3D.new()
var _skin: MeshInstance3D
var _speck: MeshInstance3D
var _ship: Harrow
var _sun := Basis.IDENTITY
var _wash := DirectionalLight3D.new()
var _warm := 0.0
var _next := 0.0
var _is := ""


func setup(g: MillGame) -> void:
	game = g; _sun = g.sun.basis; add_child(_all); _all.add_child(_her); _her.add_child(_shade); visible = false; var ball := SphereMesh.new(); ball.radius = 30.0; ball.height = 60.0; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(1.0, 0.93, 0.82) * 1.6
	_speck = MeshInstance3D.new(); _speck.mesh = ball; _speck.material_override = m; _speck.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _speck.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_speck)
	_wash.basis = Basis.looking_at(WASHES.normalized()); _wash.light_color = Color(1.0, 0.95, 0.87); _wash.light_cull_mask = MillRock.SHADE | MillRock.ADRIFT; _wash.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; _wash.light_specular = 0.3; _wash.visible = false; add_child(_wash)


func _put(mesh: Mesh, at: Vector3, paint: Material, on: Node3D, turn := Vector3.ZERO) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.position = at; m.rotation = turn; m.material_override = paint; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; on.add_child(m); return m
func _drum(wide: float, long: float) -> CylinderMesh: var c := CylinderMesh.new(); c.top_radius = wide; c.bottom_radius = wide; c.height = long; c.radial_segments = 32; return c


## What hangs behind her deck, where only the dark sees it; and over the deck, for those who are not on it, the shade.
func _build() -> void:
	_built = true; var pale := Hall.paint("liner", true, 0.15, false); var dark := Hall.paint("frame", true, 0.15, false)
	for r: Array in [[4.2, 34.0, Vector3(4, -18, 0)], [2.6, 30.0, Vector3(-3, -20, 9)], [2.6, 30.0, Vector3(-3, -20, -9)]]: _put(_drum(r[0], r[1]), r[2], pale, _all)
	for k in 4: _put(_drum(3.4, 26.0), Vector3(20 + 7.4 * (k % 2), -5.2 - 7.4 * floorf(k / 2.0), -2.0), pale, _all, Vector3(PI * 0.5, 0, 0))
	var bell := CylinderMesh.new(); bell.top_radius = 1.2; bell.bottom_radius = 4.4; bell.height = 7.0; _put(bell, Vector3(4, -40, 0), dark, _all); var slab := BoxMesh.new(); slab.size = Vector3(52, 1.6, 44); _put(slab, Vector3(17.3, -1.1, -4), dark, _all)
	var house := BoxMesh.new(); house.size = Vector3(7.7, 3.3, 38.3); _put(house, Vector3(39.85, 1.65, -1.2), pale, _her); _put(_drum(0.45, MillGlare.HIGH), Vector3(0, MillGlare.HIGH * 0.5, 0), pale, _her)
	var p := PlaneMesh.new(); p.size = Vector2.ONE * MillGlare.OVER * 2.0; _skin = _put(p, Vector3(0, MillGlare.HIGH, 0), game.parasol._skin_paint, _shade); game.parasol.told_skin()
	# Only the edge of the film is in the sun, and it is brighter than anything behind it can be.
	var rim := TorusMesh.new(); rim.inner_radius = MillGlare.OVER - 0.05; rim.outer_radius = MillGlare.OVER + 0.05; rim.rings = 128; rim.ring_segments = 4; _put(rim, Vector3(0, MillGlare.HIGH, 0), _speck.material_override, _shade)
	_ship = Harrow.new(game.sim.on.commons); _ship.transform = Transform3D(MillParasol.LIE.inverse(), MillParasol.LIE.inverse() * (MillYards.SHIP - MillParasol.PLACE)); _all.add_child(_ship)


func step() -> void: pass


func show_as(dt: float) -> void:
	var v := game.sim.voyage; var here := game.parasol.here(); var off := v.parasol(); var there := v.here == MillVoyage.INNER; _sky("her" if here else ("lee" if there and not game.yards.here() and not game.kettle.here() else "")); lets = 1.0
	visible = here or not game.yards.here() and not game.kettle.here() and off.length() < MillVoyage.SEEN
	if there and not here:
		# One lamp is the sun for all there is to see, so it has what falls on the ship until she is well behind.
		var at := game.camera.global_position; var on_her := maxf(LEAST, _falls(off, at.clamp(HULL.position, HULL.end))); lets = lerpf(on_her, maxf(LEAST, _falls(off)), smoothstep(0.0, PAST, at.z - HULL.end.z)); game.rock.in_lee(on_her, DOWN); _wash.light_energy = minf(on_her, 1.0) * WASH; _tick(on_her, dt)
	_wash.visible = _is == "lee"
	if not visible: return
	var near := here or off.length() < FULL; if near and not _built: _build()
	transform = Transform3D(Basis.IDENTITY, MillParasol.AT) if here else Transform3D(MillParasol.LIE, MillParasol.PLACE + off); _all.visible = near; _speck.visible = not near
	var eye := game.camera.global_position; var far := position.distance_to(eye); var most := game.camera.far * 0.8
	if far > most: position = eye + (position - eye) * (most / far); basis = basis.scaled(Vector3.ONE * (most / far))
	if not near: return
	# On her deck the room draws what is there, and the shade overhead with it.
	_her.visible = not here; _shade.rotation.y = -game.sim.parasol.glare.turn; game.parasol._skin_paint.set_shader_parameter("turned", game.sim.parasol.glare.turn); _ship.visible = here and there and not v.going(); if _ship.visible: _ship.lit(game.sim.on.commons)


## Metal that has just been in the light: heard through whatever one has hold of, and slower and slower.
func _tick(on_her: float, dt: float) -> void:
	_warm = 1.0 if on_her > 0.2 else maxf(0.0, _warm - dt / TICKS); _next -= dt
	if _warm <= 0.0 or _next > 0.0 or not game.floats.footed: return
	_next = randf_range(0.5, 1.5) * OFTEN / _warm; var at := game.body.position + Vector3(randf_range(-3, 1), randf_range(0, 3), randf_range(-6, 6)); game.air.at("click" if randf() < 0.8 else "knock", at, 0.35 * _warm, randf_range(0.45, 0.8), 9.0)


## How much of the sun gets by her to where one is, aboard the ship, or to somewhere else.
func _falls(off: Vector3, at := game.camera.global_position) -> float: return minf(game.sim.parasol.glare.falls(MillParasol.LIE.inverse() * (at - MillParasol.PLACE - off)) * MORE, BLINDS)


## Where the sun is, and what else is in the sky: in her lee, on her deck, or as it is anywhere else.
func _sky(now: String) -> void:
	if now == _is: return
	# Her deck is in shade wherever else she lies. Here the light comes along it from aft, and nothing stands between.
	if now == "lee": game.sun.light_cull_mask |= MillRock.SHADE
	else: game.sun.light_cull_mask &= ~MillRock.SHADE
	if _is == "lee": game.rock.in_the_open()
	_is = now; var sky := game.world.environment.sky.sky_material as ShaderMaterial; sky.set_shader_parameter("near_planet", now == ""); if now == "": sky.set_shader_parameter("turn", Basis.IDENTITY); game.sun.basis = _sun; return
	# The sky is turned until its sun is where hers is.
	var by := Basis(Quaternion(-DOWN, _sun.z.normalized())); sky.set_shader_parameter("turn", by if now == "lee" else by * MillParasol.LIE); if now == "lee": game.sun.basis = Basis.looking_at(DOWN, Vector3.RIGHT)
