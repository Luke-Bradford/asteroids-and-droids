shader_type spatial;
// A bar being drawn out of its die. The mesh is one metre long and three inches through; INSTANCE_CUSTOM says how long it is now, how hot its
// root is, which metal it is, and a number of its own.
uniform float glow = 1.0;
varying float out_by; varying float heat; varying float red; varying float odd;
void vertex() { out_by = (VERTEX.y + 0.5) * INSTANCE_CUSTOM.x; VERTEX.y = out_by; heat = INSTANCE_CUSTOM.y; red = INSTANCE_CUSTOM.z; odd = INSTANCE_CUSTOM.w; }
void fragment() {
	// Drawn a step at a time, so there is a faint ring at every step.
	float ring = smoothstep(0.75, 1.0, abs(fract(out_by * 46.0 + odd) * 2.0 - 1.0)); float scale = fract(sin(floor(out_by * 23.0) + odd * 91.0) * 437.5);
	ALBEDO = mix(vec3(0.34, 0.35, 0.36), vec3(0.62, 0.27, 0.13), red) * mix(0.62, 1.0, scale) * (1.0 - ring * 0.45); METALLIC = 0.85; ROUGHNESS = mix(0.38, 0.62, scale);
	float hot = heat * exp(-out_by * 4.2); EMISSION = mix(vec3(1.0, 0.09, 0.01), vec3(1.0, 0.48, 0.14), hot) * hot * hot * 22.0 * glow;
}
