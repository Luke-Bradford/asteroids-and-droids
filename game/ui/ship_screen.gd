class_name ShipScreen
extends MeshInstance3D
## A working monitor in the ship. Whatever interface is put in it can be clicked in place.

const SHADER := preload("res://ui/screen.gdshader")

var viewport: SubViewport
var size: Vector2
var _light: OmniLight3D


static func make(metres: Vector2, pixels: Vector2i, content: Control, rate_divider := 1) -> ShipScreen:
	var s := ShipScreen.new()
	s.size = metres
	var quad := QuadMesh.new(); quad.size = metres
	s.mesh = quad
	s.viewport = SubViewport.new()
	s.viewport.size = pixels
	s.viewport.disable_3d = true
	s.viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS if rate_divider == 1 else SubViewport.UPDATE_WHEN_VISIBLE
	s.add_child(s.viewport)
	content.set_anchors_preset(Control.PRESET_FULL_RECT)
	s.viewport.add_child(content)
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("picture", s.viewport.get_texture())
	mat.set_shader_parameter("lines", float(pixels.y) / 2.0)
	s.material_override = mat
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	s._light = OmniLight3D.new()
	s._light.light_color = Color(1.0, 0.62, 0.3)
	s._light.light_energy = 0.12
	s._light.omni_range = 1.3
	s._light.position = Vector3(0, 0, 0.22)
	s.add_child(s._light)
	return s


## Where a ray crosses the glass, in screen pixels. (-1, -1) when it misses.
func pixel_at(from: Vector3, dir: Vector3) -> Vector2:
	var inv := global_transform.affine_inverse()
	var o := inv * from; var d := inv.basis * dir
	if o.z <= 0.0 or d.z >= -0.0001: return Vector2(-1, -1)
	var p := o + d * (-o.z / d.z)
	var uv := Vector2(p.x / size.x + 0.5, 0.5 - p.y / size.y)
	if uv.x < 0.0 or uv.x > 1.0 or uv.y < 0.0 or uv.y > 1.0: return Vector2(-1, -1)
	return uv * Vector2(viewport.size)
