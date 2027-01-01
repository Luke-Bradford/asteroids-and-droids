class_name Commons
extends Hall
## The crew's commons: 28 metres wide, 50 long, 15 high. Modelled by tools/blender/commons.py.

const BAY := 5.0
const BAYS := 10
## The ribs whose lights still work.
const LIT: Array[int] = [1, 4, 5, 8, 9]
## The bays with glass on the left-hand side.
const WINDOWS: Array[int] = [2, 3, 4, 5, 6, 7]
## The bay whose right-hand wall has the way to the crew's lock in it.
const WAY := 1
## The bay whose floor has a length in it that runs back: see MillDeep.
const DOWN := 8
## Where the galley counter stands, and the last door, which the crew welded from the far side.
const COUNTER := Vector3(12.98, 0, 22.5)
const GLINT := 0.02  # of the lamp over that door: the cup at its foot stands full of water, and gives all of it back
const LAST := Vector3(0, 1.5, BAYS * BAY - 0.3)


## What light its strips give: people chose it, to live by.
const WARM: Array = [Color(1.0, 0.90, 0.775), 12.0]
## Those let into the floor are walked over, and were never to dazzle.
const LOW: Array = [Color(1.0, 0.90, 0.775), 2.2]


## Skins, and light in the air. OLD=1 shows it as it was.
## How much of the plain light of a place is left to the skins there, as the rest of what is drawn there has it (MillGame._open_eyes).
const REST := 0.018
## How strongly what the sun throws off the garden's floor counts in the shade, as in the hall (MillHall.SUN_BOUNCE): at its true weight the shade is
## black, for a droid's eye is set for the sunlit floor; from about 20 the shadows go grey and the garden is no longer a dark place.
## It was 12 until the floor had dark tile let into it, which throws a seventh less.
const SUN_BOUNCE := 14.0
## How much stronger the sun is for whoever stands in here than on the hull outside, where an eye is set for it: what it falls on has to be the brightest
## thing in the room after the lamps. And how far eyes open in here, where so much of the room is out of that sun.
const GLASS := 1.35
## And how much of the glare round it is left behind three panes with a coat on each (space/sky.gdshader).
const GLARE := 0.22
const EYES := 1.13
static func baked() -> bool: return not OS.has_environment("OLD")


const SKINS := "res://assets/models/commons_skins/"
## The lamps at the gallery's lip that have gone out, by bay; and which of its lengths has a grille in its ceiling, and which a panel hanging.
const OUT: Array[int] = [5, 7]
const VENTS: Array[int] = [1, 4, 7]
const OPEN: Array[int] = [5, 9]
## The light that comes off everything in here, in the passage and in the crew's lock. And how far on what hangs on no switch of a hall is.
var air: Air
var also := {}
## Is what tools/blender/quarters.py draws here: the wall under the gallery, the galley, the gallery, the ribs and what stands along the wall?
var again := false
## And is what tools/blender/vault.py draws: the floor, the skin between the ribs, the windows with their seats, and the garden's bed? Then not every
## bay is the same: which piece stands in each.
var whole := false
## And is what tools/blender/commons_deck.py draws: the floor, the windows, and what there is to sit on?
var laid := false
const SKIN: Array[String] = ["ShellSolid", "ShellDoor", "ShellOpen", "ShellWindow", "ShellWindowB", "ShellWindowC", "ShellWindowD", "ShellWindowE", "ShellSolidB", "ShellSolid"]
const SEATS: Array[int] = [3, 6]
## The window people liked best: somebody's cup is there yet, and what they were reading.
const READ := 3


## The piece that stands in bay `k`, of the three that have more than one kind.
func _kind(piece: String, k: int) -> String:
	if piece == "Shell": return SKIN[k] if whole else "ShellWindow" if k in WINDOWS else "ShellDoor" if k == WAY else "ShellSolid"
	if piece == "Floor": return "FloorOpen" if k == DOWN else "FloorB" if whole and k % 2 else "Floor"
	return ("SillB" if k == READ else "SillC" if k in [4, 6, 7] else "Sill") if laid else "SillB" if whole and k in SEATS else "Sill"


