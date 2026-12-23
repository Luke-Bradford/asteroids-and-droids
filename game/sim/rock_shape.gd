class_name RockShape
extends RefCounted
## The form of an asteroid as a height for every direction, used both to draw it and to
## work out exactly where a laser lands on it.

const RINGS := 64
const COLUMNS := 128
const VARIANTS := 6

static var _cache: Dictionary[int, RockShape] = {}

var heights := PackedFloat32Array()
var shades := PackedFloat32Array()
var stretch := Vector3.ONE
## The largest distance from the centre to the surface, for a rock of radius 1.
var reach := 0.0


static func variant(index: int) -> RockShape:
	var k := posmod(index, VARIANTS)
	if not _cache.has(k):
		_cache[k] = RockShape.new(k * 5 + 3)
	return _cache[k]


func _init(seed_value: int) -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = seed_value
	var broad := FastNoiseLite.new(); broad.seed = seed_value; broad.frequency = 0.75; broad.fractal_octaves = 3
	var fine := FastNoiseLite.new(); fine.seed = seed_value + 7; fine.frequency = 2.6; fine.fractal_octaves = 5
	fine.fractal_type = FastNoiseLite.FRACTAL_RIDGED
	var craters: Array[Vector4] = []
	for k in 24:
		var dir := _random_dir(rng)
		craters.append(Vector4(dir.x, dir.y, dir.z, 0.07 + 0.3 * pow(rng.randf(), 2.5)))
	var cuts: Array[Plane] = []
	for k in 7:
		cuts.append(Plane(_random_dir(rng), rng.randf_range(0.74, 0.96)))
	stretch = Vector3(rng.randf_range(0.85, 1.25), rng.randf_range(0.7, 0.95), rng.randf_range(0.85, 1.15))
	for r in RINGS + 1:
		for c in COLUMNS:
			var d := direction(r, c)
			var h := 1.0 + broad.get_noise_3dv(d) * 0.5
			for cut in cuts:
				var facing := d.dot(cut.normal)
				if facing > 0.0: h = minf(h, lerpf(h, cut.d / facing, 0.85))
			var rough := fine.get_noise_3dv(d)
			h += rough * 0.055
			var hollow := 0.0
			for k in craters:
				var gap := acos(clampf(d.dot(Vector3(k.x, k.y, k.z)), -1.0, 1.0)) / k.w
				if gap < 1.5:
					h += k.w * (0.34 * (minf(gap * gap, 1.0) - 1.0) + 0.1 * exp(-pow((gap - 1.05) * 6.0, 2.0)))
					hollow = maxf(hollow, 1.0 - gap)
			heights.append(h)
			shades.append(clampf(0.62 - hollow * 0.18 + rough * 0.12, 0.1, 1.0))
			reach = maxf(reach, (d * h * stretch).length())


static func _random_dir(rng: RandomNumberGenerator) -> Vector3:
	return Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized()


static func direction(ring: int, column: int) -> Vector3:
	var theta := PI * ring / RINGS; var phi := TAU * column / COLUMNS
	return Vector3(sin(theta) * cos(phi), cos(theta), sin(theta) * sin(phi))


## Surface height in a direction, smoothed between samples.
func height(d: Vector3) -> float:
	var r := clampf(acos(clampf(d.y, -1.0, 1.0)) / PI * RINGS, 0.0, RINGS - 0.0001)
	var c := fposmod(atan2(d.z, d.x) / TAU, 1.0) * COLUMNS
	var r0 := int(r); var c0 := int(c) % COLUMNS; var c1 := (c0 + 1) % COLUMNS
	var top := lerpf(heights[r0 * COLUMNS + c0], heights[r0 * COLUMNS + c1], c - int(c))
	var low := lerpf(heights[(r0 + 1) * COLUMNS + c0], heights[(r0 + 1) * COLUMNS + c1], c - int(c))
	return lerpf(top, low, r - r0)


## The point on the surface in a direction, for a rock of radius 1.
func surface(d: Vector3) -> Vector3:
	return d * height(d) * stretch


## Distance along a ray to the surface of a rock of radius 1 at the origin, or -1.
func raycast(from: Vector3, dir: Vector3) -> float:
	var b := from.dot(dir); var q := b * b - (from.length_squared() - reach * reach)
	if q < 0.0: return -1.0
	var near := maxf(-b - sqrt(q), 0.0); var far := -b + sqrt(q)
	if far <= 0.0: return -1.0
	var before := near
	for k in 65:
		var t := lerpf(near, far, k / 64.0)
		if _inside(from + dir * t):
			var low := before; var high := t
			for step in 10:
				var mid := (low + high) * 0.5
				if _inside(from + dir * mid): high = mid
				else: low = mid
			return high
		before = t
	return -1.0


func _inside(p: Vector3) -> bool:
	var q := p / stretch
	var length := q.length()
	return length < 0.0001 or length < height(q / length)
