// What the Forty have on: a jumper, trousers or long underwear, and a blanket.
#include "res://kit/folk.gdshaderinc"
uniform sampler2D page : repeat_disable, filter_nearest;
uniform int lines = 6;
uniform vec3 low; uniform vec3 high;
uniform sampler2DArray weaves : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D mends : repeat_disable, filter_linear_mipmap_anisotropic;
uniform bool johns = false;                  // long underwear, with a ribbed end
const float ACROSS[8] = float[](0.080, 0.088, 0.150, 0.064, 0.040, 0.085, 0.120, 0.060);
const vec3 WOOLS[6] = vec3[](vec3(0.390, 0.310, 0.200), vec3(0.166, 0.117, 0.083), vec3(0.288, 0.313, 0.322), vec3(0.245, 0.262, 0.166), vec3(0.098, 0.128, 0.157), vec3(0.255, 0.080, 0.055));
varying flat float what; varying float edge; varying float open_; varying vec2 mend; varying float inside; varying float seam;

void _corner(int col, float picture, out vec3 p, out vec3 n) {
	vec4 t = texelFetch(page, ivec2(col & 4095, int(picture) * lines + (col >> 12)), 0); p = low + t.rgb * (high - low);
	float w = floor(t.a * 65535.0 + 0.5); float x = floor(w / 256.0); vec2 f = vec2(x, w - x * 256.0) / 255.0 * 2.0 - 1.0; n = vec3(f, 1.0 - abs(f.x) - abs(f.y)); float k = max(-n.z, 0.0); n.xy += mix(vec2(k), vec2(-k), greaterThanEqual(n.xy, vec2(0.0)));
}

void vertex() {
	other_way = turned_over(MODEL_MATRIX);
#ifdef STILL
	what = floor(COLOR.a * 255.0 + 0.5); edge = COLOR.b * 0.12; open_ = COLOR.r; mend = CUSTOM0.xy; inside = 0.0; seam = 1.0;
#else
	vec4 now_ = when(MODEL_MATRIX, walks); int col = int(UV2.x + 0.5); vec3 p; vec3 n; vec3 q; vec3 m; _corner(col, now_.x, p, n); _corner(col, now_.y, q, m); p = mix(p, q, now_.z); n = mix(n, m, now_.z);
	if (now.w > 0.001) { vec3 p2; vec3 n2; _corner(col, then.x, p2, n2); _corner(col, then.y, q, m); p = mix(p, mix(p2, q, then.z), now.w); n = mix(n, mix(n2, m, then.z), now.w); }
	n = normalize(n); p -= n * UV2.y; inside = step(0.001, UV2.y); n = inside > 0.5 ? -n : n; what = floor(COLOR.a * 255.0 + 0.5); edge = COLOR.b * 0.12; open_ = mix(COLOR.r, COLOR.g, then.w); mend = CUSTOM0.xy; seam = 1.0; vec2 goes = CUSTOM0.zw; if (mod(what, 4.0) > 0.5 && mod(what, 4.0) < 1.5) { seam = goes.y; goes.y = 0.0; }
	if (mod(what, 4.0) > 1.5) goes.x *= smoothstep(0.50, 0.68, p.y); // what lies over the knees stays with the knees
	turn_away(p, n, goes, now_); if (mod(what, 4.0) > 1.5 && turned.w > 0.5) p = vec3(0.0, -1.0, 0.0);
	VERTEX = p; NORMAL = n;
#endif
}

