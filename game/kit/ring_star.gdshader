shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The hole in the middle of the ring, and what is seen in it: another sky. It is a square that turns to whoever looks (mill/mill_ring_look.gd), `wide`
// metres from its middle to its edge. Light that goes by near is bent, so what lies behind stands off from where it is; light that goes in comes from
// elsewhere. It is a window and no lamp: one looks out low over a world, whose edge goes across it from side to side as a horizon does, in
// the day of a sun that is not in sight; above that it is dark, with their stars. Shut, it is as wide as a fist, with no more shine than all that light in so small a place comes to.
uniform sampler2D behind : hint_screen_texture, repeat_disable, filter_linear;
uniform float wide = 60.0;
uniform float mouth = 0.06;                   // how wide the hole is, metres from its middle
uniform float bends = 5.0;                    // Einstein's ring, metres
uniform sampler2D deep : hint_depth_texture, repeat_disable, filter_nearest;
uniform mat3 elsewhere = mat3(1.0);
uniform vec3 own_sun = vec3(0.70, 1.0, 0.80); // green-white, and no star of ours is that
const vec3 UNDER = vec3(-0.270, -0.955, 0.030); const float EDGE = 1.33; // which way is down there, and how far from that the edge of the world is, radians
const float ROUND = 1.25;                     // how far round one sees by the edge, a right angle being 1: a thin mouth, with little depth to it
// Their sun, behind whoever looks in from the ship. It is nearer to them than ours is to us, so what it shines on is bright, and it shines out through here.
const vec3 SUN = vec3(-0.300, 0.740, -0.600);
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
	float gas = fbm(d * 1.6 + 11.0); float band = exp(-pow(dot(d, normalize(vec3(0.62, 0.70, 0.35))) * 2.4, 2.0)); float dark = smoothstep(0.44, 0.60, fbm(d * 4.0 + 4.0));
	vec3 col = vec3(0.0035, 0.0045, 0.0046) + vec3(0.085, 0.094, 0.086) * band * smoothstep(0.30, 0.75, gas) * (1.0 - 0.92 * dark);
	col += vec3(0.92, 1.0, 0.95) * stars(d, 13.0, 0.80, px) * 0.75 + vec3(1.0, 0.82, 0.60) * stars(d.yzx, 21.0, 0.86, px) * 0.45 + vec3(0.9, 0.95, 1.0) * stars(d.zxy, 60.0, 0.80 - band * 0.25, px) * 0.22;
	// The world: one is a fortieth of its half-width above it, so its edge goes across the whole hole. Its ground is where that way of looking meets a ball.
	vec3 c = normalize(UNDER); float a = acos(clamp(dot(d, c), -1.0, 1.0)); float on = 1.0 - smoothstep(EDGE - px * 0.6, EDGE + px * 0.6, a);
	if (on > 0.0) {
		float far_ = 1.0 / sin(EDGE); float down = min(a, EDGE - 1e-4); float t = far_ * cos(down) - sqrt(max(0.0, 1.0 - pow(far_ * sin(down), 2.0))); vec3 n = normalize(d * t - c * far_);
		float slant = max(-dot(n, d), 0.02); float day = smoothstep(-0.05, 0.35, dot(n, normalize(SUN))); float fine = mix(0.5, fbm(n * 75.0 + 4.0), smoothstep(0.10, 0.02, t * px / slant));
		vec3 ground_ = mix(vec3(0.010, 0.030, 0.042), vec3(0.085, 0.078, 0.045) * (0.6 + 0.8 * fine), smoothstep(0.50, 0.53, fbm(n * 6.1 + 2.7)));
		ground_ = mix(ground_, vec3(0.46, 0.47, 0.46), smoothstep(0.52, 0.72, fbm(n * 17.0 + 3.0 + 2.2 * fbm(n * 9.0 + 9.0)) * 0.66 + fine * 0.36)); float thick = exp(-(slant - 0.02) / 0.16); // the more slantwise, the more air
		col = mix(col, vec3(0.0008) + (ground_ * (1.0 - 0.80 * thick) + vec3(0.100, 0.155, 0.180) * (thick * 1.5 + 0.05)) * mix(vec3(1.0), own_sun, 0.35) * day * 2.7, on);
	}
	col += vec3(0.15, 0.30, 0.36) * exp(-max(a - EDGE, 0.0) / max(0.016, px * 0.5)) * (1.0 - on); // the air over it, from the side
	{ float far = acos(clamp(dot(d, normalize(SUN)), -1.0, 1.0)); float wide_ = max(0.030, px * 0.7); col += mix(vec3(1.0), own_sun, 0.4) * 14.0 * (1.0 - smoothstep(wide_ * 0.7, wide_ * 1.3, far)) * min(1.0, 0.008 / (wide_ * wide_)); }
	return col;
}
void vertex() { at_ = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; mid_ = MODEL_MATRIX[3].xyz; }
void fragment() {
	vec2 q = (UV - 0.5) * 2.0 * wide; q.y = -q.y; float b = length(q); vec2 way = q / max(b, 1e-5); float px = length(fwidth(q)) * 0.7071; float rim = max(px * 0.8, 0.02 * mouth);
	float in_ = smoothstep(mouth + rim, mouth - rim, b); vec3 col = vec3(0.0);
	if (in_ > 0.002) {
		float u = min(b / mouth, 0.9995); float turn = asin(u) * ROUND; // the nearer the rim, the further round one sees
		vec3 d = elsewhere * vec3(way * sin(turn), -cos(turn)); d.z = -d.z; float cover = px / mouth * ROUND / max(sqrt(1.0 - u * u), 0.06); col = sky(normalize(d), cover);
	}
	// What lies behind, moved outward; by the edge of the square it is where it was.
	float lens = max(bends, mouth * 1.02); float from = b - lens * lens / max(b, lens * 0.35) * smoothstep(wide * 0.96, wide * 0.55, b) * 0.9; vec2 shift_ = way * (from - b);
	vec2 metre = vec2(1.0) / (vec2(abs(dFdx(q.x)) + abs(dFdy(q.x)), abs(dFdx(q.y)) + abs(dFdy(q.y))) * VIEWPORT_SIZE);
	// What stands in front of the hole is not bent by it: where the moved place would show such a thing, that place stays where it was.
	vec2 seen = SCREEN_UV + vec2(shift_.x, -shift_.y) * metre; vec2 dot__ = 1.5 / VIEWPORT_SIZE; float nearest = max(max(textureLod(deep, seen, 0.0).r, textureLod(deep, seen + dot__, 0.0).r), max(textureLod(deep, seen - dot__, 0.0).r, max(textureLod(deep, seen + dot__ * vec2(1.0, -1.0), 0.0).r, textureLod(deep, seen + dot__ * vec2(-1.0, 1.0), 0.0).r))); if (nearest > FRAGCOORD.z) seen = SCREEN_UV; vec3 back = textureLod(behind, seen, 0.0).rgb;
	// By the rim the rest of that sky is squeezed into a line: bright beside the lit world, and next to nothing where there is only night.
	float line = max(mouth * 0.007, px * 0.6); float edge = exp(-pow((b - mouth) / line, 2.0)) * min(1.0, mouth * 0.010 / line); if (edge > 0.01) { vec3 e = elsewhere * vec3(way * sin(1.5 * ROUND), -cos(1.5 * ROUND)); e.z = -e.z; vec3 rim_ = (sky(normalize(e), 0.25) * 0.55 + vec3(0.006)) * edge; col += rim_; back += rim_; }
	// And just outside it all that stands round about here is seen a second time, bent the whole way round and squeezed to a thread: eleven lengths
	// in the sun, most of it. What stands square to the line of sight comes at 1.092 times the mouth, for a mouth with no length to it (Ellis's), and a
	// length ten metres thick comes there 0.008 of it thick. So it has a rim that no world would have, thin, whole, and with a dark line inside it.
	// Twelve arcs of it: fainter at each corner, no two as bright, and the lowest, which has no blind out, hardly there.
	float turns = atan(q.x, -q.y) / TAU * 12.0 + 0.5; float along = fract(turns); float arc = mix(0.55, 1.0, smoothstep(0.0, 0.22, min(along, 1.0 - along))) * mix(0.25, 0.70, noise(vec3(turns * 0.8, 3.0, 7.0))) * mix(0.3, 1.0, smoothstep(0.4, 1.6, min(turns, 12.0 - turns)));
	float thread = max(mouth * 0.005, px * 0.5); float out_ = (b - mouth * 1.092) / thread; back += vec3(0.30, 0.295, 0.27) * exp(-out_ * out_) * min(1.0, mouth * 0.010 / thread) * smoothstep(1.0, 6.0, mouth) * arc;
	// While it is shut one sees a point: as bright as it is, and no bigger than an eye makes of it.
	float dot_ = max(px * 1.15, mouth); float point = exp(-b * b / (dot_ * dot_)) * smoothstep(px * 6.0, px * 1.5, mouth);
	ALBEDO = mix(back, col, in_ * (1.0 - smoothstep(px * 3.0, px * 1.0, mouth))) + mix(vec3(1.0), own_sun, 0.8) * point * clamp(mouth / 0.12, 0.45, 1.3);
}
