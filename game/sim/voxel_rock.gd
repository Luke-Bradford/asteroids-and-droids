class_name VoxelRock
extends RefCounted
## One asteroid as solid matter: a grid saying how deep inside the rock each point is and
## what it is made of. Everything reads the same grid, so what is cut away is gone for the
## laser, the lidar, the scales and the eye alike.
##
## Points are in the rock's own space, in metres from its centre.

const N := 81                 # points along each side of an asteroid
const BLOCK := 16             # cells to a side in one piece of mesh
const BLOCKS := 5
const ROOM := 1.34            # how far the grid reaches past the radius
const BARE := 0
const KINDS: Array[String] = ["gravel", "iron", "nickel", "crystal"]
## What a cubic metre weighs, in tonnes.
const WEIGHT: Array[float] = [2.6, 7.4, 8.1, 3.0]
const TINT: Array[Color] = [Color(0, 0, 0), Color(1, 0, 0), Color(0, 1, 0), Color(0, 0, 1)]  # how a mesh marks each kind

var radius := 40.0
var cell := 2.0
var depth := PackedFloat32Array()     # metres inside the surface; below zero is space
var ore := PackedByteArray()
## What has been cut: 255 where untouched, else the depth left, for saving.
var worn := PackedByteArray()
## Blocks whose surface has changed since it was last drawn.
var dirty: Dictionary[Vector3i, bool] = {}
## Points along each side of this grid. A whole asteroid is a cube of them; a piece of ground need not be.
var wide := Vector3i(N, N, N)
var _half := Vector3.ONE * (N - 1) * 0.5


## An empty grid of another shape, for whoever fills it in.
static func blank(size: Vector3i, each: float) -> VoxelRock:
	var r := VoxelRock.new(); r.wide = size; r.cell = each; r._half = Vector3(size - Vector3i.ONE) * 0.5; r.radius = r._half.length() * each; return r


func blocks() -> Vector3i: return (wide - Vector3i(2, 2, 2)) / BLOCK + Vector3i.ONE
func count() -> int: return wide.x * wide.y * wide.z


## `make` is {seed, radius, kind, build: "solid", "rubble" or "hollow", rich 0-1}.
static func generate(make: Dictionary) -> VoxelRock:
	var r := VoxelRock.new(); r.radius = make.radius; r.cell = make.radius * 2.0 * ROOM / (N - 1);
	var rng := RandomNumberGenerator.new(); rng.seed = make.seed
	r.depth.resize(N * N * N); r.ore.resize(N * N * N)
	var lumps := _noise(make.seed, 0.016 * 40.0 / make.radius * r.cell, 3); var grit := _noise(make.seed + 1, 0.07 * r.cell, 2); var veins := _noise(make.seed + 2, 0.034 * r.cell, 2)
	var a := lumps.get_image_3d(N, N, N, false, false); var b := grit.get_image_3d(N, N, N, false, false); var c := veins.get_image_3d(N, N, N, false, false)
	var long := Vector3(rng.randf_range(0.72, 1.0), rng.randf_range(0.62, 0.9), rng.randf_range(0.8, 1.12)); var turn := Basis.from_euler(Vector3(rng.randf(), rng.randf(), rng.randf()) * TAU)
	# Old impacts: bowls bitten out of the outside.
	var bowls: Array[Vector4] = []
	for k in rng.randi_range(4, 9): var dir := Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized(); var wide: float = make.radius * rng.randf_range(0.14, 0.5); var at: Vector3 = dir * (make.radius * 0.86 + wide * 0.62); bowls.append(Vector4(at.x, at.y, at.z, wide))
	# Rubble is boulders leaning on each other; a hollow rock has a void somewhere inside.
	var balls: Array[Vector4] = []
	if make.build == "rubble":
		for k in 26: var p: Vector3 = turn * (Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized() * make.radius * 0.66 * pow(rng.randf(), 0.4) * long); balls.append(Vector4(p.x, p.y, p.z, make.radius * rng.randf_range(0.2, 0.42)))
	var void_at: Vector3 = Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized() * make.radius * 0.18
	var main := KINDS.find(make.kind); var other := 1 + rng.randi() % 3; var cut: int = int(lerpf(20.0, 11.0, make.get("rich", 0.5)))
	var inverse := turn.transposed(); var i := 0; var grain: float = make.radius * 0.30; var fine: float = make.radius * 0.05
	for z in N:
		var da := a[z].get_data(); var db := b[z].get_data(); var dc := c[z].get_data(); var j := 0; var hole := 1e9
		for y in N:
			for x in N:
				var p := (Vector3(x, y, z) - r._half) * r.cell; var d: float
				if balls.is_empty(): d = make.radius - ((inverse * p) / long).length()
				else:
					d = -1e9
					for s in balls: d = maxf(d, s.w - Vector3(p.x - s.x, p.y - s.y, p.z - s.z).length())
				if d > -make.radius * 0.5:
					d += (da[j] / 127.5 - 1.0) * grain + (db[j] / 127.5 - 1.0) * fine
					for s in bowls: d = minf(d, Vector3(p.x - s.x, p.y - s.y, p.z - s.z).length() - s.w)
					if make.build == "hollow": hole = (p - void_at).length() - make.radius * 0.46; d = minf(d, hole)
				r.depth[i] = d
				if hole < make.radius * 0.07 and hole > -r.cell: r.ore[i] = 3; hole = 1e9; i += 1; j += 1; continue
				# Ore lies in sheets where the noise crosses its middle, so a vein can be followed.
				var v := absi(dc[j] - 128)
				r.ore[i] = main if v < cut and main > 0 else (other if absi(dc[j] - 188) < cut / 4 else BARE)
				i += 1; j += 1
	r._settle(); return r


