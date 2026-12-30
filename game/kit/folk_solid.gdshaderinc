// What of them does not bend: head, hands, collar, cuffs, shoes, cap and cup.
#include "res://kit/folk.gdshaderinc"
uniform sampler2DArray weaves : repeat_enable, filter_linear_mipmap_anisotropic;
const vec3 SOCKS[4] = vec3[](vec3(0.092, 0.096, 0.100), vec3(0.060, 0.061, 0.066), vec3(0.070, 0.088, 0.122), vec3(0.075, 0.078, 0.058));
varying flat float stuff; varying float open_; varying float shade; varying float hair; varying vec3 rest;

void vertex() {
	other_way = turned_over(MODEL_MATRIX);
#ifdef STILL
	stuff = floor(CUSTOM0.w + 0.5); open_ = COLOR.r; shade = COLOR.b; hair = COLOR.a; rest = VERTEX;
#else
	vec4 now_ = when(MODEL_MATRIX, walks); mat4 a = bone(int(CUSTOM0.x + 0.5), now_); vec3 p = (a * vec4(VERTEX, 1.0)).xyz; vec3 n = (a * vec4(NORMAL, 0.0)).xyz; rest = VERTEX;
	if (CUSTOM0.z > 0.002) { mat4 b = bone(int(CUSTOM0.y + 0.5), now_); p = mix(p, (b * vec4(VERTEX, 1.0)).xyz, CUSTOM0.z); n = mix(n, (b * vec4(NORMAL, 0.0)).xyz, CUSTOM0.z); }
	stuff = floor(CUSTOM0.w + 0.5); open_ = mix(COLOR.r, COLOR.g, then.w); shade = COLOR.b; hair = COLOR.a; n = normalize(n); turn_away(p, n, UV2, now_); VERTEX = p; NORMAL = n;
#endif
}

