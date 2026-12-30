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
uniform mat3 elsewhere = mat3(1.0);
uniform vec3 own_sun = vec3(0.70, 1.0, 0.80); // green-white, and no star of ours is that
const vec3 WORLD = vec3(0.187, -0.118, 0.975); const float WORLD_WIDE = 0.105; // where in that sky it lies, and how wide it is from its middle, radians
varying vec3 at_; varying flat vec3 mid_;
float hash(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float noise(vec3 p) { vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y), mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p) { float v = 0.0; float a = 0.5; for (int i = 0; i < 5; i++) { v += a * noise(p); p = vec3(0.8 * p.x + 0.6 * p.y, 0.8 * p.y - 0.6 * p.x, p.z).yzx * 2.03 + 7.1; a *= 0.5; } return v; }
// `px`: how much of that sky one dot of the screen covers there, in radians. A star is never less than a dot, only fainter.
float stars(vec3 d, float scale, float rare, float px) {
	vec3 p = d * scale; vec3 cell = floor(p); float s = hash(cell); if (s < rare) return 0.0;
	vec3 at = cell + 0.3 + 0.4 * vec3(hash(cell + 1.0), hash(cell + 2.0), hash(cell + 3.0)); float size = 0.11; float fat = max(size, px * scale * 0.9);
	return smoothstep(fat, 0.0, length(p - at)) * pow((s - rare) / (1.0 - rare), 2.0) * 5.0 * (size * size) / (fat * fat);
}
vec3 sky(vec3 d, float px) {
	float gas = fbm(d * 2.2 + 11.0); float dark = smoothstep(0.42, 0.66, fbm(d * 3.7 + 4.0)); float band = exp(-pow(dot(d, normalize(vec3(0.7, 0.2, 0.68))) * 2.0, 2.0));
	vec3 col = vec3(0.0035, 0.0042, 0.0038) + mix(vec3(0.012, 0.030, 0.023), vec3(0.060, 0.050, 0.028), gas) * band * smoothstep(0.30, 0.75, gas) * (1.0 - 0.85 * dark) * 1.8;
	col += vec3(0.92, 1.0, 0.94) * stars(d, 70.0, 0.965, px) * (1.0 - 0.6 * dark) + vec3(1.0, 0.80, 0.55) * stars(d.yzx, 118.0, 0.955 - band * 0.05, px) * 0.6 * (1.0 - 0.8 * dark);
	// The world: a thin sea-green day on the side of its sun, cloud, and dark beyond.
	vec3 c = normalize(WORLD); float a = acos(clamp(dot(d, c), -1.0, 1.0)); float on = smoothstep(WORLD_WIDE + px * 0.7, WORLD_WIDE - px * 0.7, a);
	if (on > 0.0) {
		vec3 x = normalize(cross(vec3(0.0, 1.0, 0.0), c)); vec3 y = cross(c, x); vec2 q = vec2(dot(d, x), dot(d, y)) / sin(WORLD_WIDE); vec3 n = vec3(q, sqrt(max(0.0, 1.0 - dot(q, q))));
		float day = smoothstep(-0.06, 0.55, dot(n, normalize(vec3(-0.78, 0.42, 0.30)))); float sea = fbm(n * 2.3 + 5.0); float cloud = smoothstep(0.46, 0.72, fbm(n * vec3(3.0, 6.0, 3.0) + 2.0));
		vec3 ground_ = mix(vec3(0.030, 0.085, 0.080), vec3(0.120, 0.105, 0.060), smoothstep(0.50, 0.58, sea)); ground_ = mix(ground_, vec3(0.42, 0.44, 0.42), cloud * 0.75);
		float air_ = pow(1.0 - n.z, 3.0); col = mix(col, ground_ * own_sun * day * 1.5 + vec3(0.10, 0.22, 0.20) * air_ * day, on);
	}
	// Lights that somebody lit: five in a row that is not quite one, and one by itself.
	for (int k = 0; k < 6; k++) {
		vec2 off = k < 5 ? vec2(-0.30 + 0.026 * float(k) + 0.006 * sin(float(k) * 5.0), 0.110 + 0.013 * sin(float(k) * 2.3)) : vec2(-0.12, -0.245); vec3 e = normalize(vec3(off, 1.0)); float far = acos(clamp(dot(d, e), -1.0, 1.0));
		float size_ = 0.0042; float wide_ = max(size_, px * 0.8); col += vec3(1.0, 0.66, 0.34) * exp(-far * far / (wide_ * wide_)) * 1.5 * mix(0.55, 1.0, hash(vec3(float(k), 2.0, 5.0))) * (size_ * size_) / (wide_ * wide_) * 2.0;
	}
	return col;
}
void vertex() { at_ = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; mid_ = MODEL_MATRIX[3].xyz; }
void fragment() {
	vec2 q = (UV - 0.5) * 2.0 * wide; q.y = -q.y; float b = length(q); vec2 way = q / max(b, 1e-5); float px = length(fwidth(q)) * 0.7071; float rim = max(px * 0.8, 0.02 * mouth);
	float in_ = smoothstep(mouth + rim, mouth - rim, b); vec3 col = vec3(0.0);
	if (in_ > 0.002) {
		float u = min(b / mouth, 0.9995); float turn = asin(u) * 2.0; // the nearer the rim, the further round one sees
		vec3 d = elsewhere * vec3(way * sin(turn), cos(turn)); float cover = px / mouth * 2.0 / max(sqrt(1.0 - u * u), 0.06); col = sky(normalize(d), cover);
	}
	// What lies behind, moved outward; by the edge of the square it is where it was.
	float lens = max(bends, mouth * 1.02); float from = b - lens * lens / max(b, lens * 0.35) * smoothstep(wide * 0.96, wide * 0.55, b) * 0.9; vec2 shift_ = way * (from - b);
	vec2 metre = vec2(1.0) / (vec2(abs(dFdx(q.x)) + abs(dFdy(q.x)), abs(dFdx(q.y)) + abs(dFdy(q.y))) * VIEWPORT_SIZE);
	vec3 back = textureLod(behind, SCREEN_UV + vec2(shift_.x, -shift_.y) * metre, 0.0).rgb;
	// By the rim all the rest of that sky is squeezed into a line, and so is a little of this one round it: a thin grey edge, and nothing beyond it.
	float edge = exp(-pow((b - mouth * 0.992) / max(mouth * 0.012, px * 0.7), 2.0)) * (0.55 + 0.45 * fbm(vec3(way * 6.0, 3.0))); col += vec3(0.16, 0.19, 0.18) * edge; back += vec3(0.16, 0.19, 0.18) * edge;
	// While it is shut one sees a point: as bright as it is, and no bigger than an eye makes of it.
	float dot_ = max(px * 1.15, mouth); float point = exp(-b * b / (dot_ * dot_)) * smoothstep(px * 6.0, px * 1.5, mouth);
	ALBEDO = mix(back, col, in_ * (1.0 - smoothstep(px * 3.0, px * 1.0, mouth))) + mix(vec3(1.0), own_sun, 0.8) * point * 0.9;
}
