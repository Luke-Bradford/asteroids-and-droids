shader_type spatial;
render_mode unshaded;
uniform sampler2D picture : source_color, filter_linear_mipmap;
uniform float lines = 270.0;
uniform float power = 1.0;
void fragment() {
	vec2 uv = UV;
	vec3 col = texture(picture, uv).rgb;
	vec3 bloom = textureLod(picture, uv, 3.0).rgb;
	col = col * 1.25 + bloom * 0.3;
	float fade = clamp(1.0 - fwidth(uv.y * lines) * 1.5, 0.0, 1.0);
	col *= 1.0 - 0.16 * fade * (0.5 + 0.5 * cos(uv.y * lines * 6.2831));
	vec2 e = min(uv, 1.0 - uv);
	col *= smoothstep(0.0, 0.02, min(e.x, e.y));
	float glance = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 3.0);
	ALBEDO = col * power + vec3(0.010, 0.012, 0.012) + vec3(0.02, 0.025, 0.03) * glance;
}
