shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Air held in a round opening by nothing that can be touched, lying in x and y about its middle. It shows at its rim, where the
// damp has frozen on, and rings spread from whatever goes through.
uniform float radius = 1.5;
uniform float power = 1.0;
uniform vec3 through = vec3(0.0); // where, and how much
varying vec2 at;
float odd(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float soft(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(odd(i), odd(i + vec2(1.0, 0.0)), f.x), mix(odd(i + vec2(0.0, 1.0)), odd(i + vec2(1.0, 1.0)), f.x), f.y); }
void vertex() { at = VERTEX.xy; }
void fragment() {
	float side = length(at) / radius; if (side > 1.02) discard; float rim = smoothstep(0.55, 1.05, side); float turn = atan(at.y, at.x);
	float weave = sin(at.y * 5.0 + sin(at.x * 4.0 + TIME * 0.6) * 1.6 + TIME * 1.1) * 0.5 + 0.5;
	float d = distance(at, through.xy); float ring = exp(-d * 1.6) * (0.5 + 0.5 * sin(d * 18.0 - TIME * 12.0)) * through.z;
	float seen = 1.0 - abs(dot(NORMAL, VIEW));
	// Frost: fingers of it, reaching in from the rim by as much as they like.
	float reach = 0.10 * soft(vec2(turn * 5.0, 3.0)) + 0.05 * soft(vec2(turn * 23.0, 9.0)) + 0.02 * soft(at * 40.0); float frost = smoothstep(1.0 - reach, 1.0 - reach + 0.05, side) * (0.4 + 0.6 * soft(at * 26.0)) * smoothstep(1.02, 0.99, side);
	ALBEDO = (vec3(0.28, 0.72, 1.0) * (0.004 + rim * 0.06 * (0.9 + weave * 0.1) + seen * 0.02 + ring * 0.35) + vec3(0.62, 0.78, 0.90) * frost * 0.22) * power;
}
