shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The hole in the middle of the ring, and what is seen in it: another sky. It is a square that turns to whoever looks (mill/mill_ring_look.gd), `wide`
// metres from its middle to its edge. Light that goes by near is bent, so what lies behind stands off from where it is; light that goes in comes from
// elsewhere. It is a window and no lamp: what is in it is dark, with one small world, lit from one side by a sun that is not in sight, and a few warm
// lights. Shut, it is as wide as a fist, with no more shine than all that light in so small a place comes to.
uniform sampler2D behind : hint_screen_texture, repeat_disable, filter_linear;
uniform float wide = 60.0;
uniform float mouth = 0.06;                   // how wide the hole is, metres from its middle
uniform float bends = 5.0;                    // Einstein's ring, metres
uniform sampler2D deep : hint_depth_texture, repeat_disable, filter_nearest;
uniform mat3 elsewhere = mat3(1.0);
uniform vec3 own_sun = vec3(0.70, 1.0, 0.80); // green-white, and no star of ours is that
const vec3 WORLD = vec3(-0.98, 0.34, 1.0); const float WORLD_WIDE = 0.74; // where in that sky it lies, and how wide it is from its middle, radians
const vec4 LIT[6] = {vec4(0.10, -0.95, 1.0, 0.80), vec4(0.28, -1.08, 1.0, 0.45), vec4(0.42, -1.00, 1.0, 0.70), vec4(0.86, -1.02, 1.0, 0.35), vec4(1.04, -0.88, 1.0, 0.55), vec4(1.70, 0.40, 1.0, 0.40)};
// Their sun, all but behind whoever looks in. It is nearer to them than ours is to us, so what it shines on is bright, and it shines out through here.
const vec3 SUN = vec3(-0.62, 0.74, -0.27);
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
	vec3 col = vec3(0.0035, 0.0045, 0.0046) + vec3(0.105, 0.120, 0.112) * band * smoothstep(0.25, 0.72, gas) * (1.0 - 0.92 * dark);
	col += vec3(0.92, 1.0, 0.95) * stars(d, 13.0, 0.80, px) * 0.75 + vec3(1.0, 0.82, 0.60) * stars(d.yzx, 21.0, 0.86, px) * 0.45 + vec3(0.9, 0.95, 1.0) * stars(d.zxy, 60.0, 0.80 - band * 0.25, px) * 0.22;
	// The world: a thin day on the side of its sun, cloud, and dark beyond.
	vec3 c = normalize(WORLD); float a = acos(clamp(dot(d, c), -1.0, 1.0)); float on = 1.0 - smoothstep(WORLD_WIDE - px * 0.6, WORLD_WIDE + px * 0.6, a);
	if (on > 0.0) {
		vec3 x = normalize(cross(vec3(0.0, 1.0, 0.0), c)); vec3 y = cross(c, x); vec2 q = vec2(dot(d, x), dot(d, y)) / sin(WORLD_WIDE); vec3 n = vec3(q, sqrt(max(0.0, 1.0 - dot(q, q))));
		float day = smoothstep(-0.05, 0.75, dot(n, normalize(vec3(-0.45, 0.62, 0.50)))); float sea = fbm(n * 2.3 + 5.0); float cloud = smoothstep(0.42, 0.66, fbm(n * vec3(2.6, 6.5, 2.6) + 2.0 + 0.6 * sea));
		vec3 ground_ = mix(vec3(0.020, 0.075, 0.085), vec3(0.120, 0.110, 0.065), smoothstep(0.50, 0.56, sea)); ground_ = mix(ground_, vec3(0.50, 0.52, 0.50), cloud * 0.85);
		float air_ = pow(1.0 - n.z, 3.0); col = mix(col, vec3(0.0008) + (ground_ + vec3(0.05, 0.11, 0.12) * air_) * mix(vec3(1.0), own_sun, 0.35) * day * 3.1, on);
	}
	{ float far = acos(clamp(dot(d, normalize(SUN)), -1.0, 1.0)); float wide_ = max(0.030, px * 0.7); col += mix(vec3(1.0), own_sun, 0.4) * 14.0 * (1.0 - smoothstep(wide_ * 0.7, wide_ * 1.3, far)) * min(1.0, 0.008 / (wide_ * wide_)); }
	// Lights that somebody lit: a few by the world's dark side, no two as far apart as the next, and one by itself.
	for (int k = 0; k < 6; k++) {
		vec3 e = normalize(LIT[k].xyz); float far = acos(clamp(dot(d, e), -1.0, 1.0)); float wide_ = max(0.010, px * 0.60); col += vec3(1.0, 0.60, 0.27) * exp(-far * far / (wide_ * wide_)) * LIT[k].w;
	}
	return col;
}
void vertex() { at_ = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; mid_ = MODEL_MATRIX[3].xyz; }
void fragment() {
	vec2 q = (UV - 0.5) * 2.0 * wide; q.y = -q.y; float b = length(q); vec2 way = q / max(b, 1e-5); float px = length(fwidth(q)) * 0.7071; float rim = max(px * 0.8, 0.02 * mouth);
	float in_ = smoothstep(mouth + rim, mouth - rim, b); vec3 col = vec3(0.0);
	if (in_ > 0.002) {
		float u = min(b / mouth, 0.9995); float turn = asin(u) * 2.0; // the nearer the rim, the further round one sees
		vec3 d = elsewhere * vec3(way * sin(turn), -cos(turn)); d.z = -d.z; float cover = px / mouth * 2.0 / max(sqrt(1.0 - u * u), 0.06); col = sky(normalize(d), cover);
	}
	// What lies behind, moved outward; by the edge of the square it is where it was.
	float lens = max(bends, mouth * 1.02); float from = b - lens * lens / max(b, lens * 0.35) * smoothstep(wide * 0.96, wide * 0.55, b) * 0.9; vec2 shift_ = way * (from - b);
	vec2 metre = vec2(1.0) / (vec2(abs(dFdx(q.x)) + abs(dFdy(q.x)), abs(dFdx(q.y)) + abs(dFdy(q.y))) * VIEWPORT_SIZE);
	// What stands in front of the hole is not bent by it: where the moved place would show such a thing, that place stays where it was.
	vec2 seen = SCREEN_UV + vec2(shift_.x, -shift_.y) * metre; if (textureLod(deep, seen, 0.0).r > FRAGCOORD.z) seen = SCREEN_UV; vec3 back = textureLod(behind, seen, 0.0).rgb;
	// By the rim all the rest of that sky is squeezed into a line, and so is a little of this one round it: a thin grey edge, and nothing beyond it.
	float line = max(mouth * 0.007, px * 0.6); float edge = exp(-pow((b - mouth) / line, 2.0)) * min(1.0, mouth * 0.010 / line) * (0.6 + 0.4 * noise(vec3(way * 3.0, 3.0))); col += vec3(0.17, 0.20, 0.19) * edge; back += vec3(0.17, 0.20, 0.19) * edge;
	// While it is shut one sees a point: as bright as it is, and no bigger than an eye makes of it.
	float dot_ = max(px * 1.15, mouth); float point = exp(-b * b / (dot_ * dot_)) * smoothstep(px * 6.0, px * 1.5, mouth);
	ALBEDO = mix(back, col, in_ * (1.0 - smoothstep(px * 3.0, px * 1.0, mouth))) + mix(vec3(1.0), own_sun, 0.8) * point * clamp(mouth / 0.12, 0.45, 1.3);
}
