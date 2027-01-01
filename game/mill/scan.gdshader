shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
// The light that reads what hangs in the throat: a sheet of it, thin as a card, from all round the ring at once. Such a sheet is not seen in
// clean air. It is seen where it falls on something, as a bright line round that, and on the little dust there is.
uniform float bright = 1.5; // how hard the line burns on what it falls on
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
varying vec2 at;
varying flat mat4 home;
float odd(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void vertex() { at = VERTEX.xz; home = inverse(MODEL_MATRIX); }
void fragment() {
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth, SCREEN_UV).r, 1.0); behind.xyz /= behind.w;
	float off = abs((home * (INV_VIEW_MATRIX * vec4(behind.xyz, 1.0))).y); float wide = 0.011 + length(behind.xyz) * 0.0011;
	float line = exp(-off * off / (wide * wide)) + 0.10 * exp(-off * 9.0);
	vec2 cell = floor(at * 46.0); float speck = step(0.994, odd(cell + floor(TIME * 9.0))) * smoothstep(0.5, 0.1, length(fract(at * 46.0) - 0.5));
	ALBEDO = vec3(0.30, 0.68, 1.0) * (line * bright + speck * 0.35);
}
