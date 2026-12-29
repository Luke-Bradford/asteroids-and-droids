shader_type spatial;
render_mode ambient_light_disabled, depth_draw_never;
// What is painted on her: only how much paint is left is in the picture.
#define SMALL
#include "res://kit/harrow.gdshaderinc"
uniform sampler2D marks : repeat_disable, filter_linear_mipmap_anisotropic;
void fragment() {
	if (gone_from(spot, FRAGCOORD.xy)) discard;
	vec3 n = normalize(looks); sunny = COLOR.a; ALBEDO = paint; ROUGHNESS = 0.7;
	float back = pow(clamp(dot(n, normalize(fill_from)) * 0.5 + 0.5, 0.0, 1.0), 1.5);
	EMISSION = paint * (flood_light * roots(COLOR.r) * flood_most * 1.3 * power + window_light * roots(COLOR.g) * window_most * home + (fill * back + around) * COLOR.b);
	// The third more is the shine the plate under it has, that is worked out in full there.
	ALPHA = texture(marks, UV).r * 0.92;
}
void vertex() { spot = VERTEX; looks = NORMAL; }
void light() {
	float a = ATTENUATION * (LIGHT_IS_DIRECTIONAL ? sunny * sun_held : 1.0);
	DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * a * LIGHT_COLOR / PI;
}
