// Crushed rock lying on the mill hall's deck, by where in the hall it is and not by whose skin it is: a heap (kit/skin_rubble.gdshader) and the deck
// round it (kit/skin_deck.gdshader) both ask here, so that one goes over into the other stone by stone. Drawn by tools/rubble.py.
uniform sampler2D stone_diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D stone_nor : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D stone_arm : repeat_enable, filter_linear_mipmap_anisotropic;

float dice(vec2 c) { return fract(sin(dot(c, vec2(127.1, 311.7))) * 43758.5453); }
// In whole numbers: four squares must have the same corner to the last bit, and dice() may round it otherwise for each, which shows as squares.
float corner(ivec2 c) {
	uvec2 q = uvec2(c) * uvec2(1597334673u, 3812015801u); uint n = (q.x ^ q.y) * 1597334673u; n = (n ^ (n >> 15u)) * 2246822519u; return float((n ^ (n >> 13u)) >> 8u) / 16777215.0;
}
float cloud(vec2 p) {
	ivec2 i = ivec2(floor(p)); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(corner(i), corner(i + ivec2(1, 0)), f.x), mix(corner(i + ivec2(0, 1)), corner(i + ivec2(1, 1)), f.x), f.y);
}

// How a picture of a surface leans: along its u and along its v.
vec2 lean(vec3 bend) { vec2 b = bend.xy * 2.0 - 1.0; return vec2(-b.x, b.y) / max(sqrt(max(1.0 - dot(b, b), 0.0)), 0.25); }

struct Stone { vec3 col; vec2 lean; float open; float rough; float high; };

Stone _stone(vec2 u, vec2 ux, vec2 uy) {
	vec3 a = textureGrad(stone_arm, u, ux, uy).rgb;
	vec3 c = textureGrad(stone_diff, u, ux, uy).rgb; c = mix(c, vec3(0.092, 0.087, 0.080), 0.25) * (0.55 + 0.45 * a.r); // the palest of it would glitter like a cut floor
	return Stone(min(c, vec3(0.17)), lean(textureGrad(stone_nor, u, ux, uy).xyz) * 1.35, a.r, a.g, a.b);
}

// At `p`, metres. `coarse`: the picture is a metre across, or two and a half. It is only ever one or the other: a size that changed from place to place would
// draw the picture together as many times over as the place is metres from the middle of the ship.
Stone _sized(vec2 p, vec2 dx, vec2 dy, float t, float seed) {
	// Turned a little, and turned otherwise in the next patch: the hall is ninety metres long and the picture is one.
	float n = cloud(p * 0.62 + seed) * 3.0; float k = floor(n) + step(0.5, smoothstep(0.42, 0.58, fract(n)));
	float a = 0.7 + k * 2.1; mat2 turn = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
	Stone s = _stone(turn * p * t + k * 0.37, turn * dx * t, turn * dy * t); s.lean = s.lean * turn;
	return s;
}

Stone rubble(vec2 p, vec2 dx, vec2 dy, float coarse) {
	if (coarse < 0.02) return _sized(p, dx, dy, 0.85, 3.7);
	Stone big = _sized(p, dx, dy, 0.36, 8.1);
	if (coarse > 0.98) return big;
	Stone small = _sized(p, dx, dy, 0.85, 3.7); // the small lies between the big, stone by stone
	if (big.high + coarse * 1.6 - 0.8 > small.high) return big;
	return small;
}
