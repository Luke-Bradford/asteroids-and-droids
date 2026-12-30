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
varying flat float what; varying float edge; varying float open_; varying vec2 mend; varying float inside;

void _corner(int col, float picture, out vec3 p, out vec3 n) {
	vec4 t = texelFetch(page, ivec2(col & 4095, int(picture) * lines + (col >> 12)), 0); p = low + t.rgb * (high - low);
	float w = floor(t.a * 65535.0 + 0.5); float x = floor(w / 256.0); vec2 f = vec2(x, w - x * 256.0) / 255.0 * 2.0 - 1.0; n = vec3(f, 1.0 - abs(f.x) - abs(f.y)); float k = max(-n.z, 0.0); n.xy += mix(vec2(k), vec2(-k), greaterThanEqual(n.xy, vec2(0.0)));
}

void vertex() {
	other_way = turned_over(MODEL_MATRIX);
#ifdef STILL
	what = floor(COLOR.a * 255.0 + 0.5); edge = COLOR.b * 0.12; open_ = COLOR.r; mend = CUSTOM0.xy; inside = 0.0;
#else
	vec4 now_ = when(MODEL_MATRIX, walks); int col = int(UV2.x + 0.5); vec3 p; vec3 n; vec3 q; vec3 m; _corner(col, now_.x, p, n); _corner(col, now_.y, q, m); p = mix(p, q, now_.z); n = mix(n, m, now_.z);
	if (now.w > 0.001) { vec3 p2; vec3 n2; _corner(col, then.x, p2, n2); _corner(col, then.y, q, m); p = mix(p, mix(p2, q, then.z), now.w); n = mix(n, mix(n2, m, then.z), now.w); }
	n = normalize(n); p -= n * UV2.y; inside = step(0.001, UV2.y); n = inside > 0.5 ? -n : n; what = floor(COLOR.a * 255.0 + 0.5); edge = COLOR.b * 0.12; open_ = mix(COLOR.r, COLOR.g, then.w); mend = CUSTOM0.xy;
	turn_away(p, n, CUSTOM0.zw, now_); if (mod(what, 4.0) > 1.5 && turned.w > 0.5) p = vec3(0.0, -1.0, 0.0);
	VERTEX = p; NORMAL = n;
#endif
}

void fragment() {
	float kind = mod(what, 4.0); float which = floor(what / 4.0); float seed = turned.z; vec4 wear = kind < 0.5 ? on_top : kind < 1.5 ? on_legs : on_back; vec3 col = wear.rgb; int weave = int(wear.a + 0.5);
	float ribbed = 0.0; if (kind < 0.5 || (kind < 1.5 && johns)) { ribbed = 1.0 - smoothstep(0.052, 0.054, edge); if (ribbed > 0.5) weave = kind < 0.5 ? 1 : 7; }
	// Cuffs let out, and knitted on again of whatever wool there was.
	if (kind < 0.5 && ribbed > 0.5 && dice(vec2(seed, 3.0)) < 0.35) col = WOOLS[int(dice(vec2(seed, 4.0)) * 5.99)];
	vec2 at = UV / ACROSS[weave]; vec4 t = texture(weaves, vec3(at.x, 1.0 - at.y, float(weave))); vec2 lean = (t.rg * 2.0 - 1.0); float shine = 0.0;
	vec3 view = VIEW; vec3 n = normalize(NORMAL) * other_way;
	if (kind > 1.5) { // The bed's own blanket: a stripe at either end, and a thinner one by it.
		float far = min(UV.x, 1.95 - UV.x); float s = smoothstep(0.200, 0.203, far) * smoothstep(0.283, 0.280, far) + smoothstep(0.310, 0.312, far) * smoothstep(0.325, 0.323, far); vec3 stripe = WOOLS[int(dice(vec2(seed, 9.0)) * 5.99)]; col = mix(col, distance(stripe, col) < 0.05 ? col * 0.35 : stripe, s);
		float hem = smoothstep(0.013, 0.010, edge); col *= 1.0 - 0.30 * hem; float stitch = smoothstep(0.0022, 0.0010, abs(edge - 0.009)) * step(0.45, fract((UV.x + UV.y) * 90.0)); col = mix(col, WOOLS[0] * 0.8, stitch * 0.7);
	} else if (kind > 0.5 && !johns) { float s = abs(edge - 0.026); col *= 1.0 - 0.35 * smoothstep(0.0022, 0.0008, s); col *= 1.0 - 0.22 * smoothstep(0.004, 0.0, edge); }
	// Wool that has been washed for years: lighter where it rubs, felted in patches, never one colour.
	float big = mist(UV * 5.0 + seed * 7.1) * 0.6 + mist(UV * 17.0 + seed) * 0.4; float fine = mist(UV * 140.0); col *= 0.80 + 0.30 * big + 0.14 * (fine - 0.5);
	float deep = mix(0.42, 1.12, t.b) * mix(0.72, 1.0, t.a); float depth_ = 1.0;
	// Darns and patches, in some other wool than it was made of. Not everybody has all of them.
	if (which > 0.5 && max(abs(mend.x), abs(mend.y)) < 0.5) {
		bool tape = which > 4.5; float luck = dice(vec2(seed * 1.7 + kind, which)); if (luck < (kind < 0.5 && which > 3.5 ? 0.16 : 0.48) || tape) {
			int cell = tape ? 6 : int(dice(vec2(seed + 11.0, which + kind * 5.0)) * 5.99); vec2 u = (vec2(mend.x, -mend.y) + 0.5 + vec2(float(cell % 4), float(cell / 4))) / vec2(4.0, 2.0); vec4 m = texture(mends, u); vec3 other = tape ? vec3(0.50, 0.47, 0.40) : mix(WOOLS[int(dice(vec2(seed + 5.0, which * 3.0 + kind)) * 5.99)], col, 0.30);
			if (cell == 5) { col = mix(col, col * 1.35 + 0.012, m.a * 0.8); deep = mix(deep, 0.92, m.a * 0.6); lean *= 1.0 - 0.6 * m.a; }
			else { float a = smoothstep(0.3, 0.6, m.a); col = mix(col, other, a); deep = mix(deep, min(m.b / 0.72, 1.0) * mix(0.62, 0.86, big), a); lean = mix(lean, (m.rg * 2.0 - 1.0) * vec2(1.0, 1.0), a); }
		}
	}
	n = leans(n, VERTEX, UV, lean * (kind > 1.5 ? 0.75 : 1.15));
	// Hairs that stand up off it catch what light there is at its edge.
	float graze = pow(1.0 - clamp(dot(n, view), 0.0, 1.0), 3.0); col = col * deep + (col * 0.55 + 0.010) * graze * (kind > 0.5 && kind < 1.5 && !johns ? 0.35 : 1.0);
	if (FRONT_FACING != (other_way > 0.0) && kind < 1.5) col *= 0.45;
	NORMAL = n; ALBEDO = col; ROUGHNESS = 0.95; SPECULAR = 0.16; METALLIC = 0.0;
	float open = max(open_ * mix(0.75, 1.0, t.a), 0.06); AO = open; AO_LIGHT_AFFECT = 0.45; vec3 way = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); IRRADIANCE = room_light((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, way, open);
}
