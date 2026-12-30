shader_type spatial;
// What is left of the line's skin: `skinned` says for every few centimetres along whether there is any, and it is ragged where it ends.
#include "res://mill/runs.gdshaderinc"
uniform sampler2D skinned : filter_nearest, repeat_disable;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float all_ = 162.0;
varying vec2 at;
float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
void vertex() { at = runs(UV, VERTEX); }
void fragment() {
	float a = at.x * 6.28318; float rag = (abs(sin(a * 2.0 + floor(at.y / 9.0) * 3.1) + 0.6 * sin(a * 5.0 + floor(at.y / 9.0))) - 0.7) * 0.13;
	if (over(at.y) || texture(skinned, vec2((at.y + rag) / all_, 0.5)).r < 0.5) discard;
	float n = noise(vec2(at.x * 9.0, at.y * 3.0)) * 0.6 + noise(vec2(at.x * 40.0, at.y * 26.0)) * 0.4;
	ALBEDO = vec3(0.022, 0.0215, 0.021) * mix(0.7, 1.6, n * n) + vec3(0.03, 0.027, 0.022) * smoothstep(0.55, 0.9, n); ROUGHNESS = mix(0.55, 0.92, n); SPECULAR = 0.35;
	NORMAL_MAP = texture(nor, vec2(at.x * 2.6, at.y * 4.0)).xyz; NORMAL_MAP_DEPTH = 0.8; EMISSION = ALBEDO * 0.05;
}
