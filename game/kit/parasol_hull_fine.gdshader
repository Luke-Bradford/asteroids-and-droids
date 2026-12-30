shader_type spatial;
render_mode ambient_light_disabled, depth_draw_never, cull_back;
// Lines, rails and rungs: never thinner than a pixel, and let through instead, as on the Harrow (harrow_fine.gdshader).
#define SMALL
#include "res://kit/parasol_light.gdshaderinc"
varying float thin;
void vertex() {
	float r = UV.x; vec3 middle = VERTEX - NORMAL * r; float size = length(MODEL_MATRIX[0].xyz); float far = -(MODELVIEW_MATRIX * vec4(middle, 1.0)).z; float pixel = abs(2.0 * max(far, 0.05) / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y)) / size;
	float now = max(r, pixel * 0.62); VERTEX = middle + NORMAL * now; thin = r / now; spot = middle; looks = NORMAL;
}
void fragment() {
	vec3 n = normalize(looks); ALBEDO = paint; ROUGHNESS = 1.0 - gloss; METALLIC = metal * 0.5; vec3 to = lamp_at - spot; float far2 = dot(to, to);
	vec4 lamps = vec4(COLOR.r, COLOR.g, sqrt(clamp(smoothstep(0.25, 0.75, dot(-to / sqrt(far2), lamp_to)) * 0.7 / (0.3 + far2), 0.0, 1.0)), COLOR.a);
	EMISSION = lit(spot, n, n, lamps, COLOR.b) * mix(paint, paint * burns, has_had(spot, vec3(0.0, 1.0, 0.0), COLOR.a)); ALPHA = clamp(thin, 0.0, 1.0) * smoothstep(0.02, 0.06, thin);
}
void light() { if (!LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * ATTENUATION * LIGHT_COLOR / PI; }
