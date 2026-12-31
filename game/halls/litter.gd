class_name Litter
extends RefCounted
## What nobody has swept up: hundreds of small bits thrown down at random, thick round whatever
## made them and thin elsewhere. No two square metres are alike. What has soaked into the floor is the floor's own: tools/deck_plan.py.
## One draw to a kind to a stretch of floor, so a thousand bits cost about what ten do.

const STRETCH := 8.0
const SEEN := 26.0
## Kind: [how many near one source of ore, near one machine, along the walls per stretch, lies flat]
const KINDS := {
	"LitterChip0": [26, 2, 14, false], "LitterChip1": [20, 2, 10, false], "LitterChip2": [22, 2, 12, false],
	"LitterSwarf": [0, 5, 0, false], "LitterNut": [0, 7, 2, true], "LitterOffcut": [0, 5, 1, true],
}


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
		var m := MultiMeshInstance3D.new(); m.multimesh = many; m.material_override = _skin(hall, kind); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.visibility_range_end = SEEN; m.visibility_range_end_margin = 4.0; m.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		hall.add_child(m)


## The small stones of the heaps, each where tools/deck_plan.py put it. They are what makes a spill a spill and not a mat with stones printed on it, so
## they lie close and are seen no further than they can be told apart; `share` of them, where the machine is slow.
const LOOSE := "res://assets/models/decks/loose.bin"
const TOLD_APART := 15.0
static func scree(hall: Hall, share: float) -> void:
	for m in hall.get_meta("scree", []): (m as MultiMeshInstance3D).multimesh.visible_instance_count = int((m as MultiMeshInstance3D).multimesh.instance_count * share)
	if hall.has_meta("scree") or not FileAccess.file_exists(LOOSE): return
	var all := []; var f := FileAccess.open(LOOSE, FileAccess.READ)
	while f.get_position() < f.get_length():
		var at := [f.get_32(), f.get_32(), f.get_32(), f.get_32()]; var kind := "LitterChip%d" % at[2]
		var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; many.mesh = hall.pieces[kind]; many.instance_count = at[3]; many.buffer = f.get_buffer(at[3] * 48).to_float32_array(); many.visible_instance_count = int(at[3] * share)
		var m := MultiMeshInstance3D.new(); m.multimesh = many; m.material_override = _skin(hall, kind); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.visibility_range_end = TOLD_APART; m.visibility_range_end_margin = 3.0; m.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		hall.add_child(m); all.append(m)
	hall.set_meta("scree", all)


## Stones are made of what the heaps are, tools/blender/decks.py; what fell from people's hands has rusted for a hundred years.
static func _skin(hall: Hall, kind: String) -> Material:
	var place: Fitted = hall.dressed["LitterChip0"]; return place.clad(kind, "dk_chip") if "Chip" in kind else place.of("dk_scrap", "heaps", 1.0)
