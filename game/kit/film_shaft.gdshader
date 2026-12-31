shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
// A sheet of bright film on its frame, on the Parasol's deck. It shows what is before it: there is no picture of the place for it to show, so what
// a ray off it would meet is worked out here, the deck with the lit place on it, the shade, or the walls of the room it is in.
#include "res://kit/shaft.gdshaderinc"
uniform float bright = 14.0;
instance uniform float dull = 0.0; // how brown it has gone
varying vec3 own;

float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
// Facets, a little hollow, that meet in creases which stand up or go in: a slope, and how far off the nearest crease is.
vec3 crumpled(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); float near1 = 9.0; float near2 = 9.0; vec2 who = vec2(0.0); vec2 to1 = vec2(0.0); vec2 to2 = vec2(0.0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = vec2(float(x), float(y)); vec2 h = vec2(hash(i + c), hash(i + c + 57.3)); vec2 d = c + h - f; float l = dot(d, d); if (l < near1) { near2 = near1; to2 = to1; near1 = l; to1 = d; who = i + c; } else if (l < near2) { near2 = l; to2 = d; } }
	float off = sqrt(near2) - sqrt(near1); vec2 over_ = normalize(to2 - to1 + vec2(0.0001)); float up_ = (hash(who + 17.0) + hash(floor(p + to2) + 17.0) - 1.0) * 1.7; // some deep, some hardly there
	return vec3((vec2(hash(who + 3.7), hash(who + 91.1)) * 2.0 - 1.0) * 1.0 - to1 * 1.1 + over_ * up_ * exp(-off * off / 0.012) * 1.5, off);
}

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
	vec2 bent = own.xy + vec2(sin(own.y * 9.0), sin(own.x * 7.0 + 1.0)) * 0.012; vec3 c1 = crumpled(bent * vec2(7.0, 5.0)); vec3 c2 = crumpled(bent * 23.0 + 4.0); vec3 c3 = crumpled(bent * 70.0 + 9.0);
	vec2 slope = c1.xy * 0.085 * f1 + c2.xy * 0.055 * f1 + c3.xy * 0.030 * f2; vec3 across = normalize(dFdx(VERTEX)); vec3 n = NORMAL; vec3 down = normalize(cross(n, across)); across = cross(down, n);
	NORMAL = normalize(n + across * slope.x + down * slope.y); float crease = max(smoothstep(0.04, 0.0, c1.z), smoothstep(0.06, 0.0, c2.z) * 0.5) * f1;
	vec3 see = -normalize(VIEW); vec3 way = normalize((INV_VIEW_MATRIX * vec4(reflect(see, NORMAL), 0.0)).xyz);
	vec3 film = mix(vec3(0.86, 0.855, 0.84), vec3(0.42, 0.30, 0.19), dull * (0.8 + 0.4 * hash(floor(own.xy * 3.0)))) * (1.0 - 0.05 * crease);
	ALBEDO = film; METALLIC = 0.95; ROUGHNESS = 0.14 + 0.20 * dull; EMISSION = film * met(p, way) * mix(0.92, 0.6, dull) + film * thrown(p, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz)) * 0.06; IRRADIANCE = vec4(0.0, 0.0, 0.0, 1.0); RADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
}

// A lamp held close to it is a hundred small suns, one to a facet; an eye takes each of them for white and no more.
void light() {
	vec3 h = normalize(VIEW + LIGHT); float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0); float nh = clamp(dot(NORMAL, h), 0.0, 1.0); float a = max(ROUGHNESS * ROUGHNESS, 0.02); float d = nh * nh * (a * a - 1.0) + 1.0;
	vec3 sent = LIGHT_COLOR * ATTENUATION * SPECULAR_AMOUNT * nl * (a * a / (PI * d * d)) * 0.25 + LIGHT_COLOR * ATTENUATION * nl * 0.02; SPECULAR_LIGHT += sent * ALBEDO / (1.0 + 1.6 * max(sent.r, max(sent.g, sent.b)));
}
