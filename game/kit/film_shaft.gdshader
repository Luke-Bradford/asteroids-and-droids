shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
// A sheet of bright film on its frame, on the Parasol's deck. It shows what is before it: there is no picture of the place for it to show, so what
// a ray off it would meet is worked out here, the deck with the lit place on it, the shade, or the walls of the room it is in.
#include "res://kit/shaft.gdshaderinc"
uniform float bright = 14.0;
instance uniform float dull = 0.0; // how brown it has gone
varying vec3 own;

float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float soft_noise(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y); }
// A set of folds that run one way, long and never quite straight, each with a sharp back and slack between: how high it stands there.
float folds(vec2 p, float turn, float many, float long_) {
	float c = cos(turn); float s = sin(turn); vec2 q = vec2(c * p.x + s * p.y, c * p.y - s * p.x); q.x += (soft_noise(q * 2.3 + turn * 7.0) - 0.5) * 0.34;
	float a = abs(soft_noise(q * vec2(many, many / long_) + turn * 31.0) * 2.0 - 1.0); float lasts = smoothstep(0.30, 0.75, soft_noise(q * vec2(many * 0.35, many * 0.16) + turn * 11.0)); // they start and end: none of them shuts in a cell
	return (sqrt(a * a + 0.0012) * -1.0 + 1.0) * lasts / many;
}
float crumpled(vec2 p) { return folds(p, 0.25, 5.0, 7.0) * 0.9 + folds(p, 1.95, 8.0, 6.0) * 0.8 + folds(p, 1.05, 14.0, 5.0) * 0.7 + (soft_noise(p * 3.1) - 0.5) * 0.10; }
float fine_(vec2 p) { return folds(p, 2.6, 34.0, 4.0) + folds(p, 0.7, 47.0, 4.0) * 0.8; }

vec3 met(vec3 p, vec3 way) {
	float inside = in_room(p); vec3 q; vec3 n; float pale = 0.30;
	if (inside > 0.5) { // whichever wall, floor or roof of the room is met first
		vec3 low = vec3(room.x + 0.15, 0.0, room.y + 0.15); vec3 high = vec3(room.z - 0.15, 2.7, room.w - 0.15); vec3 far = (mix(low, high, step(vec3(0.0), way)) - p) / (way + vec3(0.00001) * (step(vec3(0.0), way) * 2.0 - 1.0));
		float t = max(min(far.x, min(far.y, far.z)), 0.0); q = p + way * t; n = t == far.y ? vec3(0.0, -sign(way.y), 0.0) : t == far.x ? vec3(-sign(way.x), 0.0, 0.0) : vec3(0.0, 0.0, -sign(way.z)); q += n * 0.03; if (q.y < 0.1) pale = 0.12;
	} else if (way.y < -0.01) {
		q = p + way * (p.y / -way.y); if (q.x < -9.0 || q.x > 36.0 || q.z < -26.0 || q.z > 22.0) { if (q.x > 36.0 && p.x < 36.0 && p.y + way.y * (36.0 - p.x) / max(way.x, 0.001) < 3.4 && way.x > 0.0) { q = p + way * ((36.0 - p.x) / way.x); return thrown(q, vec3(-1.0, 0.0, 0.0)) * 0.36; } return vec3(0.0015); }
		n = vec3(0.0, 1.0, 0.0); q.y = 0.0; pale = mix(0.52, 0.20, smoothstep(from_ - 0.1, from_ + 0.1, length(q.xz)));
	} else { if (way.x > 0.0 && p.x < 36.0) { float t = (36.0 - p.x) / max(way.x, 0.001); q = p + way * t; if (q.y < 3.5 && q.z > -20.4 && q.z < 18.0) return thrown(q, vec3(-1.0, 0.0, 0.0)) * 0.36; } return WARM * shade * smoothstep(-0.05, 0.4, way.y) + vec3(0.0015); }
	float sun = 0.0; if (n.y > 0.5) { float r = length(q.xz); float a = atan(q.z, q.x) - swung; a = abs(mod(a + PI, TAU) - PI); sun = smoothstep(-0.6, 0.6, min(min(r - mix(from_, to_, sewn), to_ - r), r * sin(clamp(0.178 - a, -1.5, 1.5)))) * sunned(vec3(q.x, 0.0, q.z), n); }
	return (thrown(q, n) + WARM * bright * sun) * pale;
}

void vertex() { own = VERTEX; }

void fragment() {
	vec3 p = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz - ground; float px = fwidth(own.x) + fwidth(own.y); float f1 = 1.0 - smoothstep(0.03, 0.10, px); float f2 = 1.0 - smoothstep(0.008, 0.03, px);
	vec2 at_ = own.xy; vec2 e = vec2(0.0022, 0.0); float h0 = crumpled(at_); vec2 slope = vec2(crumpled(at_ + e.xy) - h0, crumpled(at_ + e.yx) - h0) / e.x * 0.17 * f1;
	if (f2 > 0.0) { vec2 g = vec2(0.0008, 0.0); float k0 = fine_(at_); slope += vec2(fine_(at_ + g.xy) - k0, fine_(at_ + g.yx) - k0) / g.x * 0.045 * f2; }
	vec3 across = normalize(dFdx(VERTEX)); vec3 n = NORMAL; vec3 down = normalize(cross(n, across)); across = cross(down, n);
	NORMAL = normalize(n + across * slope.x + down * slope.y);
	vec3 see = -normalize(VIEW); vec3 way = normalize((INV_VIEW_MATRIX * vec4(reflect(see, NORMAL), 0.0)).xyz);
	vec3 film = mix(vec3(0.86, 0.855, 0.84), vec3(0.42, 0.30, 0.19), dull * (0.8 + 0.4 * hash(floor(own.xy * 3.0))));
	ALBEDO = film; METALLIC = 0.95; ROUGHNESS = 0.14 + 0.20 * dull; EMISSION = film * met(p, way) * mix(0.92, 0.6, dull) + film * thrown(p, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz)) * 0.06; IRRADIANCE = vec4(0.0, 0.0, 0.0, 1.0); RADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
}

// A lamp held close to it is a hundred small suns, one to a facet; an eye takes each of them for white and no more.
void light() {
	vec3 h = normalize(VIEW + LIGHT); float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0); float nh = clamp(dot(NORMAL, h), 0.0, 1.0); float a = max(ROUGHNESS * ROUGHNESS, 0.02); float d = nh * nh * (a * a - 1.0) + 1.0;
	vec3 sent = LIGHT_COLOR * ATTENUATION * SPECULAR_AMOUNT * nl * (a * a / (PI * d * d)) * 0.25 + LIGHT_COLOR * ATTENUATION * nl * 0.02; SPECULAR_LIGHT += sent * ALBEDO / (1.0 + 1.6 * max(sent.r, max(sent.g, sent.b)));
}
