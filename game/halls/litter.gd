class_name Litter
extends RefCounted
## What nobody has swept up: hundreds of small bits thrown down at random, thick round whatever
## made them and thin elsewhere, and stains soaked into the floor. No two square metres are alike.
## One draw to a kind to a stretch of floor, so a thousand bits cost about what ten do.

const STRETCH := 8.0
const SEEN := 26.0
## Kind: [how many near one source of ore, near one machine, along the walls per stretch, lies flat]
const KINDS := {
	"LitterChip0": [26, 2, 14, false], "LitterChip1": [20, 2, 10, false], "LitterChip2": [22, 2, 12, false],
	"LitterSwarf": [0, 16, 1, false], "LitterNut": [0, 7, 2, true], "LitterOffcut": [0, 5, 1, true],
}
static var _stains := {}


## `ore` and `works` are where each comes from: a place, and how far bits fly from it in z.
static func strew(hall: Hall, ore: Array[Vector3], works: Array[Vector3], wide: float, long: float, seed: int) -> void:
	var chance := RandomNumberGenerator.new(); chance.seed = seed; var piles := {}
	var drop := func(kind: String, at: Vector3) -> void:
		if absf(at.x) > wide or at.z < 1.0 or at.z > long - 1.0: return
		var turn := Basis(Vector3.UP, chance.randf() * TAU)
		if not KINDS[kind][3]: turn = turn * Basis.from_euler(Vector3(chance.randf_range(-0.5, 0.5), 0, chance.randf_range(-0.5, 0.5)))
		var big := chance.randf_range(0.55, 1.0) if KINDS[kind][3] or kind == "LitterSwarf" else 0.45 + pow(chance.randf(), 3.0) * 1.7
		var spot := "%s %d" % [kind, int(at.z / STRETCH)]
		if not piles.has(spot): piles[spot] = []
		piles[spot].append(Transform3D(turn.scaled(Vector3.ONE * big), Vector3(at.x, 0.004 + (0.008 * big if "Chip" in kind else 0.0), at.z)))
	for kind: String in KINDS:
		for p in ore: for k: int in KINDS[kind][0]: drop.call(kind, p + Vector3(chance.randfn(0.0, 1.5), 0, chance.randfn(0.0, 1.7)))
		for p in works: for k: int in KINDS[kind][1]: drop.call(kind, p + Vector3(chance.randfn(0.0, 1.1), 0, chance.randfn(0.0, 1.3)))
		for z in int(long / STRETCH): for s: float in [-1.0, 1.0]: for k: int in KINDS[kind][2]: drop.call(kind, Vector3(s * (wide - absf(chance.randfn(0.0, 0.9))), 0, (z + chance.randf()) * STRETCH))
	for spot: String in piles:
		var kind := spot.get_slice(" ", 0); var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; many.mesh = hall.pieces[kind]; many.instance_count = piles[spot].size()
		for k in many.instance_count: many.set_instance_transform(k, piles[spot][k])
		var m := MultiMeshInstance3D.new(); m.multimesh = many; m.material_override = Hall.paint(many.mesh.surface_get_material(0).resource_name, false, 0.6); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.visibility_range_end = SEEN; m.visibility_range_end_margin = 4.0; m.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		hall.add_child(m)
	for p in works:
		for k in 3: _stain(hall, "oil", p + Vector3(chance.randfn(0.0, 1.3), 0, chance.randfn(0.0, 1.5)), chance.randf_range(0.5, 1.9), chance.randf() * TAU)
	for z in int(long / STRETCH):
		for k in 2: _stain(hall, ["soot", "rust"][k], Vector3(chance.randf_range(-wide, wide) * 0.8, 0, (z + chance.randf()) * STRETCH), chance.randf_range(1.2, 3.4), chance.randf() * TAU)


static func _stain(hall: Hall, kind: String, at: Vector3, across: float, turn: float) -> void:
	var d := Decal.new(); d.size = Vector3(across, 0.24, across * 0.8); d.position = at; d.rotation.y = turn; var look := _look(kind, absi(int(at.x * 37.0 + at.z * 13.0)) % KEPT); d.texture_albedo = look[0]; d.texture_orm = look[1]; d.albedo_mix = 0.85; d.upper_fade = 0.1; d.lower_fade = 0.1; d.normal_fade = 0.6; d.cull_mask = 1
	d.distance_fade_enabled = true; d.distance_fade_begin = SEEN; d.distance_fade_length = 6.0; hall.add_child(d)


## How many blots of each kind are made: the first is fresh, each after it older. Oil creeps, dries brown from the rim in, and takes up dust.
const KEPT := 5


## A blot with a ragged edge and a few drips thrown clear of it: its colour, and how it shines.
static func _look(kind: String, which: int) -> Array:
	var key := "%s %d" % [kind, which]; if _stains.has(key): return _stains[key]
	var n := FastNoiseLite.new(); n.seed = absi(key.hash()) % 1000; n.frequency = [0.022, 0.014, 0.030, 0.011, 0.018][which]; n.fractal_octaves = 4; var size := 256; var oil := kind == "oil"; var age := which / float(KEPT - 1) if oil else 1.0
	var col: Color = {"oil": Color(0.012, 0.010, 0.009).lerp(Color(0.055, 0.042, 0.030), age), "soot": Color(0.03, 0.028, 0.027), "rust": Color(0.20, 0.075, 0.025)}[kind]; var most: float = {"oil": lerpf(0.90, 0.42, age), "soot": 0.6, "rust": 0.45}[kind]
	var a := Image.create(size, size, true, Image.FORMAT_RGBA8); var orm := Image.create(size, size, true, Image.FORMAT_RGBA8); var long := [1.0, 1.5, 1.0, 1.9, 1.25][which] as float if oil else 1.0
	for y in size:
		for x in size:
			var by := Vector2(x - size * 0.5, y - size * 0.5) / (size * 0.5); var r := by.length(); var v := 1.0 - Vector2(by.x, by.y * long).length() * 1.15 + n.get_noise_2d(x, y) * 0.75
			var edge := smoothstep(0.24, lerpf(0.36, 0.80, age), v) if oil else smoothstep(0.15, 0.75, v)
			if oil: edge = edge * lerpf(1.0, 0.70 + 0.9 * n.get_noise_2d(x * 2.3 + 400.0, y * 2.3), age) + age * 0.35 * smoothstep(0.20, 0.27, v) * (1.0 - smoothstep(0.27, 0.42, v))
			edge = clampf(edge, 0.0, 1.0) * smoothstep(1.0, 0.86, r); a.set_pixel(x, y, Color(col, edge * most)); orm.set_pixel(x, y, Color(1.0, lerpf(0.16, 0.62, age) if oil else 0.95, 0.0, edge))
	a.generate_mipmaps(); orm.generate_mipmaps(); _stains[key] = [ImageTexture.create_from_image(a), ImageTexture.create_from_image(orm)]; return _stains[key]
