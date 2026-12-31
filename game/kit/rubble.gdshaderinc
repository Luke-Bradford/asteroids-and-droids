// Crushed rock lying on the mill hall's deck, by where in the hall it is and not by whose skin it is: a heap (kit/skin_rubble.gdshader) and the deck
// round it (kit/skin_deck.gdshader) both ask here, so that one goes over into the other stone by stone. Drawn by tools/rubble.py.
uniform sampler2D stone_diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D stone_nor : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D stone_arm : repeat_enable, filter_linear_mipmap_anisotropic;

float dice(vec2 c) { return fract(sin(dot(c, vec2(127.1, 311.7))) * 43758.5453); }
float cloud(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(dice(i), dice(i + vec2(1.0, 0.0)), f.x), mix(dice(i + vec2(0.0, 1.0)), dice(i + vec2(1.0, 1.0)), f.x), f.y);
}

// How a picture of a surface leans: along its u and along its v.
vec2 lean(vec3 bend) { vec2 b = bend.xy * 2.0 - 1.0; return vec2(-b.x, b.y) / max(sqrt(max(1.0 - dot(b, b), 0.0)), 0.25); }

struct Stone { vec3 col; vec2 lean; float open; float rough; float high; };

Stone _stone(vec2 u, vec2 ux, vec2 uy) {
	vec3 a = textureGrad(stone_arm, u, ux, uy).rgb;
	return Stone(textureGrad(stone_diff, u, ux, uy).rgb, lean(textureGrad(stone_nor, u, ux, uy).xyz), a.r, a.g, a.b);
}

// At `p`, metres. `coarse`: the picture is a metre across, or two and a half.
Stone rubble(vec2 p, vec2 dx, vec2 dy, float coarse) {
	// Turned a little, and turned otherwise in the next patch: the hall is ninety metres long and the picture is one.
	float n = cloud(p * 0.62 + 3.7) * 3.0; float k = floor(n); float f = smoothstep(0.42, 0.58, fract(n));
	float t = mix(0.85, 0.36, coarse);
	k += step(0.5, f); float a = 0.7 + k * 2.1; mat2 turn = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
	Stone s = _stone(turn * p * t + k * 0.37, turn * dx * t, turn * dy * t); s.lean = s.lean * turn;
	return s;
}