void fragment() {
	vec3 col = of_skin.rgb; float r = 0.52; float sp = 0.34; vec3 n = normalize(NORMAL) * other_way; float seed = turned.z; vec2 lean = vec2(0.0); float deep = 1.0; int k = int(stuff); float me = 0.0; float graze = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 3.0);
	if (k == 0) {
		// Skin that has not seen the sun for a hundred years: thin, uneven, redder where blood lies near.
		float blot = mist(rest.xy * 60.0 + rest.z * 41.0) * 0.55 + mist(rest.zy * 190.0 + rest.x * 90.0) * 0.45; float pore = mist(rest.xy * 1500.0 + rest.z * 900.0);
		col = mix(vec3(dot(col, vec3(0.3, 0.6, 0.1))), col, 0.86); col *= 0.76 + 0.48 * blot; col = mix(col, col * vec3(1.08, 0.80, 0.76), 0.7 * smoothstep(0.50, 0.75, mist(rest.xy * 24.0 + rest.z * 19.0 + seed))); col = mix(col, col * vec3(1.12, 0.74, 0.70), clamp(shade * 0.75 + of_skin.a * (blot - 0.3), 0.0, 1.0)); lean = vec2(pore - 0.5, mist(rest.yz * 1300.0) - 0.5) * 0.16; r = 0.40 + 0.16 * blot; sp = 0.42;
		// Lines, across the neck and round the wrist, more of them in whoever is grey; and the spots that come with years.
		float old = 0.35 + 0.65 * of_hair.a; float line = pow(1.0 - abs(2.0 * mist(vec2(rest.y * 150.0 + 2.0 * mist(rest.xz * 40.0), (rest.x + rest.z) * 14.0 + seed)) - 1.0), 7.0); col *= 1.0 - 0.07 * line * old; lean.y += 0.16 * line * old;
		col *= 1.0 - 0.14 * of_hair.a * smoothstep(0.80, 0.90, mist(rest.xy * 170.0 + rest.z * 130.0 + seed));
		float h = smoothstep(0.10, 0.56, hair * 0.85 + (mist(rest.xy * 700.0 + rest.z * 500.0) - 0.5) * 0.45 * step(0.02, hair)); col = mix(col, mix(of_hair.rgb * 0.75, vec3(0.135, 0.128, 0.118), of_hair.a * 0.85), h * mix(0.97, 0.84, of_hair.a)); r = mix(r, 0.8, h); sp = mix(sp, 0.2, h);
		// Light goes a little way into it and comes out red at the edge of a shadow.
		col += col * vec3(0.10, 0.02, 0.01);
	} else if (k == 1) { col = mix(vec3(0.20, 0.17, 0.15), vec3(0.012, 0.009, 0.007), smoothstep(0.15, 0.4, shade)); r = 0.25; }
	else if (k == 4 || k == 10 || k == 12) {
		int w = k == 4 ? 7 : k == 10 && hair > 0.5 ? 1 : 0; float across = w == 7 ? 0.060 : w == 1 ? 0.088 : 0.080; vec4 t = texture(weaves, vec3(UV.x / across, 1.0 - UV.y / across, float(w))); lean = (t.rg * 2.0 - 1.0) * 1.1; deep = mix(0.45, 1.1, t.b) * mix(0.75, 1.0, t.a) * shade; r = 0.95; sp = 0.16;
#ifdef STILL
		bool foot = false; bool wrist = k == 4;
#else
		bool foot = rest.y < 0.40; bool wrist = !foot && abs(rest.x) > 0.17;
#endif
		col = k == 10 ? of_cap.rgb : foot ? SOCKS[int(of_cap.a * 3.99)] : wrist ? vec3(0.27, 0.25, 0.205) * 0.55 : on_top.rgb; if (foot) { lean *= 0.3; deep = mix(shade, deep, 0.35); } col *= 0.85 + 0.25 * mist(UV * 22.0 + seed); deep += graze * 0.5;
	} else if (k == 5) { vec4 t = texture(weaves, vec3(UV / 0.12, 6.0)); lean = (t.rg * 2.0 - 1.0); deep = mix(0.6, 1.1, t.b) * shade; col = mix(vec3(0.130, 0.105, 0.080), vec3(0.075, 0.080, 0.085), step(0.5, of_cap.a)); r = 0.95; sp = 0.15; deep += graze * 0.4; }
	else if (k == 6) { float w = mist(UV * 38.0); float f = mist(UV * vec2(420.0, 260.0)); col = vec3(0.050, 0.031, 0.020) * (0.75 + 0.6 * w); col = mix(col, vec3(0.13, 0.10, 0.075), smoothstep(0.55, 0.9, mist(UV * 15.0 + 4.0) * 0.6 + f * 0.35) * 0.45); deep = shade; r = 0.56 + 0.18 * w; sp = 0.4; lean = vec2(f - 0.5, mist(UV * 300.0 + 9.0) - 0.5) * 0.25; }
	else if (k == 7) { col = vec3(0.018, 0.017, 0.016); r = 0.8; sp = 0.3; deep = shade; }
	else if (k == 8) { col = vec3(0.11, 0.095, 0.070); r = 0.9; deep = shade; }
	else if (k == 9) { float w = mist(UV * 60.0); col = vec3(0.36, 0.35, 0.31) * (0.9 + 0.15 * w) * shade; col = mix(col, vec3(0.03, 0.03, 0.035), smoothstep(0.0855, 0.0865, UV.y) * 0.85); r = 0.34; sp = 0.5; }
	else if (k == 11) { col = vec3(0.030, 0.013, 0.006); r = 0.06; }
	n = leans(n, VERTEX, UV, lean); if (FRONT_FACING != (other_way > 0.0)) col *= 0.35;
	NORMAL = n; ALBEDO = col * deep; ROUGHNESS = r; SPECULAR = sp; METALLIC = me; float open = max(open_, 0.06); AO = open; AO_LIGHT_AFFECT = 0.45;
	vec3 way = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); IRRADIANCE = room_light((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, way, open);
}