func build(with_power := true) -> void:
	powered = with_power; tones = {"strip": WARM, "Floor:strip": LOW, "FloorB:strip": LOW, "FloorOpen:strip": LOW}; group = "commons"; _load("res://assets/models/commons/commons.glb")
	if baked():
		if Fitted.made("commons"): dress(Fitted.new("commons", "commons_skins"))
		if ResourceLoader.exists("res://assets/models/quarters/quarters.glb"): dress(Fitted.new("quarters", "quarters")); again = true
		if ResourceLoader.exists("res://assets/models/vault/vault.glb"): dress(Fitted.new("vault", "vault")); whole = true
		if ResourceLoader.exists("res://assets/models/commons_deck/commons_deck.glb"): dress(Fitted.new("commons_deck", "commons_deck")); laid = true
		if again and ResourceLoader.exists("res://assets/models/coats/coats.glb"): dress(Fitted.new("coats", "coats")); _take_down()
		if Air.kept(SKINS): air = Air.new(SKINS, Vector3.ZERO); air.rest = AIR * REST
	# Where the light that comes off things has been worked out, what the strips give is in it, and needs no lamps to stand for it.
	var fakes := powered and not baked()
	# Every other rib is the mirror image of the last, front to back, so that the same lamps have not gone in each.
	for k in BAYS + 1: put("Rib", Vector3(0, 0, k * BAY), 0, false, k in LIT).scale.z = -1.0 if again and k % 2 else 1.0
	if whole: for k in range(2, 9): put("ShellFoot%d" % k, Vector3(0, 0, k * BAY))  # what is screwed to those that stand at a window
	for k in BAYS:
		var z := (k + 0.5) * BAY; put(_kind("Shell", k), Vector3(0, 0, z)); put(_kind("Floor", k), Vector3(0, 0, z)); put("Balcony" if not again else "BalconyVent" if k in VENTS else "BalconyOpen" if k in OPEN else "Balcony", Vector3(13.4, 5.2, z), 180, false, _burns(k))
		if again: put("Wall%d" % k, Vector3(0, 0, z))
		if k == 0: for n: String in COATS: if pieces.has(n): put(n, Vector3(0, 0, z))
		if k > 1: put("Trail%d" % (k % 2), Vector3(13.4, 5.2, z), 180).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # so small and so near the wall that they only smear it
		if fakes and _burns(k): _small(Vector3(10.8, 4.0, z), Color(1.0, 0.80, 0.58), 1.5, 6.0)
		# The strips that hang close over something are lamps too: the light in the air is told a metre apart, which is too far for a shelf.
		if powered and baked() and _burns(k): _under(Vector3(10.68, 4.50, z))
		# Up in the hole where a ceiling panel hangs open: what comes back off that panel, or the plates over it are black.
		if powered and again and k in OPEN: var u := SpotLight3D.new(); u.position = Vector3(11.45, 4.32, z + 0.62); u.rotation_degrees.x = 90; u.spot_angle = 50; u.spot_angle_attenuation = 1.0; u.spot_range = 2.0; u.light_color = WARM[0]; u.light_energy = 0.22; u.light_specular = 0.1; hang(u)
		if powered and again: for b: Array in SHELVES.get(k, []): _shelf(b, z)
		elif powered and baked() and k != WAY: _small(Vector3(13.82, 2.10, z), WARM[0], 0.20, 1.9); (_of("commons").lights.back() as Light3D).light_specular = 0.0
		for s: float in ([-1.0, 1.0] if fakes and k in LIT else []): _small(Vector3(s * 10.5, 8.5, k * BAY + 0.6), Color(0.92, 0.96, 1.0), 0.9, 7.0)
		if k in WINDOWS: MillSolid.like(put(_kind("Sill", k), Vector3(0, 0, z)))
	if laid: put("FloorMix", Vector3.ZERO); MillSolid.like(put("WayRail", Vector3(0, 0, (DOWN + 0.5) * BAY))); _glaze()
	_furniture()
	put("EndOpen", Vector3(0, 0, 0.1)); put("End", Vector3(0, 0, BAYS * BAY - 0.1), 180)
	if again: put("EndOpenLow", Vector3(0, 0, 0.1)); put("EndLow", Vector3(0, 0, BAYS * BAY - 0.1), 180)
	put("Halo", Vector3(0, 10.4, 27)); put("Garden", Vector3(0, 0, 27)); put("Litter", Vector3(0, 0, 27)); put("Creeper", Vector3(0, 0, 27))
	put("PortalFrame", Vector3(0, 0, 0.25)); put("Portal", Vector3(0, 0, BAYS * BAY - 0.25), 180)
	# What they left on purpose, over the counter and on it, and what they did to the last door.
	put("Cups", Vector3(0, 0, COUNTER.z)); put("Kept", COUNTER, -90)
	# The lamp over that door burns whether this room has power or not: it is not this room that feeds it.
	group = ""; put("Weld", Vector3(0, 0, BAYS * BAY - 0.25), 180); _small(LAST + Vector3(0, 1.95, -0.85), Color(1.0, 0.66, 0.36), 2.4, 7.5); (get_child(-1) as Light3D).light_specular = GLINT
	# And down on the step, where the cup stands.
	var step := SpotLight3D.new(); step.position = LAST + Vector3(0.1, 1.9, -1.75); step.rotation_degrees = Vector3(-72, 180, 0); step.spot_angle = 22; step.spot_range = 5; step.spot_angle_attenuation = 1.6; step.light_color = Color(1.0, 0.72, 0.44); step.light_energy = 3.0; step.light_specular = GLINT; step.shadow_enabled = true; hang(step); group = "commons"
	put("FallenPanel", Vector3(3.6, 0, 11.4), 30); put("Hanging", Vector3(3.2, 14.80, 11.6), 0.0 if whole else 20.0)
	if powered:
		if fakes: for k in 6: var a := k * TAU / 6; _small(Vector3(cos(a) * 4.2, 9.6, 27 + sin(a) * 4.2), Color(0.96, 0.98, 1.0), 0.8, 9.0)
		# Wide soft light down onto the floor at either end, which the sun does not reach.
		for z: float in [7.0, 16.0, 43.0]: var f := SpotLight3D.new(); f.position = Vector3(0, 13.8, z); f.rotation_degrees.x = -90; f.spot_angle = 62; f.spot_range = 20; f.spot_attenuation = 0.7; f.light_color = Color(1.0, 0.95, 0.88); f.light_energy = 5.0; f.light_specular = 0.3; hang(f)
		# The two lamps on the frames of the far end: what they throw on the wall they hang on is brighter by them than a metre's step in the air can say.
		if again: for s: float in [-1.0, 1.0]: _small(Vector3(s * 6.38, 5.6, BAYS * BAY - 1.7), WARM[0], 4.0, 8.5)
		var l := SpotLight3D.new(); l.position = Vector3(0, 13.6, 27); l.rotation_degrees.x = -90; l.spot_angle = 50; l.spot_range = 18; l.light_color = Color(0.97, 0.98, 1.0); l.light_energy = 16.0; l.shadow_enabled = true; l.shadow_blur = Hall.SOFT; hang(l)
	var w := SpotLight3D.new(); w.position = Vector3(3.2, 13.0, 11.6); w.rotation_degrees.x = -90; w.spot_angle = 24; w.spot_range = 16; w.light_color = Color(1.0, 0.6, 0.3); w.light_energy = 4.0 if powered else 0.0; hang(w); group = ""


