class_name Air
extends RefCounted
## The light in the air of a place, for everything in it that has no page of its own: droids, junk, whatever is carried in. kit/air.gdshaderinc
## reads it. Only one place's is in use at a time, the one the watcher is in.

const PARTS := {"lamps": "air_lamps", "stair": "air_stair"}

static var _now: Air
var _held := {}
var _from := Vector3.ZERO
var _many := Vector3i.ZERO
var _cell := 1.0


## `folder`: where air.py wrote. `at`: where in the world the place's own nought is.
func _init(folder: String, at: Vector3) -> void:
	var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(folder + "air.json")); _cell = told.cell; _from = at + Vector3(told.from[0], told.from[1], told.from[2]); _many = Vector3i(int(told.many[0]), int(told.many[1]), int(told.many[2]))
	var layer := _many.x * _many.y * 8
	for part: String in PARTS:
		var bytes := FileAccess.get_file_as_bytes(folder + "air_%s.bin" % part); var slices: Array[Image] = []
		for z in _many.z * 6: slices.append(Image.create_from_data(_many.x, _many.y, false, Image.FORMAT_RGBAH, bytes.slice(z * layer, (z + 1) * layer)))
		var t := ImageTexture3D.new(); t.create(Image.FORMAT_RGBAH, _many.x, _many.y, _many.z * 6, false, slices); _held[part] = t


## How brightly the lamps and the light down the stair burn. This place's is what is read from now on.
func shine(lamps: float, stair: float) -> void:
	if _now != self:
		_now = self
		for part: String in PARTS: RenderingServer.global_shader_parameter_set(PARTS[part], _held[part])
		RenderingServer.global_shader_parameter_set("air_from", _from); RenderingServer.global_shader_parameter_set("air_size", Vector3(_many) * _cell); RenderingServer.global_shader_parameter_set("air_many", Vector3(_many))
	RenderingServer.global_shader_parameter_set("air_shine", Vector2(lamps, stair))


func leave() -> void: if _now == self: _now = null; RenderingServer.global_shader_parameter_set("air_shine", Vector2.ZERO)
