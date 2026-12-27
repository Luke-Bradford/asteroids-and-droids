shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;
// Steel as it cools, laid over whatever it is made of. What is thin and what stands at an end goes dark first, and scale forms on it in
// patches that shine less than the steel between them: so at the last it is lit from inside in a few places, and is not a red thing.
uniform float warm = 1.0;
uniform float half_long = 4.0;
uniform sampler2D grime : repeat_enable, filter_linear_mipmap;
varying vec3 at;
void vertex() { at = VERTEX; }
void fragment() {
	float ends = smoothstep(1.4, 0.0, half_long - max(abs(at.x), abs(at.z)));
	vec2 lie = vec2(at.x + at.z, at.y + (at.z - at.x) * 0.3); float scale = textureLod(grime, lie * vec2(0.16, 0.5), 4.0).r * 0.7 + textureLod(grime, lie * vec2(0.7, 1.9), 2.0).r * 0.3;
	float t = warm - (1.0 - warm) * (0.30 * COLOR.g + 0.42 * ends) - (1.0 - warm) * (scale - 0.5) * 0.75;
	// Black, a dull red that can only be seen in the dark, cherry, orange, near white.
	vec3 c = mix(vec3(0.0), vec3(0.055, 0.005, 0.0), smoothstep(0.10, 0.36, t));
	c = mix(c, vec3(0.50, 0.075, 0.008), smoothstep(0.34, 0.58, t));
	c = mix(c, vec3(1.7, 0.62, 0.13), smoothstep(0.56, 0.78, t));
	c = mix(c, vec3(3.2, 1.75, 0.70), smoothstep(0.76, 1.0, t));
	ALBEDO = c;
}
