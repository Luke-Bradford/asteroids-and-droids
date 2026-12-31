shader_type spatial;
// A power lead in matt black rubber. A narrow clear line is moulded into the jacket, and light
// runs along it the way the current goes: faster for more of it, and its colour says how hard the
// source is working. Dead, it is only a faint grey line. The mesh is only rings, UV.y links along
// and UV.x round: here they are laid on a smooth curve through the points of mill/mill_rope.gd.
#include "res://kit/air.gdshaderinc"
const int MOST = 128;
uniform vec3 points[MOST];
uniform vec3 sides[MOST];
uniform int count = 6;
uniform float link = 0.21;
uniform float thick = 0.017;
uniform float live = 0.0;     // 0 dead, 1 has a supply
uniform float run = 0.0;      // how far the pulses have travelled, metres
uniform float amount = 0.0;   // 0 to 1, how much it carries
uniform float heat = 0.0;     // 0 to 1, how near it is to giving up
uniform vec3 hue : source_color = vec3(0.25, 0.85, 1.0);
varying float up;
float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float grain(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
// The same, but it meets itself after `round` steps across: nothing on a tube may have a seam.
float grain_round(vec2 p, float round_) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); float a = mod(i.x, round_); float b = mod(i.x + 1.0, round_); return mix(mix(hash(vec2(a, i.y)), hash(vec2(b, i.y)), f.x), mix(hash(vec2(a, i.y + 1.0)), hash(vec2(b, i.y + 1.0)), f.x), f.y); }
void vertex() {
	int i = clamp(int(UV.y), 0, count - 2); float t = UV.y - float(i);
	vec3 b = points[i]; vec3 c = points[i + 1]; vec3 a = i > 0 ? points[i - 1] : b * 2.0 - c; vec3 d = i + 2 < count ? points[i + 2] : c * 2.0 - b;
	float u = 1.0 - t; vec3 mid = (a * u * u * u + b * (3.0 * t * t * t - 6.0 * t * t + 4.0) + c * (3.0 * u * u * u - 6.0 * u * u + 4.0) + d * t * t * t) / 6.0;
	vec3 way = -a * u * u + b * (3.0 * t * t - 4.0 * t) + c * (4.0 * u - 3.0 * u * u) + d * t * t; way = length(way) > 1e-5 ? normalize(way) : vec3(1.0, 0.0, 0.0);
	vec3 side = mix(sides[i], sides[i + 1], t); side = normalize(side - way * dot(side, way) + vec3(1e-6)); vec3 over = cross(way, side); float turn = UV.x * 6.2831853;
	NORMAL = side * cos(turn) + over * sin(turn); VERTEX = mid + NORMAL * thick; UV.y *= link; up = (MODEL_MATRIX * vec4(NORMAL, 0.0)).y;
}
void fragment() {
	float line_ = smoothstep(0.90, 0.95, abs(fract(UV.x + UV.y * 0.35) - 0.5) * 2.0);
	// It has been dragged along, never across: long faint streaks, and places where it has lain in something.
	float streak = grain_round(vec2(UV.x * 22.0, UV.y * 2.6), 22.0) * 0.6 + grain_round(vec2(UV.x * 48.0, UV.y * 7.0 + 31.0), 48.0) * 0.4; float lain = grain(vec2(UV.y * 0.8, 7.0)); float worn = mix(streak, lain, 0.35);
	// Dust settles on the top of it and scuffs where it has been dragged.
	float dust = smoothstep(0.35, 1.0, up) * smoothstep(0.30, 0.80, worn) * 0.45;
	vec3 rubber = mix(vec3(0.021, 0.021, 0.023), vec3(0.032, 0.031, 0.030), worn);
	ALBEDO = mix(mix(rubber, vec3(0.13, 0.115, 0.10), dust), vec3(0.09, 0.10, 0.11), line_ * (1.0 - dust * 0.6));
	ROUGHNESS = mix(mix(0.50, 0.72, worn), 0.22, line_); SPECULAR = 0.42;
	// The line is a hundred years old: scuffed through in places, filmed over in others, never one brightness for a metre.
	float rubbed = grain(vec2(UV.y * 5.3, 13.0)) * 0.55 + grain(vec2(UV.y * 19.0, 27.0)) * 0.30 + grain_round(vec2(UV.x * 40.0, UV.y * 47.0), 40.0) * 0.15; float clear_ = smoothstep(0.26, 0.62, rubbed) * mix(0.55, 1.0, lain); vec3 shown = mix(vec3(dot(hue, vec3(0.3, 0.6, 0.1))), hue, 0.62);
	float pulse = pow(0.5 + 0.5 * cos((UV.y - run) * 6.2831853 / 0.9), 3.0);
	// Too much through it: the jacket itself begins to glow, unevenly.
	float glow = heat * heat * (0.35 + 0.65 * grain_round(vec2(UV.x * 3.0, UV.y * 6.0), 3.0));
	IRRADIANCE = air_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz));
	EMISSION = vec3(1.0, 0.10, 0.02) * glow * 1.6 + shown * line_ * live * (0.10 + clear_ * (0.10 + amount * (0.35 + pulse * 2.6))) * (1.0 - dust);
}
