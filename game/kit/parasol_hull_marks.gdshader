shader_type spatial;
render_mode ambient_light_disabled, depth_draw_never;
// What is painted on her: only how much paint is left is in the picture.
#define SMALL
#include "res://kit/parasol_light.gdshaderinc"
uniform sampler2D marks : repeat_disable, filter_linear_mipmap_anisotropic;
void vertex() { spot = VERTEX; looks = NORMAL; }
void fragment() {
	vec3 n = normalize(looks); ALBEDO = paint; ROUGHNESS = 0.6; vec3 to = lamp_at - spot; float far2 = dot(to, to); vec3 dir = to / sqrt(far2);
	vec4 lamps = vec4(COLOR.r, COLOR.g, sqrt(clamp(max(dot(n, dir), 0.0) * smoothstep(0.25, 0.75, dot(-dir, lamp_to)) * 1.6 / (0.3 + far2), 0.0, 1.0)), COLOR.a);
	EMISSION = paint * lit(spot, n, n, lamps, COLOR.b); ALPHA = texture(marks, UV).r * 0.94;
}
void light() { if (!LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * ATTENUATION * LIGHT_COLOR / PI; }
