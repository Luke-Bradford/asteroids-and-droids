shader_type spatial;
render_mode depth_draw_never;
// Paint and labels and the marks of hands under the Parasol's shade: see mark.gdshader. The sun has had some of them.
#include "res://kit/shaft.gdshaderinc"
uniform sampler2D sheet : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform bool by_air = false;

void fragment() {
	vec4 c = texture(sheet, UV); vec3 n = lies * normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 p = lies * ((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz - ground);
	ALBEDO = mix(c.rgb, c.rgb * 0.8 + 0.12, sunned(p, n) * 0.6); ALPHA = c.a * (1.0 - 0.35 * sunned(p, n)); ROUGHNESS = 0.6; SPECULAR = 0.35;
	IRRADIANCE = vec4(thrown(p, n), 1.0);
}
