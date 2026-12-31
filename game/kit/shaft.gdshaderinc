// The deck of the Parasol, where up is towards the sun, and all the sun there is comes down by one tear in a shade sixty metres overhead and goes
// round. What the shaft lies on throws some of it back: along the deck, and up to the shade, which is bright film and sends it down again as a
// soft light from everywhere above. mill/mill_parasol_deck.gd says where light lies just now. Lengths are metres from the foot of her mast.
uniform vec3 ground = vec3(3000.0, 0.0, 3000.0); // where in the world that foot is
uniform mat3 lies = mat3(1.0);                  // and the world as she lies in it: whoever is on the way to her sees her turned
uniform vec4 pools[8];                          // a place light lies on, and how much it throws back
uniform int pooled = 0;
uniform float shade = 0.05;                     // what comes down off the back of the shade
uniform vec4 lids[8]; uniform float lid_at[8]; uniform int lid_many = 0; // what keeps the sun off the deck: from x and z to x and z, and how high
uniform vec4 slit = vec4(0.0);                  // where one of them has split
uniform vec4 room = vec4(0.0);                  // the one that is a room: what lies outside of it sends nothing in
uniform float room_high = 2.85;
uniform vec4 posts[8]; uniform int post_many = 0; // what stands on the deck: where, how wide, how high
uniform vec4 ways[12]; uniform int way_many = 0; // where people went: from x and z to x and z
uniform float from_ = 20.0; uniform float to_ = 50.0; // between how far and how far out the light has gone over, all these years
uniform float swung = 0.0; uniform float sewn = 0.0;   // how far round the shaft is, and how much of the tear is laced
const vec3 WARM = vec3(1.0, 0.94, 0.84);
const vec3 REST = vec3(0.0100, 0.0105, 0.0118);  // her other lit parts, and stars

float in_of(vec2 p, vec4 r) { return min(min(p.x - r.x, r.z - p.x), min(p.y - r.y, r.w - p.y)); }
float in_room(vec3 p) { return smoothstep(-0.02, 0.02, min(in_of(p.xz, room), room_high - p.y)); }

// In the room there is what comes in by its door, off the pale ground outside and the shade over that, and what comes down by the split in its roof.
// It is little, and it falls off across the room as it would. Then once more round the walls.
const vec3 WAY_IN = vec3(16.2, 1.15, -14.15); const float WAY_IN_WIDE = 4.6;
float let_in(vec3 p, vec3 n) {
	vec3 to = WAY_IN - p; float d2 = dot(to, to); vec3 u = to / sqrt(d2); float much = WAY_IN_WIDE * max(u.z, 0.0) * clamp(dot(n, u) * 0.75 + 0.25, 0.0, 1.0) / (d2 + 1.5);
	to = vec3((slit.x + slit.z) * 0.5, room_high - 0.1, clamp(p.z, slit.y, slit.w)) - p; d2 = dot(to, to); u = to / sqrt(d2 + 0.001); much += (slit.z - slit.x) * (slit.w - slit.y) * max(u.y, 0.0) * clamp(dot(n, u) * 0.75 + 0.25, 0.0, 1.0) / (d2 + 1.5);
	return min(much * 0.55, 0.30) + 0.028;
}

// What a white surface at p that looks along n gets, but for what comes straight down the shaft.
vec3 thrown(vec3 p, vec3 n) {
	float inside = in_room(p); float open = 1.0;
	for (int k = 0; k < lid_many; k++) { float h = lid_at[k] - p.y; if (h > 0.02) open *= 1.0 - 0.94 * smoothstep(-0.9 * h, 1.1 * h, in_of(p.xz, lids[k])); }
	float floor_ = smoothstep(0.5, 0.9, n.y) * smoothstep(0.12, 0.05, p.y);
	open *= 1.0 - floor_ * 0.45 * smoothstep(2.4, 0.0, 36.0 - p.x);
	for (int k = 0; k < post_many; k++) { float d = max(0.0, length(p.xz - posts[k].xy) - posts[k].z); open *= 1.0 - floor_ * 0.62 * exp(-d / max(posts[k].w * 0.32, 0.02)); }
	// The back of the shade is brightest over where the light lies, so what comes down comes down aslant: a fold has a bright side and a dark one.
	vec3 from = normalize(vec3(cos(swung) * 34.0 - p.x, 30.0, sin(swung) * 34.0 - p.z)); float leans = clamp(dot(n, from) * 0.62 + 0.38, 0.0, 1.0); leans *= leans * 1.35;
	vec3 sum = (REST + WARM * shade * mix(pow(clamp(n.y * 0.5 + 0.5, 0.0, 1.0), 1.4), leans, 0.75) * 1.2) * mix(open, 0.0, inside) + (REST + WARM * shade) * inside * let_in(p, n) + WARM * shade * (0.10 + 0.24 * clamp(0.5 - n.y * 0.5, 0.0, 1.0) * smoothstep(9.0, 0.5, p.y)) * mix(1.0, 0.0, inside); // the last of it is what white cloth sends up again
	for (int k = 0; k < pooled; k++) {
		vec3 q = pools[k].xyz; vec3 way = q - p; float d2 = dot(way, way); vec3 u = way / sqrt(d2 + 0.0001);
		float out_ = clamp(-u.y + 0.12, 0.0, 1.0); float on = clamp(dot(n, u) * 0.82 + 0.18, 0.0, 1.0); float same = 1.0 - abs(in_room(q + vec3(0.0, 0.1, 0.0)) - inside);
		sum += WARM * pools[k].w * out_ * on / (d2 + pools[k].w * 0.10 + 0.6) * same;
	}
	// In the room it goes round and round between pale walls.
	for (int k = 0; k < pooled; k++) sum += WARM * inside * in_room(pools[k].xyz + vec3(0.0, 0.1, 0.0)) * pools[k].w * 0.016 * (0.65 - 0.35 * n.y);
	return sum;
}

// How much sun has fallen on a place in a hundred years, 0 to 1.
float sunned(vec3 p, vec3 n) {
	float r = length(p.xz); float much = smoothstep(from_ - 0.05, from_ + 0.05, r) * smoothstep(to_ + 0.8, to_ - 0.8, r);
	for (int k = 0; k < lid_many; k++) { float h = lid_at[k] - p.y; if (h > 0.02) { float soft = 0.016 * h + 0.012; float kept = smoothstep(-soft, soft, in_of(p.xz, lids[k])); if (in_of(slit.xy + (slit.zw - slit.xy) * 0.5, lids[k]) > 0.0) kept *= 1.0 - smoothstep(-0.05, 0.05, in_of(p.xz, slit)); much *= 1.0 - kept; } }
	return much * smoothstep(-0.05, 0.55, n.y);
}

// Whether the shaft lies on it now. One looks at what the sun is on with an eye that has stopped down for it, so that it is not all one white.
float struck(vec3 p) {
	float r = length(p.xz); float a = atan(p.z, p.x) - swung; a = abs(mod(a + PI, TAU) - PI);
	return smoothstep(-0.4, 1.4, min(min(r - mix(from_, to_, sewn), to_ - r), r * sin(clamp(0.178 - a, -1.5, 1.5)))) * smoothstep(0.0, 0.3, sunned(p, vec3(0.0, 1.0, 0.0)));
}

// How far off a place on the deck is from the nearest way that people went.
float off_way(vec2 p) {
	float d = 99.0;
	for (int k = 0; k < way_many; k++) { vec2 a = ways[k].xy; vec2 b = ways[k].zw - a; d = min(d, distance(p, a + b * clamp(dot(p - a, b) / dot(b, b), 0.0, 1.0))); }
	return d;
}
