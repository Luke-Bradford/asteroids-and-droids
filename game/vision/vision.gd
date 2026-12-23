class_name Vision
extends Node3D
## Puts the droid's eyes on a camera: the ranging scan in the scene, and the state of
## its cameras over the finished picture.

var wear := 0.3
var scan := 0.1
var loss := 0.0
var glitch := 0.0
var calm := 0.0
var lamp_reach := 0.0
var _scan_mat := ShaderMaterial.new()
var _cam_mat := ShaderMaterial.new()
var _quad := MeshInstance3D.new()
var layer := CanvasLayer.new()


func attach(cam: Camera3D) -> void:
	_scan_mat.shader = load("res://vision/scan.gdshader")
	_scan_mat.render_priority = 127
	var quad := QuadMesh.new(); quad.size = Vector2.ONE
	_quad.mesh = quad; _quad.material_override = _scan_mat
	_quad.extra_cull_margin = 16000.0
	_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_quad.position = Vector3(0, 0, -0.1)
	cam.add_child(_quad)
	_cam_mat.shader = load("res://vision/camera.gdshader")
	var rect := ColorRect.new(); rect.material = _cam_mat
	rect.set_anchors_preset(Control.PRESET_FULL_RECT); rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.layer = 1; layer.add_child(rect); add_child(layer)


func set_state(new_wear: float, new_scan: float, new_loss: float) -> void:
	wear = new_wear; scan = new_scan; loss = new_loss
	_push()


func _push() -> void:
	_scan_mat.set_shader_parameter("amount", scan)
	_scan_mat.set_shader_parameter("camera_loss", loss)
	_scan_mat.set_shader_parameter("lamp_reach", lamp_reach)
	_scan_mat.set_shader_parameter("edge_scan", clampf(0.15 + wear, 0.0, 1.0) * (1.0 - calm * 0.8))
	_cam_mat.set_shader_parameter("wear", wear)
	_cam_mat.set_shader_parameter("glitch", glitch)
	_cam_mat.set_shader_parameter("calm", calm)
