shader_type spatial;
render_mode cull_back, diffuse_burley, specular_disabled;
// Ice that has set hard on somebody who stood still in it: laid over their own skin, thickest on what looks up, and gone in patches elsewhere.

uniform sampler3D lumps : filter_linear_mipmap, repeat_enable;
// How much there is, 0 to 1; how thick it is at the most, in metres; and how much more of it lies on what looks up.
uniform float much : hint_range(0.0, 1.0) = 0.5;
uniform float thick = 0.007;
uniform float settles = 0.35;

varying vec3 world;
varying float up;

float lies(vec3 p, float u) { return texture(lumps, p * 1.7).r * 0.7 + texture(lumps, p * 5.9).r * 0.3 + settles * u - (1.0 - much); }

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; up = normalize(mat3(MODEL_MATRIX) * NORMAL).y; VERTEX += NORMAL * thick * smoothstep(0.0, 0.30, lies(world, up)) / max(0.01, length(MODEL_MATRIX[0].xyz));
}

void fragment() {
	float is = lies(world, up); float pins = texture(lumps, world.zxy * 11.0).r; if (is + (pins - 0.5) * 0.16 < 0.03) { discard; }
	vec3 w = world * 4.1; float c = texture(lumps, w).r; vec3 fine = vec3(texture(lumps, w + vec3(0.03, 0, 0)).r, texture(lumps, w + vec3(0, 0.03, 0)).r, texture(lumps, w + vec3(0, 0, 0.03)).r) - c;
	NORMAL = normalize(NORMAL - (VIEW_MATRIX * vec4(fine, 0.0)).xyz * 1.6); ALBEDO = mix(vec3(0.20, 0.24, 0.26), vec3(0.42, 0.46, 0.49), smoothstep(0.02, 0.30, is) * (0.55 + 0.45 * pins)); ROUGHNESS = 0.6;
}
