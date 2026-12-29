shader_type spatial;
render_mode depth_draw_never;
#include "res://kit/harrow_near.gdshaderinc"
// Paint, labels and scrapes on what is out in the sun: see mark.gdshader and skin.gdshaderinc.
uniform sampler2D sheet : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform bool by_air = false;

void fragment() {
	vec4 c = texture(sheet, UV); vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	ALBEDO = c.rgb; ALPHA = c.a; ROUGHNESS = 0.6; SPECULAR = 0.35;
	IRRADIANCE = vec4(fill * pow(clamp(dot(n, normalize(fill_from)) * 0.5 + 0.5, 0.0, 1.0), 1.5) + around, 1.0);
}