static func _noise(s: int, f: float, octaves: int) -> FastNoiseLite:
	var n := FastNoiseLite.new(); n.seed = s; n.frequency = f; n.fractal_octaves = octaves; n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; return n


func depth_at(p: Vector3) -> float:
	var g := p / cell + _half; var nx := wide.x; var nxy := nx * wide.y
	var x := int(g.x); var y := int(g.y); var z := int(g.z)
	if g.x < 0.0 or g.y < 0.0 or g.z < 0.0 or x >= nx - 1 or y >= wide.y - 1 or z >= wide.z - 1: return -maxf(cell, p.length() - radius * ROOM)
	var fx := g.x - x; var fy := g.y - y; var i := x + nx * y + nxy * z; var k := i + nxy
	return lerpf(lerpf(lerpf(depth[i], depth[i + 1], fx), lerpf(depth[i + nx], depth[i + nx + 1], fx), fy), lerpf(lerpf(depth[k], depth[k + 1], fx), lerpf(depth[k + nx], depth[k + nx + 1], fx), fy), g.z - z)


func ore_at(p: Vector3) -> int:
	var g := (p / cell + _half).round()
	if g.x < 0 or g.y < 0 or g.z < 0 or g.x >= wide.x or g.y >= wide.y or g.z >= wide.z: return BARE
	return ore[int(g.x) + wide.x * (int(g.y) + wide.y * int(g.z))]


## How far along a line the surface is, or -1.
func raycast(from: Vector3, dir: Vector3, reach := 1e9) -> float:
	var out := radius * ROOM * 1.05; var b := from.dot(dir); var c := from.length_squared() - out * out; var h := b * b - c
	if h < 0.0: return -1.0
	var t := maxf(0.0, -b - sqrt(h)); var end := minf(reach, -b + sqrt(h)); var was := t
	while t < end:
		var d := depth_at(from + dir * t)
		if d >= 0.0:
			for k in 4:
				var mid := (was + t) * 0.5
				if depth_at(from + dir * mid) >= 0.0: t = mid
				else: was = mid
			return t
		was = t; t += maxf(cell * 0.5, -d * 0.6)
	return -1.0


