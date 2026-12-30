shader_type spatial;
render_mode depth_draw_never;
#include "res://kit/ring.gdshaderinc"
// Paint, labels and chalk on what is out at the ring: see mark.gdshader and skin.gdshaderinc.
uniform sampler2D sheet : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform bool by_air = false;

void fragment() {
	vec4 c = texture(sheet, UV);
	ALBEDO = c.rgb; ALPHA = c.a; ROUGHNESS = 0.7; SPECULAR = 0.25;
	IRRADIANCE = vec4(thrown((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz - ground, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz)), 1.0);
}
