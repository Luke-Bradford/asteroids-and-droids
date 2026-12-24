shader_type spatial;
render_mode unshaded, cull_back;
// What is seen through the eye of a drum: drops of metal turning in the pull, touching nothing, running together and coming apart.
uniform float hot = 0.0; uniform float turn = 0.0;
varying vec2 at;
void vertex() { at = VERTEX.xz / 0.82; }
void fragment() {
	float much = 0.0; float near = 0.0;
	for (int k = 0; k < 9; k++) {
		float n = float(k); float r = 0.18 + 0.52 * fract(n * 0.618); float a = turn * (1.5 - r) + n * 2.4; vec2 p = vec2(cos(a), sin(a)) * r * (1.0 + 0.10 * sin(turn * 1.7 + n * 3.1));
		float big = 0.05 + 0.07 * fract(n * 0.37 + 0.2); float d = length((at - p) * vec2(1.0 + 0.15 * sin(turn * 3.0 + n), 1.0)); much += big * big / (d * d + 0.0004); near += big * exp(-d * 5.0);
	}
	float drop = smoothstep(0.85, 1.15, much); float rim = smoothstep(1.0, 3.5, much); float deep = 1.0 - smoothstep(0.75, 1.0, length(at));
	vec3 glow = vec3(1.0, 0.30, 0.07) * near * 1.9 + vec3(0.05, 0.02, 0.01); vec3 metal = mix(vec3(1.0, 0.34, 0.08) * 1.6, vec3(1.0, 0.72, 0.38) * 3.6, rim);
	ALBEDO = mix(vec3(0.004), mix(glow, metal, drop), hot) * mix(0.35, 1.0, deep);
}
