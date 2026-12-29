class_name Air
extends RefCounted
## The light in the air of a place: how bright a white thing would be at each point of a grid all through it, by what comes off everything
## else there. kit/air.gdshaderinc reads it. Two places' are in use at a time: the one the watcher is in, and the next one that says it can be
## seen into from there (`settle`).
## A room with skins and pages has two lots, its lamps and the light down its stair (tools/blender/air.py), added up in the shader. A hall has
## one for each of its switches (tools/blender/place.py), added up on the graphics card into one whenever a switch is thrown.

const PARTS: Array[String] = ["lamps", "stair"]
## A part dimmer than this is left out, and a change smaller than this is not worth adding up again for.
const LEAST := 0.004

## The places that say they can be seen, and which two of them are in use.
static var _asked: Array[Air] = []
static var _used: Array[Air] = [null, null]
const SLOTS: Array[String] = ["air", "next"]
const DARK := Vector2.ZERO
static var _none: ImageTexture3D
var _held := {}
var _from := Vector3.ZERO
## Where the grid starts from the place's own nought, and whether the place is told upside down now (`tell`).
var _starts := Vector3.ZERO
var _over := false
var _many := Vector3i.ZERO
var _cell := 1.0
## How brightly its two parts burn.
var _burns := DARK
var _told := [DARK, DARK]
## switch name -> [from, many, where it starts], for a place that has one lot for each.
var _switches := {}
var _tints := {}
## What is left of the light with every switch off, the same from all round: a droid's eye opens to the dark. Set before the first `throw`.
var rest := Color.BLACK
var _said := false
var _rd: RenderingDevice
var _whole := RID()
var _shader := RID()
var _pipe := RID()
var _kept := RID()
var _list := RID()
var _set := RID()


## Has the light of this place been worked out?
static func kept(folder: String) -> bool: return FileAccess.file_exists(folder + "air.json")


## `folder`: where the tool wrote. `at`: where in the world the place's own nought is.
func _init(folder: String, at: Vector3) -> void:
	var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(folder + "air.json")); _cell = told.cell; _starts = Vector3(told.from[0], told.from[1], told.from[2]); _from = at + _starts; _many = Vector3i(int(told.many[0]), int(told.many[1]), int(told.many[2]))
	if told.has("parts"):
		for p: Dictionary in told.parts: _switches[String(p.on)] = [Vector3i(int(p.from[0]), int(p.from[1]), int(p.from[2])), Vector3i(int(p.many[0]), int(p.many[1]), int(p.many[2])), int(p.at)]
		_rd = RenderingServer.get_rendering_device()
		if _rd == null: return
		_held.lamps = Texture3DRD.new(); _burns = Vector2(1.0, 0.0); RenderingServer.call_on_render_thread(_ready_card.bind(FileAccess.get_file_as_bytes(folder + "air.bin"))); return
	var layer := _many.x * _many.y * 8
	for part: String in PARTS:
		# The second lot is whatever else there is besides lamps: daylight down a stair, or a fire.
		var kept := folder + "air_%s.bin" % part; if not FileAccess.file_exists(kept): kept = folder + "air_fire.bin"
		var bytes := FileAccess.get_file_as_bytes(kept); var slices: Array[Image] = []
		for z in _many.z * 6: slices.append(Image.create_from_data(_many.x, _many.y, false, Image.FORMAT_RGBAH, bytes.slice(z * layer, (z + 1) * layer)))
		var t := ImageTexture3D.new(); t.create(Image.FORMAT_RGBAH, _many.x, _many.y, _many.z * 6, false, slices); _held[part] = t


## The same place told from another nought, or over again with up for down and right for left (MillTurn.OVER). The grid stays as it is on the card, and
## only the adding up reads it from the other end.
func tell(at: Vector3, over: bool) -> void:
	var from := at + (_starts if not over else Vector3(-_starts.x - _many.x * _cell, -_starts.y - _many.y * _cell, _starts.z)); if over == _over and from.is_equal_approx(_from): return
	_from = from; _over = over; _said = false; var k := _used.find(self); if k >= 0: _take(SLOTS[k])


## How brightly the lamps and the light down the stair burn. It can be seen from where the watcher is.
func shine(lamps: float, stair: float) -> void: _burns = Vector2(lamps, stair); _ask()


## Tell a thing made for this place alone where its light is, wherever the watcher stands. Only two places' air is ever held for all to share, and three
## can ask at once (garden, wheels and gallery, with the hatch open): without this the gallery is black through its door from the stair.
func give(m: ShaderMaterial) -> void: m.set_shader_parameter("own_air", true); m.set_shader_parameter("own_lamps", _held.lamps); m.set_shader_parameter("own_stair", _held.stair); m.set_shader_parameter("own_from", _from); m.set_shader_parameter("own_size", Vector3(_many) * _cell); m.set_shader_parameter("own_many", Vector3(_many))


