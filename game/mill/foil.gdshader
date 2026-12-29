shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Thin film of metal laid over a droid to keep its heat in. It was folded small for a long time and is never flat again: soft hollows, with
// hard creases running between them. Laid on in panels, with a taped seam between them.
#include "res://kit/air.gdshaderinc"
uniform vec3 hue : source_color = vec3(0.90, 0.84, 0.72);
uniform float hollows = 21.0;
uniform float panels = 5.0;
varying vec3 at;
varying vec3 out_;

float hash(vec3 p) { p = fract(p * 0.3183099 + vec3(0.11, 0.17, 0.13)); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
// Smooth noise, and which way it climbs.
vec4 swell(vec3 x) {
	vec3 i = floor(x); vec3 w = fract(x); vec3 u = w * w * w * (w * (w * 6.0 - 15.0) + 10.0); vec3 du = 30.0 * w * w * (w * (w - 2.0) + 1.0);
	float a = hash(i); float b = hash(i + vec3(1, 0, 0)); float c = hash(i + vec3(0, 1, 0)); float d = hash(i + vec3(1, 1, 0)); float e = hash(i + vec3(0, 0, 1)); float f = hash(i + vec3(1, 0, 1)); float g = hash(i + vec3(0, 1, 1)); float h = hash(i + vec3(1, 1, 1));
	float k1 = b - a; float k2 = c - a; float k3 = e - a; float k4 = a - b - c + d; float k5 = a - c - e + g; float k6 = a - b - e + f; float k7 = -a + b + c - d + e - f - g + h;
	return vec4(du * vec3(k1 + k4 * u.y + k6 * u.z + k7 * u.y * u.z, k2 + k5 * u.z + k4 * u.x + k7 * u.z * u.x, k3 + k6 * u.x + k5 * u.y + k7 * u.x * u.y), a + k1 * u.x + k2 * u.y + k3 * u.z + k4 * u.x * u.y + k5 * u.y * u.z + k6 * u.z * u.x + k7 * u.x * u.y * u.z);
}
// Folded: the slope turns over sharply wherever the noise goes through its middle, and that is a crease.
vec4 folded(vec3 p) { vec4 s = swell(p); float v = s.w * 2.0 - 1.0; return vec4(s.xyz * sign(v), abs(v)); }

void vertex() { at = VERTEX; out_ = NORMAL; }

void fragment() {
	float far = clamp(1.0 - length(VERTEX) / 14.0, 0.0, 1.0); vec4 big = folded(at * hollows); vec4 mid = folded(at * hollows * 2.3 + 7.0); vec4 small = folded(at * hollows * 5.9 + 3.0);
	vec3 slope = big.xyz * 0.34 + mid.xyz * 0.24 + small.xyz * 0.12 * far; vec3 n = normalize(out_); slope -= n * dot(slope, n); NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(normalize(n - slope), 0.0)).xyz);
	float crease = max(smoothstep(0.07, 0.0, big.w), smoothstep(0.06, 0.0, mid.w) * 0.6);
	float seam = abs(fract(at.z * panels + 0.31) - 0.5) * 2.0; float tape = smoothstep(0.90, 0.915, seam);
	ALBEDO = mix(hue * (0.84 + 0.10 * big.w - 0.30 * crease), vec3(0.58, 0.50, 0.36), tape * 0.75);
	METALLIC = mix(0.88, 0.35, tape); ROUGHNESS = mix(0.24 + 0.10 * mid.w + 0.12 * crease, 0.5, tape); SPECULAR = 0.6;
	IRRADIANCE = air_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz));
}
