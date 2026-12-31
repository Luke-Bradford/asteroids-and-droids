shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
// A sheet of bright film on its frame, on the Parasol's deck. It shows what is before it: there is no picture of the place for it to show, so what
// a ray off it would meet is worked out here, the deck with the lit place on it, the shade, or the walls of the room it is in.
#include "res://kit/shaft.gdshaderinc"
uniform float bright = 14.0;
uniform sampler2D creases : repeat_disable, filter_linear_mipmap_anisotropic; // six sheets of it: tools/parasol_film.py
instance uniform float dull = 0.0; // how brown it has gone
instance uniform float drawn : instance_index(9) = 0.0; // which of them it has
varying vec3 own;
const vec2 SHEET = vec2(1.1, 0.9); // MillGlare.SHEET

void vertex() { own = VERTEX; }

void fragment() {
	vec3 p = lies * ((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz - ground); float n6 = mod(drawn, 6.0); vec2 u = clamp(own.xy / SHEET * vec2(1.0, -1.0) + 0.5, 0.004, 0.996);
	vec3 c = texture(creases, (u + vec2(mod(n6, 3.0), floor(n6 / 3.0))) / vec2(3.0, 2.0)).rgb; vec2 slope = (c.rg - 0.5) * 1.0 + (u - 0.5) * vec2(0.26, -0.20); float lost = max(c.b * 0.5 - length(slope), 0.0) * 0.25 * smoothstep(0.0006, 0.004, fwidth(own.x) + fwidth(own.y));
	vec3 across = normalize((VIEW_MATRIX * vec4(MODEL_NORMAL_MATRIX * vec3(1.0, 0.0, 0.0), 0.0)).xyz); vec3 up_ = normalize((VIEW_MATRIX * vec4(MODEL_NORMAL_MATRIX * vec3(0.0, 1.0, 0.0), 0.0)).xyz); float back = sign(dot(NORMAL, (VIEW_MATRIX * vec4(MODEL_NORMAL_MATRIX * vec3(0.0, 0.0, 1.0), 0.0)).xyz));
	NORMAL = normalize(NORMAL - (across * slope.x + up_ * slope.y) * back);
	vec3 see = -normalize(VIEW); vec3 way = normalize(lies * (INV_VIEW_MATRIX * vec4(reflect(see, NORMAL), 0.0)).xyz); vec3 looks = lies * (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	float r = 0.07 + 0.16 * dull + lost; vec3 film = mix(vec3(0.90, 0.895, 0.88), vec3(0.42, 0.30, 0.19), dull * (0.85 + 0.3 * smoothstep(0.1, -0.1, slope.y)));
	ALBEDO = film; METALLIC = 1.0; ROUGHNESS = sqrt(r); EMISSION = film * mix(met(p, way, r * 0.8 + 0.015, bright), thrown(p, looks), 0.04 + 0.35 * dull) * mix(1.0, 0.7, dull); IRRADIANCE = vec4(0.0, 0.0, 0.0, 1.0); RADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
}

// A lamp held close to it is a small sun on every crease; an eye takes each of them for white and little more.
void light() {
	vec3 h = normalize(VIEW + LIGHT); float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0); float nh = clamp(dot(NORMAL, h), 0.0, 1.0); float a = max(ROUGHNESS * ROUGHNESS * 0.4, 0.022); float d = nh * nh * (a * a - 1.0) + 1.0;
	vec3 sent = LIGHT_COLOR * ATTENUATION * SPECULAR_AMOUNT * nl * (a * a / (PI * d * d)) * 0.009 + LIGHT_COLOR * ATTENUATION * nl * 0.010; SPECULAR_LIGHT += sent * ALBEDO / (1.0 + 0.45 * max(sent.r, max(sent.g, sent.b)));
}
