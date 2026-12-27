shader_type spatial;
render_mode depth_draw_never;
// Paint, labels and stains out of the sheet of marks. They take the light their place gets, from the same page as what they lie on.
uniform sampler2D sheet : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform sampler2D lamps : repeat_disable, filter_linear_mipmap, hint_default_black;
uniform sampler2D stair : repeat_disable, filter_linear_mipmap, hint_default_black;
uniform float lamps_on = 0.0;
uniform float stair_on = 0.0;

void fragment() {
	vec4 c = texture(sheet, UV);
	ALBEDO = c.rgb; ALPHA = c.a; ROUGHNESS = 0.6; SPECULAR = 0.35;
	IRRADIANCE = vec4(texture(lamps, UV2).rgb * lamps_on + texture(stair, UV2).rgb * stair_on, 1.0);
}
