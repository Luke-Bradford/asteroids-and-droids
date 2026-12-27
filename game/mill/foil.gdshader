shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Thin film of metal laid over a droid to keep its heat in: creased into small flat facets, each of which catches the light by itself.
// Laid on in panels, with a stitched seam between them.
uniform vec3 hue : source_color = vec3(0.93, 0.86, 0.72);
uniform float facets = 34.0;
uniform float panels = 7.0;
varying vec3 at;
varying vec3 out_;

vec3 hash(vec3 p) { p = vec3(dot(p, vec3(127.1, 311.7, 74.7)), dot(p, vec3(269.5, 183.3, 246.1)), dot(p, vec3(113.5, 271.9, 124.6))); return fract(sin(p) * 43758.5453); }

void vertex() { at = VERTEX; out_ = NORMAL; }

void fragment() {
	// The nearest of some scattered points owns this one: that gives a facet, and how near the next is gives the crease between.
	vec3 p = at * facets; vec3 cell = floor(p); float one = 9.0; float two = 9.0; vec3 whose = vec3(0.0);
	for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
		vec3 c = cell + vec3(float(x), float(y), float(z)); vec3 h = hash(c); float d = distance(p, c + h);
		if (d < one) { two = one; one = d; whose = h; } else if (d < two) { two = d; }
	}
	float crease = smoothstep(0.10, 0.0, two - one);
	vec3 n = normalize(out_ + (whose - 0.5) * 0.62); NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(n, 0.0)).xyz);
	float seam = abs(fract(at.z * panels) - 0.5) * 2.0; float line = smoothstep(0.93, 0.97, seam); float stitch = step(0.45, fract((at.x + at.y) * 90.0)) * smoothstep(0.965, 0.985, seam);
	ALBEDO = mix(hue * (0.80 + 0.28 * whose.x), hue * 0.42, max(crease * 0.45, line * 0.5)); ALBEDO = mix(ALBEDO, vec3(0.16, 0.15, 0.13), stitch);
	METALLIC = 0.94 * (1.0 - stitch); ROUGHNESS = 0.20 + 0.18 * whose.y + 0.2 * crease; SPECULAR = 0.6;
}
