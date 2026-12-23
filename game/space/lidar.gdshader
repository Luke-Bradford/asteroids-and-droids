shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;
// Points measured by lidar, hanging where they were measured. Metal answers brightest.
varying float back;
void vertex() {
	back = COLOR.r;
	POSITION = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	POSITION.z += 0.00002 * POSITION.w;
	POINT_SIZE = clamp(260.0 / POSITION.w, 1.0, 3.0) * (0.7 + back * 0.4);
	if ((CAMERA_VISIBLE_LAYERS & 2048u) != 0u) POSITION = vec4(2.0, 2.0, 2.0, 1.0);
}
void fragment() { ALBEDO = mix(vec3(0.05, 0.34, 0.36), vec3(0.62, 0.38, 0.12), smoothstep(0.4, 0.95, back)) * (0.4 + back * 0.6); }