## The mesh of one block of cells, by surface nets: one point in each cell the surface
## passes through, joined across every edge it crosses. Safe to call from a thread.
func mesh_block(bx: int, by: int, bz: int) -> Array:
	var pts := PackedVector3Array(); var nrm := PackedVector3Array(); var col := PackedColorArray(); var ids := PackedInt32Array()
	var nx := wide.x; var x0 := bx * BLOCK; var y0 := by * BLOCK; var z0 := bz * BLOCK
	var x1 := mini(x0 + BLOCK - 1, wide.x - 2); var y1 := mini(y0 + BLOCK - 1, wide.y - 2); var z1 := mini(z0 + BLOCK - 1, wide.z - 2)
	# One cell of overlap on the low side, so blocks meet without a seam.
	x0 = maxi(0, x0 - 1); y0 = maxi(0, y0 - 1); z0 = maxi(0, z0 - 1)
	var wx := x1 - x0 + 1; var wy := y1 - y0 + 1; var at := PackedInt32Array(); at.resize(wx * wy * (z1 - z0 + 1)); at.fill(-1)
	var nxy := nx * wide.y; var q := 0; var d := depth
	for z in range(z0, z1 + 1):
		for y in range(y0, y1 + 1):
			var i := x0 + nx * y + nxy * z
			var l0 := d[i] > 0.0; var l1 := d[i + nx] > 0.0; var l2 := d[i + nxy] > 0.0; var l3 := d[i + nxy + nx] > 0.0
			for x in range(x0, x1 + 1):
				var h0 := d[i + 1] > 0.0; var h1 := d[i + nx + 1] > 0.0; var h2 := d[i + nxy + 1] > 0.0; var h3 := d[i + nxy + nx + 1] > 0.0
				if not (l0 == l1 and l0 == l2 and l0 == l3 and l0 == h0 and l0 == h1 and l0 == h2 and l0 == h3):
					var v0 := d[i]; var v1 := d[i + 1]; var v2 := d[i + nx]; var v3 := d[i + nx + 1]; var v4 := d[i + nxy]; var v5 := d[i + nxy + 1]; var v6 := d[i + nxy + nx]; var v7 := d[i + nxy + nx + 1]
					var p := Vector3.ZERO; var n := 0
					if l0 != h0: p += Vector3(v0 / (v0 - v1), 0, 0); n += 1
					if l1 != h1: p += Vector3(v2 / (v2 - v3), 1, 0); n += 1
					if l2 != h2: p += Vector3(v4 / (v4 - v5), 0, 1); n += 1
					if l3 != h3: p += Vector3(v6 / (v6 - v7), 1, 1); n += 1
					if l0 != l1: p += Vector3(0, v0 / (v0 - v2), 0); n += 1
					if h0 != h1: p += Vector3(1, v1 / (v1 - v3), 0); n += 1
					if l2 != l3: p += Vector3(0, v4 / (v4 - v6), 1); n += 1
					if h2 != h3: p += Vector3(1, v5 / (v5 - v7), 1); n += 1
					if l0 != l2: p += Vector3(0, 0, v0 / (v0 - v4)); n += 1
					if h0 != h2: p += Vector3(1, 0, v1 / (v1 - v5)); n += 1
					if l1 != l3: p += Vector3(0, 1, v2 / (v2 - v6)); n += 1
					if h1 != h3: p += Vector3(1, 1, v3 / (v3 - v7)); n += 1
					at[q] = pts.size(); pts.append((Vector3(x, y, z) - _half + p / n) * cell)
					nrm.append(-Vector3(v1 + v3 + v5 + v7 - v0 - v2 - v4 - v6, v2 + v3 + v6 + v7 - v0 - v1 - v4 - v5, v4 + v5 + v6 + v7 - v0 - v1 - v2 - v3).normalized())
					# The mix of ores in the solid corners, so a vein has a soft edge.
					var mix := Color(0, 0, 0); var solid := 0
					if v0 > 0.0: mix += TINT[ore[i]]; solid += 1
					if v1 > 0.0: mix += TINT[ore[i + 1]]; solid += 1
					if v2 > 0.0: mix += TINT[ore[i + nx]]; solid += 1
					if v3 > 0.0: mix += TINT[ore[i + nx + 1]]; solid += 1
					if v4 > 0.0: mix += TINT[ore[i + nxy]]; solid += 1
					if v5 > 0.0: mix += TINT[ore[i + nxy + 1]]; solid += 1
					if v6 > 0.0: mix += TINT[ore[i + nxy + nx]]; solid += 1
					if v7 > 0.0: mix += TINT[ore[i + nxy + nx + 1]]; solid += 1
					col.append(mix / solid)
				l0 = h0; l1 = h1; l2 = h2; l3 = h3; i += 1; q += 1
	# Join the four cells round each crossed edge. Edges on the low overlap belong to the
	# block before.
	var row := wx; var slab := wx * wy
	for z in range(z0 + 1, z1 + 1):
		for y in range(y0 + 1, y1 + 1):
			for x in range(x0 + 1, x1 + 1):
				var c := (x - x0) + row * ((y - y0) + wy * (z - z0))
				if at[c] < 0: continue
				var i := x + nx * y + nxy * z; var inside := d[i] > 0.0
				if inside != (d[i + 1] > 0.0): _quad(ids, at[c], at[c - row], at[c - row - slab], at[c - slab], inside)
				if inside != (d[i + nx] > 0.0): _quad(ids, at[c], at[c - slab], at[c - slab - 1], at[c - 1], inside)
				if inside != (d[i + nxy] > 0.0): _quad(ids, at[c], at[c - 1], at[c - 1 - row], at[c - row], inside)
	if ids.is_empty(): return []
	var out := []; out.resize(Mesh.ARRAY_MAX); out[Mesh.ARRAY_VERTEX] = pts; out[Mesh.ARRAY_NORMAL] = nrm; out[Mesh.ARRAY_COLOR] = col; out[Mesh.ARRAY_INDEX] = ids
	return out


