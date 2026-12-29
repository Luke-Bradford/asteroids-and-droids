shader_type spatial;
render_mode unshaded, shadows_disabled;
// Another droid's eye, on old glass. Its camera is worse than one's own and so is the way it is sent: grey or badly balanced, coarse, a
// picture every so often, and whole lines that never come when it is far away.
uniform sampler2D view : source_color, repeat_disable, filter_linear;
uniform vec2 dots = vec2(400.0, 260.0);
uniform float grey = 1.0;
uniform vec3 balance = vec3(1.0);
uniform float bulge = 0.2;
uniform float noise = 0.06;
uniform float lost = 0.0;
uniform float gain = 1.0;
uniform int beat = 0;

float pick(uvec2 v) { v = v * 1664525u + 1013904223u; v.x += v.y * 1664525u; v.y += v.x * 1664525u; v ^= v >> 16u; v.x += v.y * 1664525u; return float((v.x ^ (v.x >> 16u)) & 0xFFFFu) / 65535.0; }

void fragment() {
	vec2 d = UV - 0.5; vec2 p = d * 2.0 * vec2(dots.x / dots.y, 1.0) / length(vec2(dots.x / dots.y, 1.0)); float r2 = dot(p, p);
	vec2 q = abs(d) * vec2(1.14, 0.74) - vec2(0.57, 0.37) + 0.055; if (length(max(q, 0.0)) > 0.050) discard;
	vec2 at = 0.5 + d * (1.0 + bulge * r2) / (1.0 + bulge); uvec2 dot_ = uvec2(at * dots); uint b = uint(beat);
	// A line that did not come is the last one that did, dragged on, or nothing but noise. They go in bands.
	float band = pick(uvec2(dot_.y / 9u, b * 3u + 1u)); float line = pick(uvec2(dot_.y, b * 3u + 2u)); bool gone = line < lost * (band < 0.25 ? 2.2 : 0.12);
	vec2 from = gone ? vec2(at.x + (line - 0.05) * 0.5 * lost, (floor(float(dot_.y) / 5.0) * 5.0 + 0.5) / dots.y) : at;
	vec3 c = textureLod(view, from, 0.0).rgb * gain; float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(c, vec3(l), grey) * balance;
	float n = pick(dot_ + uvec2(b * 7u, b * 13u)) + pick(dot_ + uvec2(b * 31u, b * 5u)) - 1.0; c = sqrt(max(c, 0.0)); c += n * noise * (0.4 + 0.6 * exp(-l * 6.0)); if (gone) c = c * 0.7 + 0.05;
	c = 0.035 * balance + max(c, 0.0) * 0.965; c *= c;
	// The glass itself: rows of its own, and less light toward its edge.
	float rows = 0.88 + 0.12 * cos(at.y * dots.y * 6.2832);
	ALBEDO = c * rows * (1.0 - 0.35 * r2) * 1.5;
}
