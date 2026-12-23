shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
// Light going past is not seen. What shows of a beam is the grit it catches on the way, so
// in clean vacuum there is next to nothing, and in a cloud of cuttings a bright bar.
uniform vec3 col : source_color = vec3(0.25, 0.8, 1.0);
uniform float power = 1.0;
uniform float grit = 1.0;
uniform float reach = 4.0;
float hash(float n) { return fract(sin(n * 91.7) * 43758.5); }
void fragment() {
	float facing = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	float along = UV.y * reach; float cell = along * 1.6 + TIME * 3.0;
	float mote = smoothstep(0.80, 1.0, hash(floor(cell))) * (1.0 - abs(fract(cell) - 0.5) * 2.0) + smoothstep(0.9, 1.0, hash(floor(cell * 4.3) + floor(TIME * 24.0)));
	float body = pow(facing, 6.0) * 3.2 + pow(facing, 2.0) * 0.35;
	ALBEDO = (col * body + vec3(pow(facing, 12.0)) * 2.0) * power * (0.035 + grit * 0.75 + mote * (0.12 + grit * 1.6));
}