func _quad(ids: PackedInt32Array, a: int, b: int, c: int, e: int, flip: bool) -> void:
	if a < 0 or b < 0 or c < 0 or e < 0: return
	if flip: ids.append_array([a, c, b, a, e, c])
	else: ids.append_array([a, b, c, a, c, e])


# --- cutting -----------------------------------------------------------------

## Take a ball out of the rock. Returns cubic metres removed of each kind, as in KINDS.
func carve(at: Vector3, r: float) -> PackedFloat32Array:
	var got := PackedFloat32Array([0, 0, 0, 0]); var g := at / cell + _half; var far := r / cell + 1.0; var top := wide - Vector3i.ONE
	var lo := Vector3i((g - Vector3.ONE * far).ceil()).clamp(Vector3i.ZERO, top); var hi := Vector3i((g + Vector3.ONE * far).floor()).clamp(Vector3i.ZERO, top); var hit := false; var each := cell * cell * cell
	for z in range(lo.z, hi.z + 1):
		for y in range(lo.y, hi.y + 1):
			for x in range(lo.x, hi.x + 1):
				var i := x + wide.x * (y + wide.y * z); var d := (Vector3(x, y, z) - g).length() * cell - r; var was := depth[i]
				if d >= was: continue
				if was > 0.0: got[ore[i]] += each * (clampf(was / cell + 0.5, 0.0, 1.0) - clampf(d / cell + 0.5, 0.0, 1.0))
				_set_depth(i, d); hit = true
	if hit: _touch(lo, hi)
	return got


func _set_depth(i: int, d: float) -> void:
	depth[i] = d
	if worn.is_empty(): worn.resize(count()); worn.fill(255)
	worn[i] = clampi(roundi((d / cell + 2.0) * 63.0), 0, 254)


func _touch(lo: Vector3i, hi: Vector3i) -> void:
	var a := (lo - Vector3i.ONE * 2).clamp(Vector3i.ZERO, wide - Vector3i.ONE * 2) / BLOCK; var b := (hi + Vector3i.ONE).clamp(Vector3i.ZERO, wide - Vector3i.ONE * 2) / BLOCK
	for z in range(a.z, b.z + 1):
		for y in range(a.y, b.y + 1):
			for x in range(a.x, b.x + 1): dirty[Vector3i(x, y, z)] = true


## Groups of points no longer joined to the main body, each a list of grid indices. Takes
## the depths as an argument so that a thread can work on them while cutting goes on.
static func loose(from: PackedFloat32Array, wide := Vector3i(N, N, N)) -> Array[PackedInt32Array]:
	var seen := PackedByteArray(); seen.resize(from.size()); var groups: Array[PackedInt32Array] = []; var steps := PackedInt32Array([1, -1, wide.x, -wide.x, wide.x * wide.y, -wide.x * wide.y]); var most := 0
	for start in from.size():
		if from[start] <= 0.0 or seen[start] == 1: continue
		var group := PackedInt32Array([start]); seen[start] = 1; var at := 0
		while at < group.size():
			var i := group[at]; at += 1
			for s in steps:
				var j := i + s
				# The rock never reaches the grid's edge, so a step cannot wrap round it.
				if j >= 0 and j < from.size() and from[j] > 0.0 and seen[j] == 0: seen[j] = 1; group.append(j)
		groups.append(group)
		if group.size() > groups[most].size(): most = groups.size() - 1
	if not groups.is_empty(): groups.remove_at(most)
	return groups


