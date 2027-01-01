class_name MillBears
extends Decal
## The dark under a droid that goes about: deep where a wheel or a foot bears, faint under the rest of it. No lamp in a hall is near enough to draw it,
## and without it what weighs two tonnes looks as if it hung a hand off the floor.

const DOTS := 192
const RIM := 0.12
const INK := Color(0.004, 0.004, 0.005)
## How far up and down from the floor it is laid.
const DEEP := 0.10


## Where each foot bears, how far it reaches from there either way, the whole of what is over them, and how much shade that gives by itself.
static func under(feet: Array[Vector2], foot: Vector2, over: Rect2, gives: float) -> MillBears:
	var d := MillBears.new(); var all := over.grow(RIM * 2.0); d.texture_albedo = _drawn(feet, foot, over, gives, all); d.size = Vector3(all.size.x, DEEP * 2.0, all.size.y); d.position = Vector3(all.get_center().x, 0.0, all.get_center().y)
	d.normal_fade = 0.7; d.upper_fade = 0.02; d.lower_fade = 0.6; d.cull_mask = 1 | Hall.UNDERFOOT; d.distance_fade_enabled = true; d.distance_fade_begin = 40.0; d.distance_fade_length = 10.0; return d


## How much light is left at a place: 1 where there is none of it.
static func left(p: Vector2, feet: Array[Vector2], foot: Vector2, over: Rect2, gives: float) -> float:
	var off := ((p - over.get_center()).abs() - over.size * 0.5).max(Vector2.ZERO).length(); var in_ := (over.size * 0.5 - (p - over.get_center()).abs()); var light := 1.0 - gives * smoothstep(RIM * 2.0, 0.0, off) * smoothstep(-RIM, RIM * 2.5, minf(in_.x, in_.y))
	for f in feet: var d := ((p - f).abs() - foot).max(Vector2.ZERO).length(); light *= 1.0 - 0.86 * exp(-pow(d / 0.07, 1.6)) - 0.13 * exp(-pow(d / 0.22, 2.0))
	return light


static func _drawn(feet: Array[Vector2], foot: Vector2, over: Rect2, gives: float, all: Rect2) -> Texture2D:
	var dots := Vector2i((all.size / all.size[all.size.max_axis_index()] * DOTS).ceil()); var i := Image.create(dots.x, dots.y, false, Image.FORMAT_RGBA8)
	for y in dots.y: for x in dots.x:
		var p := all.position + (Vector2(x + 0.5, y + 0.5) / Vector2(dots)) * all.size; var rim := minf(minf(x + 0.5, dots.x - x - 0.5), minf(y + 0.5, dots.y - y - 0.5))
		i.set_pixel(x, y, Color(INK, (1.0 - left(p, feet, foot, over, gives)) * smoothstep(0.0, 5.0, rim)))
	i.generate_mipmaps(); return ImageTexture.create_from_image(i)
