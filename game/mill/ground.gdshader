shader_type spatial;
render_mode ambient_light_disabled, fog_disabled; // neither the light inside the ship nor its haze reaches out here
// An asteroid, in metres: broken stone, its own crumbs in the hollows, and metal where a vein comes to the surface. What is
// dark on it is dark because the sun does not reach there. Such a body was broken up and pressed together again more than once, so
// it is lumps of one stone set in another: near black, brown, and here and there a pale one.
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D low_diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D low_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D low_arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D cracks : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float metres = 3.4;
uniform float lift = 1.15;
uniform float edge = 0.65;
uniform vec4 hot[12];
// Where the foot of a line has taken hold, and whether one has.
uniform vec4 bitten;
// A stone lying loose, drawn many times over: how big each is comes with where it lies.
uniform bool loose = false;
varying vec3 pos; varying vec3 nrm; varying flat mat3 seen; varying flat float pale;
float dice(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
void vertex() {
	mat3 all = mat3(MODEL_MATRIX); float big = length(all[0]); seen = mat3(VIEW_MATRIX) * all / big; nrm = NORMAL; pale = 1.0; pos = VERTEX;
	if (loose) { vec3 o = MODEL_MATRIX[3].xyz; pale = mix(0.75, 1.45, pow(dice(floor(o * 7.0)), 2.0)); pos = VERTEX * big + vec3(dice(o), dice(o + 3.0), dice(o + 5.0)) * 40.0; COLOR = vec4(0.0); }
}
// Each plane of the three reads the two axes that lie in it, whatever the scale or the shift. `turn` lays
// a second reading across the first, so that no patch comes round again beside itself.
vec2 lay(vec2 p, float turn) { return vec2(p.x * cos(turn) - p.y * sin(turn), p.x * sin(turn) + p.y * cos(turn)); }
vec3 three(sampler2D t, vec3 p, vec3 w, float turn) { return texture(t, lay(p.zy, turn)).rgb * w.x + texture(t, lay(p.xz, turn)).rgb * w.y + texture(t, lay(p.xy, turn)).rgb * w.z; }
// The same, out of focus: where a thing lies in the large, with none of the pebbles in the picture.
float dim(sampler2D t, vec3 p, vec3 w, float turn) { return dot(textureLod(t, lay(p.zy, turn), 6.0).rgb * w.x + textureLod(t, lay(p.xz, turn), 6.0).rgb * w.y + textureLod(t, lay(p.xy, turn), 6.0).rgb * w.z, vec3(0.33)); }
vec3 lean(sampler2D t, vec3 p, vec3 w, float turn) {
	vec2 a = lay(texture(t, lay(p.zy, turn)).xy * 2.0 - 1.0, -turn); vec2 b = lay(texture(t, lay(p.xz, turn)).xy * 2.0 - 1.0, -turn); vec2 c = lay(texture(t, lay(p.xy, turn)).xy * 2.0 - 1.0, -turn);
	return vec3(0.0, a.y, a.x) * w.x + vec3(b.x, 0.0, b.y) * w.y + vec3(c.xy, 0.0) * w.z;
}
// Which lump of stone this is, and how near its edge: a number for the lump, and metres (of `p`) to the next.
vec2 lump(vec3 p) {
	vec3 i = floor(p - 0.5); float one = 9.0; float two = 9.0; float who = 0.0;
	for (int k = 0; k < 8; k++) { vec3 c = i + vec3(float(k & 1), float((k >> 1) & 1), float((k >> 2) & 1)); vec3 at = c + 0.5 + (vec3(dice(c), dice(c + 17.0), dice(c + 31.0)) - 0.5) * 0.8; vec3 d = abs(p - at); float far = max(max(d.x + d.y * 0.4, d.y + d.z * 0.4), d.z + d.x * 0.4);
		if (far < one) { two = one; one = far; who = dice(c + 53.0); } else { two = min(two, far); } }
	return vec2(who, two - one);
}
vec3 stone(float who) { return who < 0.42 ? mix(vec3(0.42, 0.40, 0.39), vec3(0.62, 0.56, 0.51), who / 0.42) : who < 0.80 ? mix(vec3(0.95, 0.82, 0.68), vec3(1.15, 1.02, 0.88), (who - 0.42) / 0.38) : mix(vec3(1.55, 1.46, 1.34), vec3(2.1, 2.02, 1.92), (who - 0.80) / 0.20); }
vec3 ember(float t) { return vec3(1.0, 0.16, 0.02) * smoothstep(0.02, 0.4, t) * 1.2 + vec3(1.0, 0.5, 0.12) * smoothstep(0.3, 0.75, t) * 3.0 + vec3(1.0, 0.92, 0.8) * smoothstep(0.7, 1.0, t) * 8.0; }
void fragment() {
	vec3 cut = normalize(cross(dFdx(pos), dFdy(pos))); cut *= dot(cut, nrm) < 0.0 ? -1.0 : 1.0; vec3 face = abs(cut);
	// Stone breaks in faces with an edge between them. A normal smoothed over that edge would make it wax.
	vec3 flat_n = normalize(mix(normalize(nrm), cut, edge * smoothstep(3.0, 20.0, -VERTEX.z)));
	// The smoothed normal picks the planes, but one that a cut face stands edge-on to would smear, so it is left out.
	vec3 w = pow(abs(flat_n), vec3(6.0)) * smoothstep(vec3(0.12), vec3(0.42), face) + face * face * 0.002; w /= w.x + w.y + w.z; vec3 p = pos / metres; vec3 q = pos / (metres * 3.7) + 0.37;
	vec3 a = three(arm, p, w, 0.0); vec3 near = three(diff, p, w, 0.0); vec3 far = three(diff, q, w, 0.9);
	vec3 bump = lean(nor, p, w, 0.0) * 0.55 + lean(nor, q, w, 0.9) * 0.55 + lean(cracks, pos / 0.9, w, 0.4) * 0.45 + lean(cracks, pos / 7.0, w, 1.3) * 0.55; bump += lean(low_nor, pos / 0.8, w, 0.7) * 0.8 * smoothstep(26.0, 5.0, -VERTEX.z); vec3 local = normalize(flat_n + bump * 0.80);
	// So small a body has no up. It is wrapped in its own crumbs, all the way round: deep in the hollows, thin where the stone stands proud.
	float drift = dim(low_diff, pos / 9.7 + 0.21, w, 1.1); float low = loose ? 0.0 : smoothstep(0.38, 0.54, (0.62 - a.r) * 0.55 + (drift - 0.141) * 5.0 + 0.50);
	float off = bitten.w > 0.0 ? distance(pos, bitten.xyz) + (a.r - 0.5) * 0.12 : 9.0; float burst = smoothstep(0.46, 0.20, off); low = max(low, burst);
	vec3 gravel = three(low_diff, pos / 2.3, w, 0.3); vec3 heap = normalize(flat_n + lean(low_nor, pos / 2.3, w, 0.3) * 0.9);
	float grey = mix(0.075, dot(near, vec3(0.33)), 0.8) * mix(0.88, 1.14, smoothstep(0.03, 0.16, dot(far, vec3(0.33))));
	vec3 col = mix(grey * vec3(1.20, 1.0, 0.80) * 1.35 + 0.006, dot(gravel, vec3(0.33)) * vec3(0.50, 0.42, 0.335), low); float tone = dot(three(diff, pos / 41.0 + 0.13, w, 0.5), vec3(0.33)); col *= 0.62 * pale * mix(0.88, 1.14, smoothstep(0.04, 0.17, tone)); local = normalize(mix(local, heap, low)); vec3 rough = mix(a, three(low_arm, pos / 2.3, w, 0.3), low);
	// Broken stone is paler than old, but for the hole itself, and cracks run out from it.
	if (off < 1.4) { vec3 d = pos - bitten.xyz; vec3 e1 = normalize(cross(flat_n, vec3(0.31, 0.95, 0.1))); vec3 e2 = cross(flat_n, e1); float round_ = atan(dot(d, e1), dot(d, e2)); float line = abs(sin(round_ * 2.5 + (a.r - 0.5) * 3.0 + off * 3.0)); float crack = smoothstep(0.07, 0.015, line * off) * smoothstep(1.3, 0.3, off + sin(round_ * 3.0 + 1.0) * 0.25); col = mix(col, col * 1.9 + 0.012, burst * smoothstep(0.06, 0.20, off)); col *= 1.0 - 0.85 * max(crack, smoothstep(0.17, 0.08, off)); }
	float away = -VERTEX.z; vec3 bent = pos + (a - 0.5) * 0.5 + bump * 0.22; vec3 torn = bent + (vec3(dim(low_diff, pos / 11.0, w, 0.2), dim(low_diff, pos / 11.0 + 0.41, w, 0.9), dim(low_diff, pos / 11.0 + 0.77, w, 1.6)) - 0.141) * 36.0 + (dot(gravel, vec3(0.33)) - 0.143) * vec3(3.2, -2.4, 2.8); // one stone goes into the next with no clean edge
	vec2 big = lump(torn / 7.5 + 3.1); vec2 small = lump(bent / 1.7 + 9.7); vec3 made = stone(loose ? fract(pale * 7.31) : big.x);
	made = mix(vec3(0.85, 0.79, 0.73), made, 0.82) * mix(vec3(1.0), stone(small.x), 0.42 * smoothstep(110.0, 30.0, away)); col *= mix(made, vec3(0.85, 0.76, 0.66), low * 0.6);
	if (!loose) col *= 1.0 - 0.40 * (smoothstep(0.020, 0.0, big.y) * smoothstep(0.3, 0.7, a.g) + smoothstep(0.05, 0.0, small.y) * 0.6 * smoothstep(30.0, 8.0, away)) * (1.0 - low);
	// Ore is not paint: it sits in the stone in grains and threads, thickest in the middle of the vein.
	float grain = dot(three(diff, pos / 0.85, w, 1.7), vec3(0.33)) * 3.0 + dot(three(diff, pos / 6.3, w, 0.8), vec3(0.33)) * 5.0 + dot(bump, vec3(0.5)) * 0.4; vec3 vein = smoothstep(vec3(0.58), vec3(0.72), COLOR.rgb * 0.80 + vec3(grain - 0.62) * COLOR.rgb * 1.5); vein *= mix(1.0, 0.45, low);
	float glow = 0.0; for (int k = 0; k < 12; k++) { if (hot[k].w <= 0.0) continue; float d = distance(pos, hot[k].xyz); glow = max(glow, hot[k].w * exp(-d * d * 1.5)); }
	col = mix(col, col * vec3(1.10, 0.95, 0.85), smoothstep(0.35, 0.9, COLOR.r)); col = mix(col, col * vec3(0.90, 1.02, 0.97), smoothstep(0.35, 0.9, COLOR.g)); col = mix(col, col * 1.15, smoothstep(0.35, 0.9, COLOR.b));
	col = mix(col, vec3(0.36, 0.31, 0.28), vein.r); col = mix(col, vec3(0.62, 0.30, 0.16), vein.g); col = mix(col, vec3(0.30, 0.40, 0.47), vein.b);
	float metal = max(vein.r * 0.85, vein.g * 0.95);
	ALBEDO = col; AO = rough.r * 0.30; AO_LIGHT_AFFECT = 0.0; METALLIC = metal; ROUGHNESS = mix(mix(clamp(rough.g * 1.05, 0.55, 1.0), 0.34, metal), 0.10, vein.b); SPECULAR = mix(0.35, 0.6, max(metal, vein.b)); // What lights the side the sun does not: the planet, from below and behind, and a little off the ship's lamps and her side.
	vec3 world = mat3(INV_VIEW_MATRIX) * normalize(seen * local); EMISSION = ember(glow) + col * vec3(0.9, 0.95, 1.0) * lift * (0.42 + 0.40 * max(dot(world, vec3(-0.35, -0.55, -0.75)), 0.0) + 0.35 * max(-world.x, 0.0) + 0.30 * (local.x + local.y + local.z) * 0.33);
	NORMAL = normalize(seen * local);
}