## The same, looking only near a place. Whatever reaches the edge of where it looks is taken to be held.
func loose_near(at: Vector3, reach: float) -> Array[PackedInt32Array]:
	var g := at / cell + _half; var top := wide - Vector3i.ONE; var lo := Vector3i((g - Vector3.ONE * reach / cell).floor()).clamp(Vector3i.ZERO, top); var hi := Vector3i((g + Vector3.ONE * reach / cell).ceil()).clamp(Vector3i.ZERO, top)
	var seen := {}; var groups: Array[PackedInt32Array] = []; var nxy := wide.x * wide.y
	for z in range(lo.z, hi.z + 1):
		for y in range(lo.y, hi.y + 1):
			for x in range(lo.x, hi.x + 1):
				var start := x + wide.x * y + nxy * z
				if depth[start] <= 0.0 or seen.has(start): continue
				var group := PackedInt32Array([start]); var spots: Array[Vector3i] = [Vector3i(x, y, z)]; seen[start] = true; var k := 0; var held := false
				while k < spots.size():
					var p := spots[k]; k += 1
					if p.x == lo.x or p.y == lo.y or p.z == lo.z or p.x == hi.x or p.y == hi.y or p.z == hi.z: held = true
					for s: Vector3i in [Vector3i.RIGHT, Vector3i.LEFT, Vector3i.UP, Vector3i.DOWN, Vector3i.FORWARD, Vector3i.BACK]:
						var q := p + s; if q.x < lo.x or q.y < lo.y or q.z < lo.z or q.x > hi.x or q.y > hi.y or q.z > hi.z: continue
						var j := q.x + wide.x * q.y + nxy * q.z
						if depth[j] > 0.0 and not seen.has(j): seen[j] = true; group.append(j); spots.append(q)
				if not held: groups.append(group)
	return groups


## Take a loose group out of the grid. Returns {at, size, got} for what came away.
func release(group: PackedInt32Array) -> Dictionary:
	var got := PackedFloat32Array([0, 0, 0, 0]); var mid := Vector3.ZERO; var lo := wide; var hi := Vector3i.ZERO; var n := 0; var each := cell * cell * cell
	for i in group:
		if depth[i] <= 0.0: continue
		var g := Vector3i(i % wide.x, i / wide.x % wide.y, i / (wide.x * wide.y)); lo = lo.min(g); hi = hi.max(g); mid += Vector3(g); n += 1; got[ore[i]] += each; _set_depth(i, -cell * 0.5)
	if n == 0: return {}
	_touch(lo, hi); return {"at": (mid / n - _half) * cell, "size": pow(n * each, 1.0 / 3.0), "got": got}


## The same for a grid of any shape: nothing at its edge, and one body only.
func lone() -> void:
	var w := wide; var nxy := w.x * w.y
	for z in w.z: for y in w.y: for x: int in ([0, w.x - 1] if y > 0 and y < w.y - 1 and z > 0 and z < w.z - 1 else range(w.x)): var i := x + w.x * y + nxy * z; depth[i] = minf(depth[i], -cell * 0.5)
	for group in loose(depth, wide): for i in group: depth[i] = -cell * 0.5


## Nothing is left hanging in space beside a new rock, nor touching the edge of its grid.
func _settle() -> void:
	for a in N:
		for b in N:
			for i: int in [a + N * b, a + N * b + N * N * (N - 1), a + N * N * b, a + N * (N - 1) + N * N * b, N * a + N * N * b, N - 1 + N * a + N * N * b]: depth[i] = minf(depth[i], -cell * 0.5)
	for group in loose(depth):
		for i in group: depth[i] = -cell * 0.5


## Cubic metres of each kind still there.
func volumes() -> PackedFloat32Array:
	var out := PackedFloat32Array([0, 0, 0, 0]); var each := cell * cell * cell
	for i in depth.size():
		if depth[i] > 0.0: out[ore[i]] += each
	return out


static func tonnes(volume: PackedFloat32Array) -> float:
	var t := 0.0
	for k in 4: t += volume[k] * WEIGHT[k]
	return t


func normal_at(p: Vector3) -> Vector3:
	var e := cell * 0.6
	return -Vector3(depth_at(p + Vector3(e, 0, 0)) - depth_at(p - Vector3(e, 0, 0)), depth_at(p + Vector3(0, e, 0)) - depth_at(p - Vector3(0, e, 0)), depth_at(p + Vector3(0, 0, e)) - depth_at(p - Vector3(0, 0, e))).normalized()


# --- saving ------------------------------------------------------------------

func cuts() -> String: return "" if worn.is_empty() else Marshalls.raw_to_base64(worn.compress(FileAccess.COMPRESSION_ZSTD))


## Put saved cuts back. False, changing nothing, if the text is not cuts.
func restore(text: String) -> bool:
	if text == "": return true
	var raw := Marshalls.base64_to_raw(text)
	if raw.is_empty(): return false
	var out := raw.decompress(count(), FileAccess.COMPRESSION_ZSTD)
	if out.size() != count(): return false
	worn = out
	for i in worn.size():
		if worn[i] != 255: depth[i] = minf(depth[i], (worn[i] / 63.0 - 2.0) * cell)
	return true
