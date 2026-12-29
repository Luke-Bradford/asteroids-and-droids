class_name MillLate
extends Node3D
## What one hoop of a pair sees, kept for as long as light takes to come out of the other. A camera in the middle of the hoop takes a picture so
## many times a second; each is copied on the graphics card into one place of a ring, and the other hoop shows the one that is just old enough.

const DOTS := 640
const RATE := 15.0
## Pictures in the ring: as many as LATE needs, and two more, for the one being written and the one after.
const MANY := int(RATE * MillSleeve.LATE) + 3
const WIDE := 122.0
## What the pictures are divided by when they are kept, so that a lamp in them is not cut off at white.
const HOLDS := 2.0

var picture := SubViewport.new()
var camera := Camera3D.new()
var kept := Texture2DArrayRD.new()
## When each was taken, by this ring's own clock, and how many there have been.
var taken := 0
var now := 0.0
var _when := PackedFloat64Array()
var _due := 0.0
var _rd: RenderingDevice
var _ring := RID()


## `offset`: pictures of the two hoops of a pair are taken turn about, not both at once.
func setup(environment: Environment, offset := 0.0) -> void:
	_when.resize(MANY); _when.fill(-1.0e6); _due = offset
	picture.size = Vector2i(DOTS, DOTS); picture.render_target_update_mode = SubViewport.UPDATE_DISABLED; picture.positional_shadow_atlas_size = 0; picture.mesh_lod_threshold = 4.0; picture.gui_disable_input = true; add_child(picture)
	camera.fov = WIDE; camera.near = 0.03; camera.far = 120.0; camera.environment = environment; camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; picture.add_child(camera)
	_rd = RenderingServer.get_rendering_device(); if _rd == null: return
	RenderingServer.call_on_render_thread(_make)


func _make() -> void:
	var f := RDTextureFormat.new(); f.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM; f.width = DOTS; f.height = DOTS; f.array_layers = MANY; f.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY
	f.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT; f.add_shareable_format(RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM); f.add_shareable_format(RenderingDevice.DATA_FORMAT_R8G8B8A8_SRGB)
	_ring = _rd.texture_create(f, RDTextureView.new()); _rd.texture_clear(_ring, Color.BLACK, 0, 1, 0, MANY); kept.texture_rd_rid = _ring


## On the clock of what is shown. `hoop`: where the one it looks out of stands. Nothing is taken while nobody is near, and what was is forgotten.
func step(dt: float, hoop: Transform3D, near: bool) -> void:
	if not near: _when.fill(-1.0e6); return
	now += dt; _due -= dt; if _due > 0.0 or _rd == null: return
	_due = maxf(_due + 1.0 / RATE, 0.0); camera.global_transform = Transform3D(hoop.basis.orthonormalized() * Basis(Vector3.UP, PI), hoop.origin + hoop.basis.z.normalized() * 0.02)
	picture.render_target_update_mode = SubViewport.UPDATE_ONCE; var k := taken % MANY; taken += 1; _when[k] = now
	RenderingServer.request_frame_drawn_callback(MillLate._drawn.bind(picture.get_texture().get_rid(), _ring, k))


## By then the hoop may be no more, so nothing here is its own.
static func _drawn(from: RID, ring: RID, k: int) -> void: RenderingServer.call_on_render_thread(MillLate._keep.bind(from, ring, k))
static func _keep(from: RID, ring: RID, k: int) -> void:
	var rd := RenderingServer.get_rendering_device(); if not ring.is_valid() or not rd.texture_is_valid(ring): return
	var t := RenderingServer.texture_get_rd_texture(from); if t.is_valid(): rd.texture_copy(t, ring, Vector3.ZERO, Vector3.ZERO, Vector3(DOTS, DOTS, 1), 0, 0, 0, k)


## Which two pictures the light of `ago` seconds past lies between, and how far from the first: [first, second, share], or [] if there is none so old.
func of(ago: float) -> Array:
	var at := now - ago; for back in range(1, mini(taken, MANY - 1)):
		var a := (taken - 1 - back + MANY) % MANY; var b := (a + 1) % MANY
		if _when[a] <= at and _when[a] > -1.0e5: return [a, b, clampf((at - _when[a]) / maxf(_when[b] - _when[a], 0.001), 0.0, 1.0)]
	return []


func _exit_tree() -> void:
	kept.texture_rd_rid = RID(); if _ring.is_valid(): var gone := _ring; _ring = RID(); RenderingServer.call_on_render_thread(func() -> void: RenderingServer.get_rendering_device().free_rid(gone))
