shader_type spatial;
render_mode depth_draw_never, cull_back;
#define OWN_AIR
#include "res://kit/air.gdshaderinc"
// Thick old glass with a page of its own: clear in the middle where somebody wiped it, a hundred years of dust drifted in against its rims.
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D marks : repeat_disable, filter_linear_mipmap_anisotropic;
uniform sampler2D lamps : repeat_disable, filter_linear_mipmap, hint_default_black;
uniform sampler2D stair : repeat_disable, filter_linear_mipmap, hint_default_black;
uniform bool by_air = false; // see skin.gdshader
uniform float across = 24.0;
uniform float dusty = 1.0;  // how much of that dust there is: people kept some windows clean while they could
uniform float lit = 0.0;  // how much of the sun stands behind that dust, for whoever looks up through it
instance uniform float which = 0.0;

void fragment() {
	vec2 at = UV2 * across + which * 3.7; vec3 m = texture(marks, UV2).rgb; vec4 a = texture(age, at * 0.31); vec4 b = texture(age, at * 1.1);
	float soft = texture(age, at * 0.31, 3.0).a; // the fine grain of it, where it ends against black, looks like leaves
	float dust = clamp(smoothstep(0.05, 0.70, m.g + (soft - 0.35) * 0.35) * 0.85 + smoothstep(0.25, 0.95, mix(soft, a.a, 0.3)) * 0.20 + b.g * 0.25 + a.b * 0.05, 0.0, 1.0) * dusty;
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	ALBEDO = mix(vec3(0.02, 0.035, 0.035), vec3(0.20, 0.185, 0.16), dust); ALPHA = clamp(mix(0.10, 0.62, dust) + edge * 0.35, 0.0, 0.92);
	ROUGHNESS = mix(0.06, 0.85, smoothstep(0.05, 0.7, dust)); SPECULAR = 0.6; METALLIC = 0.0;
	EMISSION = vec3(1.0, 0.94, 0.84) * lit * dust * (0.45 + 0.55 * dust);
	if (by_air) IRRADIANCE = air_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz));
	else IRRADIANCE = vec4(texture(lamps, UV2).rgb * lamps_on + texture(stair, UV2).rgb * stair_on, 1.0);
}
