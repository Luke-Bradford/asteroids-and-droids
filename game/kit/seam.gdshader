shader_type spatial;
render_mode unshaded;
// The lit seams of a ring drive. `glow` is how bright, `turn` how far round the light has run,
// `ragged` how badly the phases disagree.
uniform float glow = 0.0;
uniform float turn = 0.0;
uniform float ragged = 0.0;
varying float round_it;
void vertex() { round_it = atan(VERTEX.z, VERTEX.y) / 6.2831853; }
void fragment() {
	float slot = floor(round_it * 24.0 + 0.5); float wave = pow(0.5 + 0.5 * cos(6.2831853 * (slot / 24.0 * 3.0 - turn)), 3.0);
	float jump = fract(sin(slot * 12.9 + floor(turn * 9.0) * 78.2) * 43758.5);
	ALBEDO = vec3(0.02, 0.025, 0.03) + mix(vec3(0.25, 0.85, 1.0), vec3(1.0, 0.45, 0.12), ragged) * glow * mix(0.25 + 1.6 * wave, jump * 1.8, ragged);
}
