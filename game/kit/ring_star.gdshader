shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The hole in the middle of the ring, and what is seen in it: another sky. It is a square that turns to whoever looks (mill/mill_ring_look.gd), `wide`
// metres from its middle to its edge. Light that goes by near is bent, so what lies behind stands off from where it is; light that goes in comes from
// elsewhere. It is a window and no lamp: what one sees is another sky, with more stars in it than ours, and across it the edge of a world, early in
// its day, under a sun that is behind whoever looks and comes no further into sight than a sliver at the rim. Shut, it is as wide as a fist, with no more shine than all that light in so small a place comes to.
uniform sampler2D behind : hint_screen_texture, repeat_disable, filter_linear;
uniform float wide = 60.0;
uniform float mouth = 0.06;                   // how wide the hole is, metres from its middle
uniform float bends = 5.0;                    // Einstein's ring, metres
uniform sampler2D deep : hint_depth_texture, repeat_disable, filter_nearest;
uniform mat3 elsewhere = mat3(1.0);
uniform vec3 own_sun = vec3(0.70, 1.0, 0.80); // green-white, and no star of ours is that
const vec3 UNDER = vec3(-0.420, -0.905, 0.030); const float EDGE = 1.33; // which way is down there, and how far from that the edge of the world is, radians
const float ROUND = 1.25;                     // how far round one sees by the edge, a right angle being 1: a thin mouth, with little depth to it
// Their sun, low over that world, and to the left of and behind whoever looks in from the ship: so it is day at one end of what is seen, and just before sunrise at the other. It is nearer to them than ours is to us, so what it shines on is bright, and it shines out through here.
const vec3 SUN = vec3(-0.655, 0.330, -0.680);
varying vec3 at_; varying flat vec3 mid_;
float hash(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float noise(vec3 p) { vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y), mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p) { float v = 0.0; float a = 0.5; for (int i = 0; i < 5; i++) { v += a * noise(p); p = vec3(0.8 * p.x + 0.6 * p.y, 0.8 * p.y - 0.6 * p.x, p.z).yzx * 2.03 + 7.1; a *= 0.5; } return v; }
// `px`: how much of that sky one dot of the screen covers there, in radians. A star is a point: from however far, it is a dot and as bright as it is.
float stars(vec3 d, float scale, float rare, float px) {
	vec3 p = d * scale; vec3 cell = floor(p); float s = hash(cell); if (s < rare) return 0.0;
	vec3 at = cell + 0.35 + 0.3 * vec3(hash(cell + 1.0), hash(cell + 2.0), hash(cell + 3.0)); float fat = clamp(px * scale * 1.1, 0.04, 0.42);
	return (1.0 - smoothstep(0.0, fat, length(p - at))) * pow((s - rare) / (1.0 - rare), 3.0) * (1.0 - smoothstep(0.7, 1.6, px * scale));
}
vec3 sky(vec3 d, float px) {
	float gas = fbm(d * 3.0 + 11.0); float band = exp(-pow(dot(d, normalize(vec3(0.62, 0.70, 0.35))) * 2.4, 2.0)); float dark = smoothstep(0.30, 0.74, fbm(d * 5.0 + 4.0));
	vec3 col = vec3(0.0035, 0.0045, 0.0046) + vec3(0.012, 0.012, 0.011) * band * smoothstep(0.05, 0.85, gas) * (1.0 - 0.50 * dark);
	col += vec3(0.92, 1.0, 0.95) * stars(d, 13.0, 0.70, px) * 0.75 + vec3(1.0, 0.82, 0.60) * stars(d.yzx, 21.0, 0.86, px) * 0.45 + vec3(0.9, 0.95, 1.0) * stars(d.zxy, 40.0, 0.72 - band * 0.50, px) * 0.34;
	// The world: one is a fortieth of its half-width above it, so its edge goes across the whole hole. Its ground is where that way of looking meets a ball.
	vec3 c = normalize(UNDER); float a = acos(clamp(dot(d, c), -1.0, 1.0)); float on = 1.0 - smoothstep(EDGE - px * 0.6, EDGE + px * 0.6, a);
	if (on > 0.0) {
		float far_ = 1.0 / sin(EDGE); float down = min(a, EDGE - 1e-4); float t = far_ * cos(down) - sqrt(max(0.0, 1.0 - pow(far_ * sin(down), 2.0))); vec3 n = normalize(d * t - c * far_);
		float slant = max(-dot(n, d), 0.02); float day = smoothstep(-0.20, 0.30, dot(n, normalize(SUN))); float fine = mix(0.5, fbm(n * 75.0 + 4.0), smoothstep(0.10, 0.02, t * px / slant));
		vec3 ground_ = mix(vec3(0.010, 0.030, 0.042), vec3(0.082, 0.074, 0.056) * (0.6 + 0.8 * fine), smoothstep(0.50, 0.53, fbm(n * 6.1 + 2.7)));
		ground_ = mix(ground_, vec3(0.46, 0.47, 0.46), smoothstep(0.52, 0.72, fbm(n * vec3(34.0, 34.0, 15.0) + 3.0 + 2.6 * fbm(n * 14.0 + 9.0)) * 0.66 + fine * 0.36)); float thick = exp(-(slant - 0.02) / 0.16); // the more slantwise, the more air
		col = mix(col, vec3(0.0008) + (ground_ * (1.0 - 0.80 * thick) + vec3(0.100, 0.155, 0.180) * (thick * 1.5 + 0.05)) * mix(vec3(1.0), own_sun, 0.35) * day * 2.7, on);
	}
	// The air over it, from the side: as bright as it is day there, and red where the sun only just comes over.
	vec3 there = normalize(d - c * dot(d, c)); float up_ = dot(-c * sin(EDGE) + there * cos(EDGE), normalize(SUN)); float dawn = smoothstep(-0.34, 0.06, up_);
	col += mix(vec3(0.34, 0.13, 0.05), vec3(0.34, 0.52, 0.60), dawn) * dawn * 1.5 * exp(-abs(a - EDGE) / max(a > EDGE ? 0.022 : 0.030, px * 0.5));
	{ float far = acos(clamp(dot(d, normalize(SUN)), -1.0, 1.0)); float wide_ = max(0.030, px * 0.7); col += mix(vec3(1.0), own_sun, 0.4) * 14.0 * (1.0 - smoothstep(wide_ * 0.7, wide_ * 1.3, far)) * min(1.0, 0.008 / (wide_ * wide_)); }
	return col;
}
void vertex() { at_ = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; mid_ = MODEL_MATRIX[3].xyz; }
void fragment() {
	vec2 q = (UV - 0.5) * 2.0 * wide; q.y = -q.y; float b = length(q); vec2 way = q / max(b, 1e-5); float px = length(fwidth(q)) * 0.7071; float to = b / mouth; float dot_wide = px / mouth;
	// It has no outline. The nearer the rim, the more of either sky is squeezed into less, until all of both is there at once and comes to next to nothing:
	// so what is in it goes out toward the rim, and what is outside it comes in from there.
	float in_ = 1.0 - smoothstep(0.80 - dot_wide, 1.02 + dot_wide, to); vec3 col = vec3(0.0);
	if (in_ > 0.002) {
		float u = min(b / mouth, 0.9995); float turn = asin(u) * ROUND - 0.25 * log(1.0 - pow(u, 8.0)); // the nearer the rim, the further round one sees, and at the rim round without end
		vec3 d = elsewhere * vec3(way * sin(turn), -cos(turn)); d.z = -d.z; float cover = dot_wide * (ROUND / max(sqrt(1.0 - u * u), 0.03) + 2.0 * pow(u, 7.0) / max(1.0 - pow(u, 8.0), 0.002)); col = mix(sky(normalize(d), min(cover, 0.3)), vec3(0.012, 0.013, 0.013), smoothstep(0.12, 0.40, cover));
	}
	// What lies behind, moved outward; by the edge of the square it is where it was.
	float lens = max(bends, mouth * 1.02); float from = b - lens * lens / max(b, lens * 0.35) * smoothstep(wide * 0.96, wide * 0.55, b) * 0.9; vec2 shift_ = way * (from - b);
	vec2 metre = vec2(1.0) / (vec2(abs(dFdx(q.x)) + abs(dFdy(q.x)), abs(dFdx(q.y)) + abs(dFdy(q.y))) * VIEWPORT_SIZE);
	// What stands in front of the hole is not bent by it: where the moved place would show such a thing, that place stays where it was.
	vec2 seen = SCREEN_UV + vec2(shift_.x, -shift_.y) * metre; vec2 dot__ = 1.5 / VIEWPORT_SIZE; float nearest = max(max(textureLod(deep, seen, 0.0).r, textureLod(deep, seen + dot__, 0.0).r), max(textureLod(deep, seen - dot__, 0.0).r, max(textureLod(deep, seen + dot__ * vec2(1.0, -1.0), 0.0).r, textureLod(deep, seen + dot__ * vec2(-1.0, 1.0), 0.0).r))); if (nearest > FRAGCOORD.z) seen = SCREEN_UV; vec3 back = textureLod(behind, seen, 0.0).rgb;
	// Every star of our own sky is there a second time, close outside it: light that goes by at `to` times the rim is turned by 2 K(1 / to^2) less half a turn
	// (Ellis's mouth, one with no length), and K comes to log(4 / sqrt(1 - 1 / to^2)) there. The nearer, the more of them, and the fainter each.
	if (to > 1.0 && to < 1.7 && mouth > 2.0) {
		float bent = max(0.0, 2.0 * log(4.0 / sqrt(1.0 - 1.0 / (to * to))) - 3.14159); vec3 d = vec3(way * sin(bent), cos(bent)); float cover = dot_wide * 2.0 / (to * (to * to - 1.0));
		back += (vec3(1.0, 0.96, 0.90) * stars(d, 11.0, 0.80, min(cover, 0.13)) + vec3(0.86, 0.93, 1.0) * stars(d.yzx, 17.0, 0.84, min(cover, 0.085))) * 0.22 * smoothstep(1.7, 1.15, to) * smoothstep(1.0, 1.04 + dot_wide, to);
	}
	// While it is shut one sees a point: as bright as it is, and no bigger than an eye makes of it.
	float dot_ = max(px * 1.15, mouth); float point = exp(-b * b / (dot_ * dot_)) * smoothstep(px * 6.0, px * 1.5, mouth);
	ALBEDO = mix(back, col, in_ * (1.0 - smoothstep(px * 3.0, px * 1.0, mouth))) + mix(vec3(1.0), own_sun, 0.8) * point * clamp(mouth / 0.12, 0.45, 1.3);
}
