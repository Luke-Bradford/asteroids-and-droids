shader_type spatial;
// Thick glass chilled from behind and lit from its edges. The light runs inside it and only gets out where frost touches the face,
// so the frost shines and bare glass stays black. UV is over the whole pane, up is up.
uniform float level = 0.0; uniform float live = 0.0; uniform vec2 mark = vec2(0.4, 0.5); uniform float hand = 0.0; uniform float good = 0.0; uniform vec2 size = vec2(0.42, 1.32); uniform float odd = 0.0;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap_anisotropic; uniform sampler2D feathers : repeat_disable, filter_linear_mipmap_anisotropic;
float hash(float n) { return fract(sin(n * 91.7 + odd * 13.1) * 437.5); }
float stroke(vec2 p, vec2 a, vec2 b, float r) { vec2 d = b - a; return length(p - a - d * clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0)) - r; }
void fragment() {
	vec2 p = vec2(UV.x - 0.5, 1.0 - UV.y) * size; float big = texture(grain, p * 0.9 + odd).r; float fine = texture(grain, p * 5.0 + odd * 0.3).r; float fern = 1.0 - abs(texture(grain, vec2(p.x * 3.1 + p.y * 1.4, p.y * 1.1) + odd).r * 2.0 - 1.0);
	// It climbs in tongues, thin at the top and thick where the line comes in.
	float under = level * size.y + (big - 0.5) * 0.10 + (fern - 0.6) * 0.05 - p.y; float ice = smoothstep(0.0, 0.05, under) * smoothstep(0.004, 0.02, level); float thick = smoothstep(0.0, 0.55, under);
	// Feathers of frost. Between them the glass stays bare until the frost is old and thick.
	float grown = smoothstep(0.03, 0.62, texture(feathers, vec2(odd > 0.3 ? 1.0 - UV.x : UV.x, UV.y)).r); ice *= mix(grown, 0.30 + 0.70 * grown, thick);
	// A palm and four long fingers.
	vec2 q = p - vec2(-0.015, size.y * mark.x * 0.70); float palm = stroke(q, vec2(-0.022, 0.0), vec2(0.020, 0.012), 0.034);
	palm = min(palm, stroke(q, vec2(-0.036, 0.030), vec2(-0.066, 0.158), 0.0085)); palm = min(palm, stroke(q, vec2(-0.012, 0.040), vec2(-0.020, 0.196), 0.0090)); palm = min(palm, stroke(q, vec2(0.014, 0.040), vec2(0.027, 0.186), 0.0088)); palm = min(palm, stroke(q, vec2(0.036, 0.030), vec2(0.072, 0.140), 0.0080));
	float melted = (1.0 - smoothstep(-0.004, 0.010, palm + (fine - 0.5) * 0.010)) * smoothstep(0.0, 0.25, hand); ice *= 1.0 - melted * smoothstep(0.0, 1.0, hand + 0.25);
	// Below the print, where it ran.
	ice *= 1.0 - (1.0 - smoothstep(0.0012, 0.0035, abs(q.x + 0.018 + sin(q.y * 60.0) * 0.002))) * step(q.y, 0.0) * smoothstep(-0.16, -0.02, q.y) * hand;
	float cut = 0.0;
	for (int k = 0; k < 9; k++) { float n = float(k); float y = mix(mark.x, mark.y, (n + 0.5) / 9.0) * size.y + (hash(n) - 0.5) * 0.008; vec2 a = vec2(mix(-0.17, -0.02, hash(n + 20.0)), y); vec2 b = vec2(mix(0.02, 0.17, hash(n + 40.0)), y + (hash(n + 60.0) - 0.5) * 0.012); cut = max(cut, 1.0 - smoothstep(0.0, 0.0016, stroke(p, a, b, 0.0006))); }
	float side = exp(-(size.x * 0.5 - abs(p.x)) * 9.0); float lit = live * (0.30 + 0.9 * side);
	ALBEDO = mix(vec3(0.008, 0.012, 0.014), vec3(0.27, 0.32, 0.35) * mix(0.6, 1.1, fine), ice); ALBEDO = mix(ALBEDO, vec3(0.62, 0.63, 0.60), cut * 0.55);
	ROUGHNESS = mix(0.12 + 0.10 * big, 0.85, ice); SPECULAR = 0.5; EMISSION = vec3(0.50, 0.78, 1.0) * (ice * ice * mix(0.35, 1.0, fine) * lit * (0.34 + 0.75 * good) + cut * lit * 0.35 * (1.0 - good)) + vec3(0.35, 1.0, 0.62) * cut * live * good * 1.1;
}
