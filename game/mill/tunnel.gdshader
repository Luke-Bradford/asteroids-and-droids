shader_type canvas_item;
// On the way through a hoop: the other end, small and far off, coming up all round.
uniform float open = 0.0;
uniform float ratio = 1.78;
void fragment() {
	vec2 p = (UV - 0.5) * vec2(ratio, 1.0); float r = length(p); float edge = open * 1.15; float ring = exp(-pow((r - edge) / (0.015 + edge * 0.05), 2.0));
	COLOR = vec4(vec3(0.30, 0.42, 0.50) * ring * 0.35 * smoothstep(0.0, 0.1, open), smoothstep(edge - 0.02 - edge * 0.12, edge + 0.01, r));
}
