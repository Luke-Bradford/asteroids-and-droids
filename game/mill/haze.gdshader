shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
// The dust in the pull, on a pipe one metre long from the cut (its foot) to the throat: seen as long streaks running home, soft
// at the rim from whatever side, thicker towards the ship.
uniform vec3 tint : source_color = vec3(0.62, 0.50, 0.40);
uniform float strong = 0.0;
uniform float run = 0.0;
uniform float metres = 100.0;
varying float along; varying vec3 axis_v; varying float round_it;
float odd(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float soft(vec2 p, float wrap) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); float x0 = mod(i.x, wrap); float x1 = mod(i.x + 1.0, wrap); return mix(mix(odd(vec2(x0, i.y)), odd(vec2(x1, i.y)), f.x), mix(odd(vec2(x0, i.y + 1.0)), odd(vec2(x1, i.y + 1.0)), f.x), f.y); }
void vertex() { along = VERTEX.y + 0.5; axis_v = (MODELVIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz; round_it = UV.x; }
void fragment() {
	vec3 axis = normalize(axis_v); vec3 across = normalize(VIEW - axis * dot(VIEW, axis)); vec3 rim = normalize(NORMAL - axis * dot(NORMAL, axis));
	float middle = pow(clamp(dot(rim, across), 0.0, 1.0), 1.8); float d = along * metres - run * 130.0; float turn = round_it + along * 0.7;
	float streak = soft(vec2(turn * 14.0, d * 0.11), 14.0) * 0.6 + soft(vec2(turn * 31.0, d * 0.29 + 7.0), 31.0) * 0.4; 
	ALBEDO = mix(vec3(0.95, 0.34, 0.10), tint, smoothstep(0.0, 0.55, along)) * strong * middle * (0.45 + 0.55 * streak) * smoothstep(0.0, 0.04, along) * mix(0.45, 1.0, along)
		// It thins away before the throat, where the grains are caught, and down its length there is no wall of it to be seen.
		* smoothstep(1.0, 0.72, along) * smoothstep(0.10, 0.55, length(VIEW - axis * dot(VIEW, axis)));
}
