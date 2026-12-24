shader_type spatial;
render_mode cull_disabled;
// Grains on their way home: each instance is one, and works out for itself where it has got to between the cut and the throat.
// They leave the rock glowing, go slowly at first and then faster, and turn about the line of the pull as they close on it.
uniform vec3 from; uniform vec3 to;
uniform float run;
uniform float thick = 0.0;
varying float gone; varying float shade;
float odd(float n) { return fract(sin(n * 12.9898) * 43758.5453); }
void vertex() {
	float n = float(INSTANCE_ID) + 1.0; float t = fract(odd(n) + run * mix(0.7, 1.3, odd(n + 0.3))); float s = mix(t * t, t, 0.35); gone = s; shade = mix(0.5, 1.5, odd(n + 0.9));
	vec3 way = normalize(to - from); vec3 side = normalize(cross(way, vec3(0.0, 1.0, 0.0))); vec3 up = cross(side, way);
	float a = odd(n + 0.5) * 6.2832 + s * 5.0; float wide = 1.3 * pow(odd(n + 0.7), 0.8) * mix(0.7, 1.0, s) * smoothstep(0.0, 0.10, s) + 0.1;
	float big = mix(0.020, 0.085, pow(odd(n + 0.1), 5.0)) * smoothstep(0.0, 0.03, s) * smoothstep(1.0, 0.985, s) * step(odd(n + 0.2), thick);
	float r = run * 40.0 * (odd(n + 0.6) - 0.5) + n; mat3 spin = mat3(vec3(cos(r), sin(r), 0.0), vec3(-sin(r), cos(r), 0.0), vec3(0.0, 0.0, 1.0)); mat3 lie = mat3(side, up, way);
	VERTEX = mix(from, to, s) + (side * cos(a) + up * sin(a)) * wide + lie * spin * VERTEX * big; NORMAL = lie * spin * NORMAL;
}
void fragment() {
	ALBEDO = vec3(0.13, 0.115, 0.10) * shade; ROUGHNESS = 0.8; METALLIC = 0.2;
	EMISSION = vec3(1.0, 0.30, 0.06) * (2.4 * exp(-gone * 14.0) + 0.55 * exp(-gone * 3.5)) * shade;
}
