// The Parasol's shade, as MillGlare has it: what is torn, laced and cut is told, and nothing else is let through. Points are on the shade itself, in
// metres from its middle, and turn with it.
uniform float over = 60.0;
uniform float in_ = 20.0;
uniform float out_ = 50.0;
uniform float wide = 0.178;
uniform float hole = 1.3;
uniform float laced = 0.0;
uniform vec2 holes[12];
uniform int many = 0;
uniform float turned = 0.0;                      // how far round it is now, for what is mirrored in it stands still
uniform vec4 deck = vec4(-9.0, -26.0, 44.0, 22.0); // where there is a deck under it
uniform float bright = 14.0;                     // the sun, as the lamp in the shaft has it
const vec3 SUN = vec3(1.0, 0.95, 0.88);
const vec3 BURNT = vec3(0.150, 0.082, 0.040);    // film that the sun has had for a hundred years

// How far inside what is left of the shade, in metres.
float left_(vec2 p) {
	float r = length(p);
	float torn = min(min(r - mix(in_, out_, laced), out_ - r), r * sin(clamp(wide - abs(atan(p.y, p.x)), -1.5, 1.5)));
	float d = min(over - r, -torn);
	for (int k = 0; k < many; k++) d = min(d, distance(p, holes[k]) - hole);
	return d;
}

float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
// Smooth noise, and which way it climbs.
vec3 swell(vec2 x) {
	vec2 i = floor(x); vec2 w = fract(x); vec2 u = w * w * w * (w * (w * 6.0 - 15.0) + 10.0); vec2 du = 30.0 * w * w * (w * (w - 2.0) + 1.0);
	float a = hash(i); float b = hash(i + vec2(1, 0)); float c = hash(i + vec2(0, 1)); float d = hash(i + vec2(1, 1));
	return vec3(du * (vec2(b - a, c - a) + (a - b - c + d) * u.yx), a + (b - a) * u.x + (c - a) * u.y + (a - b - c + d) * u.x * u.y);
}
// Folded: the slope turns over sharply wherever the noise goes through its middle, and that is a crease.
vec3 folded(vec2 p) { vec3 s = swell(p); float v = s.z * 2.0 - 1.0; return vec3(s.xy * sign(v) * 2.0, abs(v)); }
// Crumpled: facets, each leaning its own way and a little hollow, that meet in creases which stand up or go in. Its slope, and how far it is to the
// nearest crease.
vec3 crumpled(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); float near1 = 9.0; float near2 = 9.0; vec2 who = vec2(0.0); vec2 to1 = vec2(0.0); vec2 to2 = vec2(0.0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = vec2(float(x), float(y)); vec2 h = vec2(hash(i + c), hash(i + c + 57.3)); vec2 d = c + h - f; float l = dot(d, d); if (l < near1) { near2 = near1; to2 = to1; near1 = l; to1 = d; who = i + c; } else if (l < near2) { near2 = l; to2 = d; } }
	float off = sqrt(near2) - sqrt(near1); vec2 over_ = normalize(to2 - to1 + vec2(0.0001)); float up_ = (hash(who + 17.0) + hash(floor(p + to2) + 17.0) - 1.0) * 1.7; // some deep, some hardly there
	return vec3((vec2(hash(who + 3.7), hash(who + 91.1)) * 2.0 - 1.0) * 1.0 - to1 * 1.1 + over_ * up_ * exp(-off * off / 0.012) * 1.5, off);
}
// How ragged an edge is, in metres; and the same without what is too small for the lips to follow.
float waved(vec2 p) { return (swell(p * 0.37).z - 0.5) * 0.46 + (swell(p * 1.15 + 5.0).z - 0.5) * 0.20 + (swell(p * 3.1).z - 0.5) * 0.070; }
float ragged(vec2 p) { return waved(p) + (swell(p * 11.0).z - 0.5) * 0.026 + (swell(p * 41.0).z - 0.5) * 0.010; }

// What is seen in it: the ray `way` leaves the shade at `p`, 60 m over her, and comes down on the lit place, or on the dark deck, or beside her.
// `wide_`: over how many metres of the deck that is smeared.
vec3 mirrored(vec2 p, vec3 way, float high, float wide_) {
	if (way.y > -0.03) return vec3(0.0);
	vec2 q = p + way.xz * (high / -way.y); float r = length(q); float soft = wide_ + 0.9;
	float in_shaft = smoothstep(-soft, soft, min(min(r - mix(in_, out_, laced), out_ - r), r * sin(clamp(wide - abs(atan(q.y, q.x)), -1.5, 1.5))));
	float c = cos(turned); float s = sin(turned); vec2 d = vec2(q.x * c - q.y * s, q.x * s + q.y * c);
	float on = smoothstep(-soft, soft, min(min(d.x - deck.x, deck.z - d.x), min(d.y - deck.y, deck.w - d.y)));
	return on * (SUN * bright * 0.40 * in_shaft + vec3(0.050, 0.051, 0.053)) + vec3(0.0016, 0.0017, 0.0020);
}

// And the light that the lit place throws up at all of it, whichever way it leans.
vec3 thrown_up(vec2 p, float high) {
	vec2 q = vec2(mix(mix(in_, out_, laced), out_, 0.5), 0.0); vec2 d = q.x * vec2(cos(turned), sin(turned)); float on = smoothstep(-4.0, 4.0, min(min(d.x - deck.x, deck.z - d.x), min(d.y - deck.y, deck.w - d.y)));
	float h2 = high * high; float far = dot(p - q, p - q) + h2; return SUN * bright * 0.30 * 370.0 / PI * (1.0 - laced) * mix(0.22, 1.0, on) * h2 / (far * far);
}
