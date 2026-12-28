shader_type spatial;
// Living leaf: thin, seen from both sides, and lit through from behind by the lamps over it. What each plant is like comes with it: how far on
// it is, and how it differs from the next.
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "res://kit/air.gdshaderinc"
uniform vec3 young : source_color = vec3(0.20, 0.42, 0.07);
uniform vec3 grown : source_color = vec3(0.08, 0.24, 0.05);
uniform vec3 ripe : source_color = vec3(0.52, 0.43, 0.23);
// How much of it turns as it ripens.
uniform float turns = 0.0;
uniform float shines = 0.45;

varying flat vec4 own;

void vertex() {
	own = INSTANCE_CUSTOM;
	vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// The air in here is moved about by fans, a little.
	float high = clamp(VERTEX.y * 2.0, 0.0, 1.0);
	VERTEX.x += high * high * 0.006 * sin(TIME * 0.9 + at.x * 2.3 + at.z * 1.7);
	VERTEX.z += high * high * 0.005 * sin(TIME * 0.7 + at.x * 1.9 - at.z * 2.1);
}

void fragment() {
	vec3 hue = mix(young, grown, smoothstep(0.1, 0.8, own.x)); hue = mix(hue, ripe, smoothstep(0.80, 1.0, own.x) * turns);
	hue *= 0.72 + 0.56 * own.y; hue = mix(hue, hue.grr * vec3(1.0, 0.92, 0.5), (own.z - 0.5) * 0.24);
	if (!FRONT_FACING) hue = mix(hue, vec3(dot(hue, vec3(0.33))), 0.18) * 1.12;
	ALBEDO = hue; ROUGHNESS = 1.0 - shines; SPECULAR = 0.35; BACKLIGHT = hue * 0.9;
	// It gets what comes from either side, for it is thin.
	vec3 p = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); IRRADIANCE = air_at(p, n) * vec4(vec3(0.7), 1.0) + air_at(p, -n) * vec4(vec3(0.5), 0.0);
}