## The coats left by the way in, as tools/blender/coats.py hangs them: on which hook of twelve, and what the one drawn with the wall there is made
## of, which comes down for it.
const COATS := {"Coat0": [2, "crew_rust"], "Coat1": [3, "crew_wool"], "Coat2": [8, "crew_slate"]}
func _take_down() -> void:
	for n: String in COATS: pieces["Wall0"] = Lifted.out_of(pieces["Wall0"], AABB(Vector3(13.25, 0.75, -1.72 + COATS[n][0] * 0.276 - 0.32), Vector3(0.31, 1.25, 0.64)), [COATS[n][1], "strap"] as Array[String], 0.05)[0]


## The strip along the lip of the gallery, turned a little to the wall it lights.
func _under(at: Vector3) -> void:
	var l := SpotLight3D.new(); l.position = at; l.basis = Basis.looking_at(Vector3(0.30, -1, 0), Vector3.BACK); l.spot_angle = 66; l.spot_angle_attenuation = 1.0; l.spot_range = 8.0; l.spot_attenuation = 0.9; l.light_color = WARM[0]; l.light_energy = 3.6; l.light_specular = 0.25; l.light_size = 0.3; hang(l)


## The windows, each of three panes that stand apart. From one a hand pane was taken; two have a blind that stuck where it hung.
const BARE := 5
const BLINDS := {4: "Blind", 6: "BlindB"}
func _glaze() -> void:
	for k in WINDOWS:
		var at := Vector3(0, 0, (k + 0.5) * BAY)
		for m: MeshInstance3D in [put("Window", at), put("HandPaneB" if k == BARE else "HandPane", at)]: m.set_instance_shader_parameter("which", float(k))
		if BLINDS.has(k): put(BLINDS[k], at)
	_told()


