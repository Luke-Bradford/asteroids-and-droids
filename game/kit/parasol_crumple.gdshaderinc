// Thin film that has been folded small, and hung out: flat pieces, each turned its own way, with a sharp crease between one and the next.
// `at`: metres. Gives which way this piece leans, how bright a piece it is, and how near one is to a crease.
vec2 crumple_of(vec2 c) { vec3 q = fract(vec3(c.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
vec4 crumpled(vec2 at) {
	vec2 base = floor(at); vec2 f = fract(at); float near = 9.0; float next = 9.0; vec2 id = vec2(0.0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = vec2(float(x), float(y)); float d = length(o + crumple_of(base + o) - f); if (d < near) { next = near; near = d; id = base + o; } else if (d < next) next = d; }
	vec2 h = crumple_of(id + 17.0); return vec4(h - 0.5, crumple_of(id + 5.0).x, 1.0 - smoothstep(0.0, 0.10, next - near));
}
