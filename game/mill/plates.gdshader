shader_type spatial;
// A stack of ceramic plates seen edge on, hot where gas and air meet across them. `load` is how far up the stack is at work.
uniform float load = 0.0; uniform float many = 132.0; uniform float clock = 0.0;
float hash(float n) { return fract(sin(n * 78.233) * 4375.85); }
void fragment() {
	float h = 1.0 - UV.y; float n = floor(h * many); float f = fract(h * many); float soft = clamp(fwidth(UV.y * many), 0.0, 1.0); float plate = mix(smoothstep(0.08, 0.30, f) * (1.0 - smoothstep(0.50, 0.72, f)), 0.42, smoothstep(0.35, 0.8, soft));
	// Some cracked long ago and stay dark; some only at one end.
	float dead = step(0.86, hash(n)); float half_dead = step(0.76, hash(n + 200.0)) * smoothstep(0.35, 0.55, abs(UV.x - step(0.5, hash(n + 300.0))));
	float on = (1.0 - smoothstep(load - 0.05, load + 0.03, h)) * smoothstep(0.0, 0.04, load) * (1.0 - dead) * (1.0 - half_dead * 0.85); float beat = 0.93 + 0.07 * sin(clock * (0.7 + hash(n + 50.0)) + n);
	float edge = smoothstep(0.0, 0.10, UV.x) * smoothstep(1.0, 0.90, UV.x);
	ALBEDO = mix(vec3(0.012), mix(vec3(0.050, 0.044, 0.038), vec3(0.022), dead), plate); ROUGHNESS = 0.8; SPECULAR = 0.2;
	EMISSION = mix(vec3(1.0, 0.13, 0.012), vec3(1.0, 0.25, 0.035), hash(n + 9.0)) * (plate * mix(0.75, 1.5, hash(n + 77.0)) + 0.06) * on * beat * mix(0.55, 1.0, edge);
}
