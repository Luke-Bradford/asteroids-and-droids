shader_type sky;
// Stars, a dim band of dust, and a ringed planet lit by the sun.
uniform vec3 sun_dir = vec3(0.5, 0.35, -0.6);
uniform vec3 planet_dir = vec3(-0.62, 0.02, -0.78);
uniform float planet_size = 0.42;
uniform mat3 turn = mat3(1.0);
// The glare round the sun is the eye's own, and is gone when something stands before the disc: MillGame says when, in the commons. 1 anywhere else.
uniform float glare = 1.0;
// Is the ringed planet anywhere near? Smaller than this it is one star among the rest.
const float LEAST = 0.004;
uniform bool near_planet = true;

float hash(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float noise(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}
float fbm(vec3 p) { float v = 0.0; float a = 0.5; for (int i = 0; i < 5; i++) { v += a * noise(p); p = vec3(0.8 * p.x + 0.6 * p.y, 0.8 * p.y - 0.6 * p.x, p.z).yzx * 2.03 + 7.1; a *= 0.5; } return v; }
float stars(vec3 d, float scale, float rare) {
	vec3 p = d * scale; vec3 cell = floor(p); float s = hash(cell);
	if (s < rare) return 0.0;
	vec3 at = cell + 0.3 + 0.4 * vec3(hash(cell + 1.0), hash(cell + 2.0), hash(cell + 3.0));
	return smoothstep(0.12, 0.0, length(p - at)) * pow((s - rare) / (1.0 - rare), 3.0) * 6.0 + 0.0;
}
void sky() {
	vec3 d = normalize(turn * EYEDIR);
	vec3 col = vec3(0.0);
	float band = exp(-pow(dot(d, normalize(vec3(0.3, 0.9, 0.25))) * 3.2, 2.0));
	float dust = fbm(d * 4.0 + 3.0);
	col += vec3(0.004, 0.005, 0.008) * band * dust * 2.0;
	col += vec3(0.010, 0.005, 0.003) * band * pow(fbm(d * 7.0), 3.0) * 3.0;
	if (!AT_CUBEMAP_PASS) {
		col += vec3(0.9, 0.95, 1.0) * stars(d, 160.0, 0.985);
		col += vec3(1.0, 0.85, 0.7) * stars(d.yzx, 260.0, 0.975 - band * 0.03) * 0.6;
	}
	// The sun: a hard small disc with a little glare.
	vec3 s = normalize(sun_dir);
	float a = dot(d, s);
	col += vec3(1.0, 0.93, 0.82) * (smoothstep(0.99985, 0.9999, a) * 60.0 + (pow(max(a, 0.0), 900.0) * 2.0 + pow(max(a, 0.0), 60.0) * 0.03) * glare);
	if (near_planet && planet_size > LEAST) {
	// The planet, as a sphere far away.
	vec3 c = normalize(planet_dir); float r = sin(planet_size);
	vec3 pole = normalize(vec3(0.25, 0.93, 0.27));
	float b = dot(d, c); float q = b * b - (1.0 - r * r);
	float hit = 1e9;
	if (b > 0.0 && q > 0.0) {
		hit = b - sqrt(q);
		vec3 n = normalize(d * hit - c);
		float lat = dot(n, pole);
		float swirl = fbm(vec3(n * 3.0) + vec3(0.0, lat * 6.0, 0.0));
		float bands = sin(lat * 26.0 + swirl * 4.0) * 0.5 + 0.5;
		vec3 body = mix(vec3(0.34, 0.24, 0.17), vec3(0.62, 0.50, 0.38), bands);
		body = mix(body, vec3(0.42, 0.22, 0.13), smoothstep(0.55, 0.75, fbm(n * 5.0 + 8.0)) * 0.6);
		float light = smoothstep(-0.08, 0.9, dot(n, s));
		float rim = pow(1.0 - max(dot(n, -d), 0.0), 4.0);
		col = pow(body, vec3(1.25)) * light * 0.20 + vec3(0.5, 0.42, 0.35) * rim * light * 0.3;
		float along = dot(n * r, pole) / max(dot(s, pole), 0.05);
		float shade = length(n * r + s * -along);
		if (along < 0.0 && shade > r * 1.3 && shade < r * 2.2) col *= 0.45;
	}
	// Its rings, a flat disc of ice and rubble.
	float down = dot(d, pole);
	float t = dot(c, pole) / (abs(down) < 1e-4 ? 1e-4 : down);
	if (t > 0.0 && t < hit) {
		vec3 p = d * t - c; float rad = length(p) / r;
		if (rad > 1.25 && rad < 2.35) {
			float lanes = noise(vec3(rad * 60.0, 1.0, 1.0)) * 0.6 + noise(vec3(rad * 14.0, 4.0, 2.0)) * 0.6; float fine = noise(vec3(rad * 210.0, 7.0, 3.0));
			float dense = smoothstep(1.25, 1.4, rad) * smoothstep(2.35, 2.2, rad) * lanes * (1.0 - 0.85 * smoothstep(0.03, 0.0, abs(rad - 1.93)));
			float shadow = dot(p, s) < 0.0 ? mix(0.06, 1.0, smoothstep(0.93 * r, 1.05 * r, length(p - s * dot(p, s)))) : 1.0;
			col = mix(col, mix(vec3(0.42, 0.33, 0.27), vec3(0.58, 0.50, 0.42), lanes) * 0.18 * (0.45 + 0.35 * lanes + 0.40 * fine) * shadow, clamp(dense * (0.80 + 0.25 * fine), 0.0, 0.92));
		}
	}
	}
	COLOR = col;
}
