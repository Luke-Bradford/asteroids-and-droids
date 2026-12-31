// Everything on her that is thicker than a rail. SMALL: a piece that keeps its light at its corners, and has no plating of its own.
#include "res://kit/parasol_light.gdshaderinc"
#include "res://kit/parasol_crumple.gdshaderinc"
uniform float ground = 0.0;    // 1: her deck, with her road on it and all that a hundred years did there, as tools/parasol_plan.py has it from afar
uniform sampler2D from_afar : repeat_disable, filter_linear_mipmap_anisotropic;
uniform vec4 lies_on = vec4(-9.0, -26.0, 45.0, 48.0);
uniform float handled = 0.0;   // how much of its paint hands have had off it
void vertex() { spot = VERTEX; looks = NORMAL; }

void fragment() {
	vec2 px = fwidth(UV); float side = FRONT_FACING ? 1.0 : -1.0; vec3 n = normalize(looks) * side; float px_ = max(px.x, px.y); vec2 lean = vec2(0.0); float weld = 0.0; float tone = 0.0; float sewn = 0.0;
#ifdef SMALL
	vec4 on = vec4(0.0, 0.25 * (1.0 - COLOR.b), COLOR.b, 0.0); vec4 lamps = vec4(COLOR.r, COLOR.g, 0.0, COLOR.a); float part = 0.5; on.a = has_had(spot, n, COLOR.a);
	// The one lamp is small and near, so the small things about it take it straight.
	vec3 to = lamp_at - spot; float far2 = dot(to, to); vec3 dir = to / sqrt(far2); lamps.b = sqrt(clamp(max(dot(n, dir), 0.0) * smoothstep(0.25, 0.75, dot(-dir, lamp_to)) * 1.6 / (0.3 + far2), 0.0, 1.0)) * COLOR.b;
#else
	vec4 on = texture(page, UV2); vec4 lamps = texture(lamplight, UV2); float part = COLOR.r;
#endif
	vec3 dx = dFdx(VERTEX); vec3 dy = dFdy(VERTEX); vec3 px2 = cross(dy, NORMAL); vec3 px1 = cross(NORMAL, dx); vec3 t = px2 * dFdx(UV.x) + px1 * dFdy(UV.x); vec3 b = px2 * dFdx(UV.y) + px1 * dFdy(UV.y);
	float most = inversesqrt(max(dot(t, t), dot(b, b)) + 1e-20); t *= most; b *= most;
#ifndef SMALL
	// Sheets, each with its butts somewhere else, and between the frames each a little hollow.
	float row = floor(UV.y / plate.y); float along = UV.x / plate.x + hash(vec2(row, part * 17.0)); float id = hash(vec2(row + part * 31.0, floor(along)));
	vec2 f = vec2(fract(along), fract(UV.y / plate.y)); vec2 off = min(f, 1.0 - f) * plate; vec2 which = sign(f - 0.5); float a = line(off.x, seam, px.x); float c = line(off.y, seam, px.y); weld = max(a, c);
	lean += which * vec2(a * step(0.012, off.x), c * step(0.012, off.y)) * 0.02 * smoothstep(0.10, 0.02, px_); tone = (id - 0.5) * 0.16 * uneven;
	lean += ((vec2(hash(vec2(id, 3.1)), hash(vec2(id, 7.7))) - 0.5) + (f - 0.5) * vec2(0.5, 1.3) * smoothstep(0.30, 0.08, px_ / plate.y)) * tilt;
	vec2 w = UV / cell; float deep = 0.35 + 1.3 * hash(floor(w) + part * 7.0); float seen = smoothstep(0.32, 0.06, px_ / min(cell.x, cell.y));
	if (quilted > 0.0) {
		// Sewn through in rows: fat between the stitches, drawn in to nothing at each row, with small creases running out from it.
		vec2 u = fract(w) - 0.5; vec2 e = 0.5 - abs(u); float in_row = min(e.x * cell.x, e.y * cell.y); weld = max(weld, line(in_row, 0.012, px_) * 0.7);
		lean += sign(u) * vec2(exp(-e.x * cell.x / 0.10), exp(-e.y * cell.y / 0.10)) * 0.75 * quilted * seen * vec2(1.0, 1.0);
		lean += u * 0.35 * quilted * deep * seen;
		// The thread: one stitch after another along every row, and a tuft where two rows cross.
		vec2 d = e * cell; float shows = smoothstep(0.018, 0.007, px_); float a1 = line(d.x - 0.04, 0.006, px_) * step(0.4, fract(UV.y / 0.06)); float a2 = line(d.y - 0.04, 0.006, px_) * step(0.4, fract(UV.x / 0.06)); float tuft = 1.0 - smoothstep(0.045, 0.070, length(d)); sewn = max(tuft * smoothstep(0.05, 0.02, px_), max(a1, a2) * 0.6 * shows); weld = max(weld, max(a1, a2) * 0.9 * shows); weld = max(weld, tuft * 0.95 * smoothstep(0.05, 0.015, px_)); float run = sin(UV.x * 23.0 + hash(floor(w)) * 9.0 + sin(UV.y * 9.0) * 1.5) * exp(-e.y * cell.y / 0.22) + sin(UV.y * 21.0 + hash(floor(w) + 4.0) * 9.0 + sin(UV.x * 8.0) * 1.5) * exp(-e.x * cell.x / 0.22); lean += vec2(run, run) * 0.10 * quilted * smoothstep(0.08, 0.02, px_);
	} else {
		lean += vec2(sin(fract(w.x) * TAU) * smoothstep(0.0, 0.25, 0.5 - abs(fract(w.y) - 0.5)), sin(fract(w.y) * TAU) * 0.35 * (0.5 - 0.5 * cos(fract(w.x) * TAU))) * bow * deep * seen;
		float from = abs(fract(w.x + 0.5) - 0.5) * cell.x; weld = max(weld, line(from, 0.05, px.x) * frames * 0.6 * step(0.001, bow));
	}
	vec2 g = UV * vec2(0.031, 0.052) + part * 3.0; vec2 e2 = vec2(0.03, 0.0); float big = textureLod(grime, g, 5.0).r; lean += vec2(textureLod(grime, g + e2.xy, 5.0).r - big, textureLod(grime, g + e2.yx, 5.0).r - big) * crumple * 0.12;
#else
	float id = 0.5;
#endif
	float piece = 0.5;
	if (slack > 0.0) {
		vec2 q = UV * mat2(vec2(0.86, 0.5), vec2(-0.5, 0.86)); vec4 a = crumpled(q * vec2(1.5, 2.3)); vec4 b = crumpled(q * vec2(5.6, 4.4) + a.xy * 3.0); vec4 c3 = crumpled(q * vec2(15.0, 19.0) + b.xy * 3.0); float s3_ = smoothstep(0.035, 0.008, px_); float s1_ = smoothstep(0.30, 0.05, px_); float s2_ = smoothstep(0.10, 0.02, px_);
		lean += a.xy * 0.35 * s1_ + b.xy * 0.70 * s2_ + c3.xy * 0.95 * s3_; piece = mix(0.5, a.z, s1_) * 0.15 + mix(0.5, b.z, s2_) * 0.40 + mix(0.5, c3.z, s3_) * 0.45;
		// Its hem is torn, and not cut.
		float hem = min(UV.y, 12.6 - UV.y); if (hem < 0.30 * texture(grime, vec2(UV.x * 0.43, 0.3)).r + 0.16 * texture(grime, UV * vec2(1.9, 1.1)).r - 0.16) discard; weld = max(weld, max(a.w * 0.22 * s1_, b.w * 0.12 * s2_));
	}
	if (ribs > 0.0) { float u = fract(UV.y / ribs); float near = smoothstep(0.55, 0.15, px.y / ribs); lean.y += sin(u * TAU) * 0.42 * near; weld = max(weld, (1.0 - smoothstep(0.0, 0.22, min(u, 1.0 - u))) * 0.6 * near + (1.0 - near) * 0.12); }
	vec2 at = UV / metres + part * 5.3; vec3 s1 = texture(scan, at).rgb; vec3 s2 = texture(scan, at.yx * 0.37 + 0.31).rgb; float scuff = clamp((s1.r * 0.6 + s2.r * 0.4 - 0.5) * 1.5 + 0.5, 0.0, 1.0); scuff = mix(0.5, scuff, smoothstep(0.30, 0.06, px_)); float rough = s1.g * 0.6 + s2.g * 0.4;
	vec3 fine = texture(nor, at).xyz * 2.0 - 1.0; lean += fine.xy * 0.05 * smoothstep(0.08, 0.01, px_); float cloud = texture(grime, UV * vec2(0.013, 0.021) + part).r; float speck = texture(grime, UV * vec2(0.19, 0.27) + part * 3.0).r;

	vec3 col = paint * (1.0 + tone) * mix(1.0 - blotch, 1.0 + blotch * 0.8, scuff) * mix(0.93, 1.05, cloud); float r = clamp(1.0 - gloss + (rough - 0.5) * 0.28 + (0.5 - scuff) * 0.10 + (cloud - 0.5) * 0.14, 0.12, 1.0); float m = metal;
	// A hundred years of the light going round. Under a seam or a strap it is as it was.
	float had = clamp(on.a * mix(0.86, 1.10, cloud), 0.0, 1.0); col = mix(col, col * burns * mix(1.04, 0.90, smoothstep(0.3, 0.7, scuff * 0.6 + cloud * 0.4)), had * (1.0 - weld * 0.5)); r = mix(r, 0.88, had * 0.7); m *= 1.0 - had * 0.4;
	col = mix(col, col * vec3(0.52, 0.50, 0.47), on.g * mix(0.6, 1.2, speck) * 0.8); col = mix(col, vec3(0.32, 0.315, 0.30), smoothstep(0.35, 0.65, on.r + (scuff - 0.5) * 0.4) * rubs * 0.7);
	if (handled > 0.0) { float bare = smoothstep(0.46, 0.60, texture(grime, vec2(UV.x * 0.21 + part, part * 3.0)).r) * smoothstep(0.30, 0.62, scuff) * handled; col = mix(col, vec3(0.46, 0.45, 0.43), bare); m = mix(m, 0.8, bare); r = mix(r, 0.34, bare); }
	if (ground > 0.0 && n.y > 0.5) {
		vec4 g4 = texture(from_afar, (spot.xz - lies_on.xy) / lies_on.zw); had = soft(length(spot.xz) - in_, 0.10) * (1.0 - g4.b);
		col = paint * mix(0.90, 1.05, id) * mix(0.92, 1.06, cloud) * mix(vec3(1.0), burns * mix(1.08, 0.76, g4.a) * mix(0.66, 1.06, id), had); col *= 1.0 - 0.45 * g4.g * (1.0 - g4.r);
		vec3 road = mix(vec3(0.115, 0.118, 0.120), vec3(0.30, 0.295, 0.28), g4.g * 0.7) * mix(vec3(1.0), vec3(1.05, 0.92, 0.76), had * 0.7);
		col = mix(col, road, g4.r); r = mix(r, mix(0.62, 0.44, g4.g), g4.r); m = mix(0.0, 0.55, g4.r); lean *= 1.0 - g4.r; weld *= 1.0 - g4.r; sewn *= 1.0 - g4.r;
		col *= mix(0.42, mix(0.17, 0.255, had), clamp(falls(spot), 0.0, 1.0)); // as an eye has it that stands on her deck, and has stopped down for the light there
	}
	col *= (1.0 - weld * 0.42 * step(0.001, seam)) * (1.0 - sewn * 0.55);

	NORMAL = normalize(NORMAL - t * lean.x - b * lean.y); mat3 back = mat3(INV_VIEW_MATRIX); vec3 bent = normalize((back * NORMAL) * mat3(MODEL_MATRIX)); vec3 v = normalize((back * VIEW) * mat3(MODEL_MATRIX));
	ALBEDO = col; ROUGHNESS = clamp(r, 0.14, 1.0); METALLIC = m;
	vec3 all = lit(spot, bent, n, lamps, on.b); vec3 f0 = mix(vec3(0.04), col, m); float nv = clamp(dot(bent, v), 0.0, 1.0); vec3 sends = f0 + (max(vec3(1.0 - ROUGHNESS), f0) - f0) * pow(1.0 - nv, 5.0);
	vec3 see = mirrored(reflect(-v, bent), lamps, on.b) + all * 0.25;
	EMISSION = all * col * (1.0 - m) + see * sends + shine(bent, vec3(0.0, 1.0, 0.0), v, clamp(ROUGHNESS, 0.25, 1.0), f0) * SUN * sun * falls(spot) * lamps.a;
	// Film: from under it one sees the sun come through where the metal has gone from it, and its creases dark.
	if (slack > 0.0) { float down = side * looks.y < 0.0 ? 1.0 : 0.25; EMISSION += SUN * sun * falls(spot) * lamps.a * abs(n.y) * slack * down * vec3(0.47, 0.25, 0.10) * mix(0.25, 1.5, piece) * (1.0 - weld * 0.8); }
	AO = 1.0;
}

void light() {
	// The engine's sun is as strong as it is where the eye is, and hers is told above.
	if (!LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * ATTENUATION * LIGHT_COLOR / PI; SPECULAR_LIGHT += shine(NORMAL, LIGHT, VIEW, ROUGHNESS, mix(vec3(0.04), ALBEDO, METALLIC)) * ATTENUATION * LIGHT_COLOR * SPECULAR_AMOUNT; }
}