## How far each switch is on: its name -> a Color, what its light is multiplied by. What is not named is off.
func throw(on: Dictionary) -> void:
	if _rd == null: return
	_ask()
	var tints := {}
	for name: String in on: var c: Color = on[name]; if _switches.has(name) and maxf(c.r, maxf(c.g, c.b)) > LEAST: tints[name] = c
	if _said and tints.size() == _tints.size() and tints.keys().all(func(n: String) -> bool: return _tints.has(n) and _near(tints[n], _tints[n])): return
	_said = true; _tints = tints; var list := PackedByteArray(); list.resize(maxi(1, _switches.size()) * 48); var k := 0
	for name: String in tints:
		var s: Array = _switches[name]; var c: Color = tints[name]
		for i in 3: list.encode_s32(k * 48 + i * 4, s[0][i]); list.encode_s32(k * 48 + 16 + i * 4, s[1][i]); list.encode_float(k * 48 + 32 + i * 4, c[i])
		list.encode_s32(k * 48 + 12, s[2]); k += 1
	RenderingServer.call_on_render_thread(_add_up.bind(list, k, _over))


## It cannot be seen from there.
func leave() -> void: _asked.erase(self)


func _ask() -> void: if not _asked.has(self): _asked.append(self)


## How far a point is from being in it.
func off(p: Vector3) -> float: return p.distance_to(p.clamp(_from, _from + Vector3(_many) * _cell))


## Once a picture: of the places that can be seen, the one `eye` is in is read first, and then the nearest of the others.
static func settle(eye: Vector3) -> void:
	var by := _asked.duplicate(); by.sort_custom(func(a: Air, b: Air) -> bool: return a.off(eye) < b.off(eye))
	for k in SLOTS.size():
		var a: Air = by[k] if k < by.size() else null
		if a != _used[k]:
			_used[k] = a
			if a == null: _empty(SLOTS[k]); continue
			a._take(SLOTS[k]); a._told[k] = DARK
		if a != null and a._told[k] != a._burns: a._told[k] = a._burns; RenderingServer.global_shader_parameter_set(SLOTS[k] + "_shine", a._burns)


## The ship is put away.
static func forget() -> void: _asked.clear(); _used.fill(null); for s in SLOTS: _empty(s)


## Nothing may go on pointing at a light that is given back to the card: what is drawn after that would find no light there, and say so.
static func _empty(slot: String) -> void:
	if _none == null: var one := Image.create(1, 1, false, Image.FORMAT_RGBAH); _none = ImageTexture3D.new(); _none.create(Image.FORMAT_RGBAH, 1, 1, 1, false, [one])
	RenderingServer.global_shader_parameter_set(slot + "_shine", DARK); for part: String in PARTS: RenderingServer.global_shader_parameter_set("%s_%s" % [slot, part], _none)


static func _near(a: Color, b: Color) -> bool: return maxf(absf(a.r - b.r), maxf(absf(a.g - b.g), absf(a.b - b.b))) < LEAST


func _take(slot: String) -> void:
	for part: String in PARTS: if _held.has(part): RenderingServer.global_shader_parameter_set("%s_%s" % [slot, part], _held[part])
	RenderingServer.global_shader_parameter_set(slot + "_from", _from); RenderingServer.global_shader_parameter_set(slot + "_size", Vector3(_many) * _cell); RenderingServer.global_shader_parameter_set(slot + "_many", Vector3(_many))


# From here down: only on the thread that draws.
func _ready_card(bytes: PackedByteArray) -> void:
	var f := RDTextureFormat.new(); f.texture_type = RenderingDevice.TEXTURE_TYPE_3D; f.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT; f.width = _many.x; f.height = _many.y; f.depth = _many.z * 6
	f.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	_whole = _rd.texture_create(f, RDTextureView.new()); _rd.texture_clear(_whole, Color(0, 0, 0, 1), 0, 1, 0, 1)
	_shader = _rd.shader_create_from_spirv((load("res://kit/air_sum.glsl") as RDShaderFile).get_spirv()); _pipe = _rd.compute_pipeline_create(_shader)
	_kept = _rd.storage_buffer_create(bytes.size(), bytes); _list = _rd.storage_buffer_create(maxi(1, _switches.size()) * 48); var all: Array[RDUniform] = []
	for u: Array in [[0, RenderingDevice.UNIFORM_TYPE_IMAGE, _whole], [1, RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, _kept], [2, RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, _list]]:
		var one := RDUniform.new(); one.binding = u[0]; one.uniform_type = u[1]; one.add_id(u[2]); all.append(one)
	_set = _rd.uniform_set_create(all, _shader, 0); (_held.lamps as Texture3DRD).texture_rd_rid = _whole


func _add_up(list: PackedByteArray, many: int, over: bool) -> void:
	_rd.buffer_update(_list, 0, list.size(), list); var told := PackedInt32Array([_many.x, _many.y, _many.z, many]).to_byte_array(); told.append_array(PackedFloat32Array([rest.r, rest.g, rest.b, float(over)]).to_byte_array())
	var c := _rd.compute_list_begin(); _rd.compute_list_bind_compute_pipeline(c, _pipe); _rd.compute_list_bind_uniform_set(c, _set, 0); _rd.compute_list_set_push_constant(c, told, told.size())
	_rd.compute_list_dispatch(c, ceili(_many.x / 8.0), ceili(_many.y / 8.0), ceili(_many.z * 6 / 4.0)); _rd.compute_list_end()


func _notification(what: int) -> void:
	if what != NOTIFICATION_PREDELETE or _rd == null: return
	if _held.has("lamps"): (_held.lamps as Texture3DRD).texture_rd_rid = RID()
	var gone := [_set, _pipe, _shader, _kept, _list, _whole]; var rd := _rd
	RenderingServer.call_on_render_thread(func() -> void: for r: RID in gone: if r.is_valid(): rd.free_rid(r))