void fragment() {
	float kind = mod(what, 4.0); float which = floor(what / 4.0); float seed = turned.z; vec4 wear = kind < 0.5 ? on_top : kind < 1.5 ? on_legs : on_back; vec3 col = wear.rgb; int weave = int(wear.a + 0.5);
	float ribbed = 0.0; if (kind < 0.5 || (kind < 1.5 && johns)) { ribbed = 1.0 - smoothstep(0.052, 0.054, edge); if (ribbed > 0.5) weave = kind < 0.5 ? 1 : 7; }
	// Cuffs let out, and knitted on again of whatever wool there was.
	if (kind < 0.5 && ribbed > 0.5 && dice(vec2(seed, 3.0)) < 0.35) col = WOOLS[int(dice(vec2(seed, 4.0)) * 5.99)];
	vec2 at = UV / ACROSS[weave]; vec4 t = texture(weaves, vec3(at.x, 1.0 - at.y, float(weave))); 
	// Where a jumper is pulled out over a shoulder its stitches would be as big as thumbs: there it is told again at half the size.
	if (kind < 0.5) { vec3 a = dFdx(VERTEX); vec3 b = dFdy(VERTEX); vec2 c = dFdx(UV); vec2 d = dFdy(UV); float tight = sqrt(abs(c.x * d.y - c.y * d.x) / max(length(cross(a, b)), 1e-12)); t = mix(texture(weaves, vec3(at.x * 2.0, 1.0 - at.y * 2.0, float(weave))), t, smoothstep(0.50, 0.68, tight)); }
	vec2 lean = (t.rg * 2.0 - 1.0); float shine = 0.0;
	vec3 view = VIEW; vec3 n = normalize(NORMAL) * other_way;
	if (kind > 1.5) { // The bed's own blanket: a stripe at either end, and a thinner one by it.
		float far = min(UV.x, 1.95 - UV.x); float s = smoothstep(0.215, 0.218, far) * smoothstep(0.263, 0.260, far) + smoothstep(0.279, 0.281, far) * smoothstep(0.289, 0.287, far); vec3 stripe = WOOLS[int(dice(vec2(seed, 9.0)) * 5.99)]; col = mix(col, distance(stripe, col) < 0.09 ? col * 0.45 : stripe, s * mix(0.35, 0.75, mist(UV * 9.0 + seed * 3.0)));
		// Where a hand has had hold of it, for years, it is dark and flat with grease.
		float held = exp(-pow(length(vec2(far - 0.135, UV.y - 0.02)) / 0.13, 2.0)) + 0.5 * smoothstep(0.10, 0.0, UV.y) * mist(UV * 6.0 + seed); col *= 1.0 - 0.38 * min(held, 1.0) * (0.6 + 0.4 * mist(UV * 30.0)); lean *= 1.0 - 0.45 * min(held, 1.0);
		// Folded for a hundred years along the same lines, and lain on: pale along the folds, flat between some of them, and bits of everything in it.
		vec2 fold = abs(vec2(UV.x - 0.985, UV.y - 0.68) + (vec2(mist(UV * 5.0), mist(UV * 5.0 + 7.0)) - 0.5) * 0.012); float line = max(exp(-pow(fold.x / 0.007, 2.0)), exp(-pow(fold.y / 0.007, 2.0))) * (0.4 + 0.6 * mist(UV * 26.0 + seed)); col = mix(col, col * 1.35 + 0.004, 0.55 * line);
		float lain = smoothstep(0.42, 0.62, mist(UV * 2.6 + seed * 1.9)); lean *= 1.0 - 0.45 * lain; col *= 1.0 - 0.09 * lain; col += 0.05 * smoothstep(0.90, 0.96, mist(UV * 210.0 + seed)) * step(0.5, mist(UV * 9.0));
		float hem = smoothstep(0.013, 0.010, edge); col *= 1.0 - 0.30 * hem; float stitch = smoothstep(0.0022, 0.0010, abs(edge - 0.009)) * step(0.45, fract((UV.x + UV.y) * 90.0)); col = mix(col, WOOLS[0] * 0.8, stitch * 0.7);
	} else if (kind > 0.5 && !johns) { float s = abs(edge - 0.026); col *= 1.0 - 0.35 * smoothstep(0.0022, 0.0008, s); col *= 1.0 - 0.22 * smoothstep(0.004, 0.0, edge);
		// Sewn up the outside of the leg, one edge laid over the other, with two rows of stitching; it wears pale along the ridge.
		float x = seam; float w = max(fwidth(x), 0.0004); col *= 1.0 - 0.50 * smoothstep(0.0013 + w, 0.0003, abs(x)); col *= 1.0 + 0.16 * smoothstep(0.009, 0.004, abs(x - 0.004)); lean.x += 0.8 * smoothstep(0.004, 0.001, abs(x)) * sign(x);
		for (int i = 0; i < 2; i++) col *= 1.0 - 0.30 * smoothstep(0.0009 + w, 0.0003, abs(x - 0.0022 - 0.0056 * float(i))) * step(0.35, fract(UV.y * 260.0)); }
	// Wool that has been washed for years: lighter where it rubs, felted in patches, never one colour.
	float big = mist(UV * 5.0 + seed * 7.1) * 0.6 + mist(UV * 17.0 + seed) * 0.4; float fine = mist(UV * 140.0); col *= 0.80 + 0.30 * big + 0.14 * (fine - 0.5);
	// And not clean: spilt on, sat on, knelt in. Thin and pale where it is rubbed most.
	float spilt = smoothstep(0.52, 0.84, mist(UV * 6.5 + seed * 3.7)) * (0.5 + 0.5 * mist(UV * 23.0 + seed)); col *= 1.0 - (kind < 0.5 ? 0.18 : 0.30) * spilt; float thin = smoothstep(0.50, 0.90, mist(UV * 8.0 - seed * 5.3)); col = mix(col, col * 1.20, thin * (kind < 0.5 ? 0.30 : 0.5));
	if (kind < 1.5 && which > 0.5 && which < 2.5) { float rub = exp(-dot(mend, mend) * 7.0); col = mix(col, col * 1.45 + 0.012, rub * 0.55); lean *= 1.0 - 0.6 * rub; }
	if (kind > 0.5 && kind < 1.5) col *= mix(0.72, 1.0, smoothstep(0.0, 0.11, edge + 0.03 * mist(UV * 30.0)));
	float deep = mix(0.42, 1.12, t.b) * mix(0.72, 1.0, t.a); float depth_ = 1.0;
	vec2 mend_ = kind > 1.5 && which < 4.5 ? mend * 1.7 : mend;
	// Darns and patches, in some other wool than it was made of. Not everybody has all of them.
	if (which > 0.5 && max(abs(mend_.x), abs(mend_.y)) < 0.5) {
		bool tape = which > 4.5; float luck = dice(vec2(seed * 1.7 + kind, which)); bool pocket = !johns && kind > 0.5 && kind < 1.5 && which > 2.5;
		if (pocket) {
			// Not worn through but sewn on: a pocket, with a flap.
			vec2 q = abs(mend_) - vec2(0.40, 0.44); float e = max(q.x, q.y); float w = 0.006 + fwidth(mend_.x); float flap = abs(mend_.y - 0.22) + step(0.40, abs(mend_.x)); col *= 1.0 - 0.55 * smoothstep(w * 2.0, 0.0, abs(e)); col *= 1.0 - 0.60 * smoothstep(w * 2.0, 0.0, flap); col *= 1.0 - 0.22 * smoothstep(w, 0.0, abs(e + 0.045)) * step(0.4, fract((mend_.x + mend_.y) * 26.0));
			col *= 1.0 + 0.10 * smoothstep(0.0, -0.03, e); lean += mend_ * 0.9 * smoothstep(-0.12, 0.0, e) * step(e, 0.0); lean.y -= 0.6 * smoothstep(0.05, 0.0, abs(mend_.y - 0.19)) * step(e, 0.0);
		} else if (luck < (kind > 1.5 ? 0.45 : kind < 0.5 && which > 2.5 ? 0.12 : 0.55) || tape) {
			int cell = tape ? 6 : int(dice(vec2(seed + 11.0, which + kind * 5.0)) * 5.99); vec2 u = (vec2(mend_.x, -mend_.y) + 0.5 + vec2(float(cell % 4), float(cell / 4))) / vec2(4.0, 2.0); vec4 m = texture(mends, u); vec3 other = tape ? vec3(0.27, 0.25, 0.205) : mix(WOOLS[int(dice(vec2(seed + 5.0, which * 3.0 + kind)) * 5.99)], col, kind > 1.5 ? 0.90 : 0.55) * (0.82 + 0.30 * mist(mend_ * 5.0 + seed));
			if (cell == 5) { col = mix(col, col * 1.20 + 0.006, m.a * 0.7); deep = mix(deep, 0.92, m.a * 0.6); lean *= 1.0 - 0.6 * m.a; }
			else { float a = smoothstep(0.3, 0.6, m.a); if (!tape) { vec3 l = vec3(0.3, 0.6, 0.1); other *= pow(clamp(dot(col, l) / max(dot(other, l), 0.001), 0.3, 3.0), 0.90) * 1.12; } col = mix(col, other, a); deep = mix(deep, min(m.b / 0.72, 1.0) * mix(0.62, 0.86, big), a); lean = mix(lean, (m.rg * 2.0 - 1.0) * 1.7, a); float round_ = max(abs(mend_.x) / 0.36, abs(mend_.y) / 0.42); if (!tape) col *= 1.0 - 0.35 * smoothstep(0.10, 0.0, abs(round_ - 1.10)); }
		}
	}
	n = leans(n, VERTEX, UV, lean * (kind > 1.5 ? 0.58 : 1.15));
	// Hairs that stand up off it catch what light there is at its edge.
	float graze = pow(1.0 - clamp(dot(n, view), 0.0, 1.0), 3.0); col = col * deep + (col * 0.55 + 0.010) * graze * (kind > 0.5 && kind < 1.5 && !johns ? 0.35 : 1.0);
	if (FRONT_FACING != (other_way > 0.0) && kind < 1.5) col *= 0.45;
	NORMAL = n; ALBEDO = col; ROUGHNESS = 0.95; SPECULAR = 0.16; METALLIC = 0.0;
	float open = max(open_ * mix(0.75, 1.0, t.a), 0.06); AO = open; AO_LIGHT_AFFECT = 0.45; vec3 way = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); IRRADIANCE = room_light((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, way, open);
}
