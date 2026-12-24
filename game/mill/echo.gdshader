shader_type spatial;
render_mode unshaded, blend_add, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// What the sounder hears, as points that light when the knock reaches them and fade.
uniform vec3 from = vec3(0.0);
uniform float age = 99.0;
varying float lit; varying vec4 tint;
void vertex() {
	vec3 mid = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; float far = distance(mid, from); float since = age - far / 14.0;
	lit = since < 0.0 ? 0.0 : (exp(-since * 6.0) * 1.6 + smoothstep(6.5, 0.5, since) * 0.55) * smoothstep(26.0, 18.0, far); tint = COLOR;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], vec4(mid, 1.0));
}
void fragment() { float r = length(UV - 0.5) * 2.0; float a = smoothstep(1.0, 0.1, r); ALBEDO = tint.rgb * a * a * lit; }