## Does one see the sun itself from `at`, in the room's own place, through one of the three panes of a bay and past the rib beside it? The glare round it is the eye's,
## and there is none when it stands behind something. Lengths as in kit/commons_shows.gdshaderinc.
static func sun_seen(at: Vector3) -> bool:
	var to := -Hall.SUN.normalized(); var a := 0.0; var b := 60.0; var power := 1.0 / 0.62
	for k in 14:
		var m := (a + b) * 0.5; var q := at + to * m
		if pow(absf(q.x) / 13.95, power) + pow(maxf(q.y, 0.0) / 14.95, power) < 1.0: a = m
		else: b = m
	var out := at + to * a; if out.x > 0.0 or out.z < 10.0 or out.z > 40.0: return false
	var up := out.y + maxf(out.y - 8.0, 0.0) * maxf(out.y - 8.0, 0.0) * 0.04; var pane := absf(up - 3.07) < 2.2 or absf(up - 7.53) < 2.0 or absf(up - 11.79) < 2.0
	for back: float in [0.0, 0.25, 0.5]: var z := (out - to * back).z; if absf(z - roundf(z / BAY) * BAY) < (0.56 if back == 0.0 else 0.42): return false
	return pane


## What the glass shows of the room's lamps goes with how brightly they burn.
func _told() -> void: if laid: var c: Color = burning().get("commons", Color.BLACK); (dressed["Window"] as Fitted).tell("burns", Vector3(c.r, c.g, c.b))
func light(name: String, on: bool) -> bool:
	var changed := super(name, on); _told(); return changed
func dim(name: String, to: float) -> void: super(name, to); _told()


## Does the lamp at the gallery's lip burn in this bay?
func _burns(k: int) -> bool: return k not in OUT if again else k % 3 != 1


## The strips under a lid of the wall's: from where, how far along the bay, how wide, how strong. A strip a metre long falls off far slower near by
## than a point does: as a point (1.0) it burnt whatever stood a hand's breadth from it white.
const STRIP_FALLS := 0.15
const SHELVES := {2: [[1.37, 2.24, 0.75, 1.0]], 3: [[-0.60, 2.24, 1.2, 2.2]], 4: [[-1.0, 1.96, 1.1, 2.0], [0.8, 1.96, 1.1, 2.0]], 5: [[0.46, 2.24, 0.6, 1.0]], 6: [[0.43, 2.24, 1.0, 1.2]], 9: [[-0.67, 2.28, 1.1, 1.4]]}
func _shelf(b: Array, z: float) -> void:
	var l := SpotLight3D.new(); l.position = Vector3(13.29 if b[1] < 2.0 else 13.60, b[1], z + b[0]); l.basis = Basis.looking_at(Vector3(0.34 if b[1] < 2.0 else 0.28, -1, 0), Vector3.BACK); l.spot_angle = 74; l.spot_angle_attenuation = 0.8; l.spot_range = 1.2 + b[2]; l.spot_attenuation = STRIP_FALLS; l.light_color = WARM[0]; l.light_energy = 0.80 * b[3]; l.light_specular = 0.15; l.light_size = 0.15; hang(l)


## Along the walls and out of the way: a galley under the gallery, planters, benches. All of it is fixed down, so it is solid to its own shape.
func _furniture() -> void:
	if again:
		for d: Array in [["Counter", COUNTER.x, 4], ["Bench", 12.3, 3], ["Planter", 12.5, 2], ["BenchBare", 12.3, 6], ["PlanterLow", 12.5, 7], ["PlanterLow", -12.5, 1], ["Bench", -12.3, 8], ["Planter", -12.5, 9]]: MillSolid.like(put(d[0], Vector3(d[1], 0, (d[2] + 0.5) * BAY), -90 if d[1] > 0 else 90))
		return
	for d: Array in [["Counter", COUNTER.x, 4, -90], ["Bench", 12.3, 3, 90], ["Planter", 12.5, 2, 90], ["Bench", 12.3, 6, 90], ["Planter", 12.5, 7, 90], ["Planter", -12.5, 1, 90], ["Bench", -12.3, 8, 90], ["Planter", -12.5, 9, 90]]:
		MillSolid.like(put(d[0], Vector3(d[1], 0, (d[2] + 0.5) * BAY), d[3]))


func probes() -> void:
	for k in 2:
		var p := ReflectionProbe.new(); p.position = Vector3(0, 6, 13 + k * 25); p.size = Vector3(30, 18, 28); p.box_projection = true; p.interior = true; p.max_distance = 60; p.enable_shadows = true; p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; add_child(p)
