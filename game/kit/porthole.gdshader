shader_type spatial;
// Thick glass with a fire behind it that touches nothing. One looks through a thin skin of light at a thinner middle, so it is brightest where the
// glass ends and pales towards its centre, and wisps go across it slowly. No two look in at the same place. UV: how far from the middle, 1 at the rim.
uniform vec3 colour = vec3(0.80, 0.46, 0.98);
uniform float glow = 0.0; // 0 when it is out, 1 when it burns
uniform float smoked = 0.0; // brown with what has come through it
varying float which;

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float soft(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y); }

void vertex() { vec3 at = MODEL_MATRIX[3].xyz; which = fract(COLOR.b * 7.31 + at.z * 0.137 + at.x * 0.071); }

void fragment() {
	// It lies a hand's breadth behind the glass, and shifts against the rim as one walks by.
	vec3 v = normalize(VERTEX); vec3 n = normalize(NORMAL); vec3 along = normalize(TANGENT); vec3 over = normalize(BINORMAL);
	vec2 q = UV + vec2(dot(v, along), dot(v, over)) / max(-dot(v, n), 0.35) * 0.35;
	float turn = which * 6.283; vec2 p = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * q;
	float off = length(q - 0.30 * vec2(cos(turn * 3.0), sin(turn * 3.0))); // whose middle is not the window's
	float wisp = soft(p * vec2(1.3, 4.0) + vec2(TIME * 0.21, which * 40.0)) * 0.6 + soft(p * vec2(2.7, 9.0) - vec2(TIME * 0.33, which * 17.0)) * 0.4;
	float edge = smoothstep(0.15, 1.15, off);
	float shut = smoothstep(1.0, 0.86, length(UV)); // the ring's own shadow round it
	vec3 fire = mix(colour * vec3(0.55, 0.42, 0.95), colour, edge) * (0.22 + 1.05 * edge * edge) * (0.62 + 0.76 * wisp) * mix(0.35, 1.0, shut);
	fire *= mix(0.80, 1.25, fract(which * 5.7)) * mix(vec3(1.0), vec3(0.34, 0.42, 0.07), smoked);
	ALBEDO = mix(vec3(0.010, 0.011, 0.013), vec3(0.045, 0.022, 0.008), smoked); ROUGHNESS = mix(0.06, 0.16, smoked); SPECULAR = 0.6;
	EMISSION = fire * glow * 3.0;
}
