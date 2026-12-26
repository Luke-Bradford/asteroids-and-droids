shader_type spatial;
render_mode cull_disabled;
// The line that is carried, from end to end. The mesh is a straight tube of unit length, bent here to where it runs, so that it costs
// nothing to move. Far off it is drawn no thinner than a line that can be seen, and dimmer for it, or it would crawl.
uniform vec3 from; uniform vec3 to; uniform vec3 bow; uniform float metres = 1.0; uniform float thick = 0.013;
uniform vec3 paint = vec3(0.112, 0.094, 0.070);
varying float gone; varying float dim;
vec3 on(float u) { return mix(from, to, u) + bow * 4.0 * u * (1.0 - u); }
void vertex() {
	float u = UV.y; vec3 p = on(u); vec3 d = normalize(to - from + bow * 4.0 * (1.0 - 2.0 * u) + vec3(1e-5, 0.0, 0.0)); vec3 x = normalize(cross(d, abs(d.y) > 0.98 ? vec3(1, 0, 0) : vec3(0, 1, 0))); vec3 y = cross(x, d);
	float far = distance(p, CAMERA_POSITION_WORLD); float r = max(thick, far * 0.00105); dim = thick / r; float a = UV.x * TAU; vec3 out_ = x * cos(a) + y * sin(a); VERTEX = p + out_ * r; NORMAL = out_; gone = (1.0 - u) * metres;
}
void fragment() {
	if (length(VERTEX) < 0.32) discard; // nobody sees the inside of it, with their eyes where it runs
	float near = 1.0 - smoothstep(0.25, 0.8, fwidth(gone * 14.0)); float s = fract(UV.x * 3.0 - gone * 14.0) - 0.5; float crown = mix(0.7, sqrt(max(0.0, 1.0 - 4.0 * s * s)), near);
	// Every ten metres back from the end that is carried, a band that throws light back, to tell how far. The side of it towards home is orange.
	float at = fract(gone / 10.0) * 10.0 - 5.0; float band = smoothstep(0.30, 0.26, abs(at)); vec3 mark = mix(vec3(0.62), vec3(0.75, 0.20, 0.03), smoothstep(-0.02, 0.02, at)); float worn = 0.65 + 0.35 * sin(gone * 1.7) * sin(gone * 0.61 + 2.0); ALBEDO = mix(paint * worn * (0.45 + 0.55 * crown), mark, band) * mix(0.8, 1.0, dim); ROUGHNESS = 0.85; SPECULAR = 0.2; EMISSION = ALBEDO * mix(0.16, 0.55, band);
}
