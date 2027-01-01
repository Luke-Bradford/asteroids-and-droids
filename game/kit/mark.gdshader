shader_type spatial;
render_mode depth_draw_never;
#define OWN_AIR
#include "res://kit/air.gdshaderinc"
// Paint, labels and stains out of the sheet of marks. They take the light their place gets, from the same page as what they lie on.
uniform sampler2D sheet : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform sampler2D lamps : repeat_disable, filter_linear_mipmap, hint_default_black;
uniform sampler2D stair : repeat_disable, filter_linear_mipmap, hint_default_black;
uniform vec4 inked = vec4(0.0); // one ink for all of it, by how much: pale letters on what is dark
uniform bool by_air = false; // see skin.gdshader
uniform float stopped = 0.0; // and for this

void fragment() {
	vec4 c = texture(sheet, UV);
	ALBEDO = mix(c.rgb, inked.rgb, inked.a) * (1.0 - stopped); ALPHA = c.a; ROUGHNESS = 0.6; SPECULAR = 0.35;
	if (by_air) IRRADIANCE = air_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz));
	else IRRADIANCE = vec4(texture(lamps, UV2).rgb * lamps_on + texture(stair, UV2).rgb * stair_on, 1.0);
}
