shader_type spatial;
render_mode unshaded, blend_add, cull_back, shadows_disabled, fog_disabled;
uniform vec3 col : source_color = vec3(0.25, 0.8, 1.0);
uniform float power = 1.0;
void fragment() {
	float facing = clamp(dot(normalize(NORMAL), normalize(VIEW)) , 0.0, 1.0);
	float core = pow(facing, 9.0); float halo = pow(facing, 2.0) * 0.18;
	float flow = 0.82 + 0.18 * sin(UV.y * 900.0 - TIME * 60.0);
	ALBEDO = (vec3(1.0) * core * 7.0 + col * halo * 9.0) * flow * power;
}
