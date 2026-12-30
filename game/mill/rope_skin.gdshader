shader_type spatial;
// What is left of the line's skin: `skinned` says for every few centimetres along whether there is any, and it is ragged where it ends.
#include "res://mill/runs.gdshaderinc"
uniform sampler2D skinned : filter_nearest, repeat_disable;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float all_ = 162.0; uniform float thrown_at = 0.20; // see rope.gdshader
varying vec2 at;
void vertex() { at = runs(UV, VERTEX); bends(UV.y, VERTEX, NORMAL, TANGENT); leaves(UV.y, VERTEX, NORMAL, TANGENT); }
void fragment() {
	float a = at.x * 6.28318; float rag = (abs(sin(a * 2.0 + floor(at.y / 9.0) * 3.1) + 0.6 * sin(a * 5.0 + floor(at.y / 9.0))) - 0.7) * 0.13;
	if (over(at.y) || texture(skinned, vec2((at.y + rag) / all_, 0.5)).r < 0.5) discard;
	// Rubber a hundred years in the sun is grey with its own dust, thinner where hands and rollers drew along it. (Whole numbers round it, or there is a seam.)
	vec4 worn = texture(age, vec2(at.x * 2.0, at.y * 1.1)); vec4 drawn = texture(age, vec2(at.x * 3.0, at.y * 0.17 + 0.3)); float n = clamp(worn.b * 0.45 + drawn.b * 0.65, 0.0, 1.0);
	ALBEDO = mix(vec3(0.034, 0.032, 0.029), vec3(0.074, 0.070, 0.063), smoothstep(0.10, 0.95, n)); ROUGHNESS = mix(0.62, 0.90, n); SPECULAR = 0.35;
	NORMAL_MAP = texture(nor, vec2(at.x * 3.0, at.y * 4.0)).xyz; NORMAL_MAP_DEPTH = 0.8; EMISSION = ALBEDO * thrown_at;
}
