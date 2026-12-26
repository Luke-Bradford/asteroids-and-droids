shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// A lamp as it looks from far off: a point that never shrinks to nothing, so that it can be steered by.
uniform vec3 colour = vec3(1.0, 0.55, 0.24); uniform float wide = 0.10; uniform float least = 0.0075; uniform float strength = 1.0;
void vertex() {
	vec3 mid = MODEL_MATRIX[3].xyz; float r = max(wide, distance(mid, CAMERA_POSITION_WORLD) * least);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(mid + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y) * r + INV_VIEW_MATRIX[2].xyz * 0.12, 1.0)).xyz;
}
void fragment() { float d = length(UV * 2.0 - 1.0); ALBEDO = colour * strength * (exp(-d * d * 26.0) * 5.0 + exp(-d * d * 5.0) * 0.35) * smoothstep(1.0, 0.7, d); }
