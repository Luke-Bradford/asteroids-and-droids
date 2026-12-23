shader_type spatial;
// A thin jacketed cable with one clear thread wound through it. Light runs along the thread the
// way the current goes, faster for more of it, and the colour says how hard the source is working.
uniform float live = 0.0;     // 0 dead, 1 has a supply
uniform float run = 0.0;      // how far the pulses have travelled, metres
uniform float amount = 0.0;   // 0 to 1, how much it carries
uniform vec3 hue : source_color = vec3(0.25, 0.85, 1.0);
void fragment() {
	float wind = abs(fract(UV.x + UV.y * 2.6) - 0.5) * 2.0; float thread = smoothstep(0.80, 0.90, wind);
	float rib = 0.5 + 0.5 * sin(UV.y * 900.0 + UV.x * 6.2831853); float pulse = pow(0.5 + 0.5 * cos((UV.y - run) * 6.2831853 / 0.55), 6.0);
	ALBEDO = mix(vec3(0.030, 0.032, 0.036) * (0.8 + rib * 0.4), vec3(0.10, 0.12, 0.13), thread); ROUGHNESS = mix(0.55, 0.15, thread); SPECULAR = 0.5;
	EMISSION = hue * thread * live * (0.35 + pulse * amount * 7.0 + amount * 0.6);
}
