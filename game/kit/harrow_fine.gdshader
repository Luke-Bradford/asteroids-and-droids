shader_type spatial;
render_mode ambient_light_disabled, depth_draw_never, cull_back;
// Rails, rungs, stays and ropes. From three hundred metres a rail is a twentieth of a pixel across: drawn as it is, it is there in one picture
// and gone in the next. So nothing here is drawn thinner than one pixel, and is instead let through by as much as it was made too wide.
#define SMALL
#include "res://kit/harrow.gdshaderinc"
varying float thin;
void vertex() {
	float r = UV.x; vec3 middle = VERTEX - NORMAL * r; float far = -(MODELVIEW_MATRIX * vec4(middle, 1.0)).z; float pixel = 2.0 * max(far, 0.05) / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y); pixel = abs(pixel);
	float now = max(r, pixel * 0.62); VERTEX = middle + NORMAL * now; thin = r / now; spot = VERTEX; looks = NORMAL;
}
void fragment() {
	if (gone_from(spot, FRAGCOORD.xy)) discard;
	vec3 n = normalize(looks); sunny = COLOR.a; vec3 col = paint; ALBEDO = col; ROUGHNESS = 1.0 - gloss; METALLIC = metal * 0.5;
	float back = pow(clamp(dot(n, normalize(fill_from)) * 0.5 + 0.5, 0.0, 1.0), 1.5);
	EMISSION = col * (flood_light * roots(COLOR.r) * flood_most * power + window_light * roots(COLOR.g) * window_most * home + (fill * back + around) * COLOR.b);
	ALPHA = clamp(thin, 0.0, 1.0) * smoothstep(0.02, 0.06, thin);
}
void light() {
	float a = ATTENUATION * (LIGHT_IS_DIRECTIONAL ? sunny * sun_held : 1.0);
	DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * a * LIGHT_COLOR / PI;
	SPECULAR_LIGHT += shine(NORMAL, LIGHT, VIEW, ROUGHNESS, mix(vec3(0.04), ALBEDO, METALLIC)) * a * LIGHT_COLOR;
}
