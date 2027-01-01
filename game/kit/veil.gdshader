shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// A skin of held air across the mouth. It shows at its rim, and is stirred by whatever passes through.
uniform float power = 0.0;
uniform vec3 through = vec3(0.0, 1.0, 0.0); // where, and how much
varying vec2 at;
float odd(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float soft(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(odd(i), odd(i + vec2(1.0, 0.0)), f.x), mix(odd(i + vec2(0.0, 1.0)), odd(i + vec2(1.0, 1.0)), f.x), f.y); }
void vertex() { at = VERTEX.xy; }
void fragment() {
	float side = max(max(abs(at.x) / 1.78, (at.y - 0.3) / 4.3), (abs(at.x) + at.y) / 5.43); float rim = smoothstep(0.55, 1.05, side);
	float weave = sin(at.y * 9.0 + sin(at.x * 7.0 + TIME * 0.7) * 1.6 + TIME * 1.3) * 0.5 + 0.5;
	float d = distance(at, through.xy); float ring = exp(-d * 1.8) * (0.15 + 0.85 * soft(at * 7.0 + vec2(0.0, TIME * 2.5)) * soft(at * 17.0 - vec2(0.0, TIME * 4.0))) * through.z;
	float seen = 1.0 - abs(dot(NORMAL, VIEW));
	ALBEDO = vec3(0.28, 0.72, 1.0) * power * (0.006 + rim * 0.05 * (0.92 + weave * 0.08) + seen * 0.02 + ring * 0.5);
}
