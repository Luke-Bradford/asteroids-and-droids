// Everything on her that is thicker than a rail. SMALL: a piece that keeps its shade and lamplight at its corners, and has no plating of its own.
#include "res://kit/harrow.gdshaderinc"
void vertex() { spot = VERTEX; looks = NORMAL; }

void fragment() {
	if (gone_from(spot, FRAGCOORD.xy)) discard;
	vec2 px = fwidth(UV); vec3 n = normalize(looks) * (FRONT_FACING ? 1.0 : -1.0);
#ifdef SMALL
	vec4 on = vec4(0.0, 0.25 * (1.0 - COLOR.b), COLOR.b, 0.0); vec4 lamps = vec4(COLOR.r, COLOR.g, 0.0, COLOR.a); float part = 0.5;
#else
	vec4 on = texture(page, UV2); vec4 lamps = texture(lamplight, UV2); float part = COLOR.r;
#endif
	sunny = lamps.a;
	// Along her and round her, as the camera sees them.
	vec3 dx = dFdx(VERTEX); vec3 dy = dFdy(VERTEX); vec3 px2 = cross(dy, NORMAL); vec3 px1 = cross(NORMAL, dx); vec3 t = px2 * dFdx(UV.x) + px1 * dFdy(UV.x); vec3 b = px2 * dFdx(UV.y) + px1 * dFdy(UV.y);
	float most = inversesqrt(max(dot(t, t), dot(b, b)) + 1e-20); t *= most; b *= most;

	float wide = max(px.x, px.y); vec2 lean = vec2(0.0); float weld = 0.0; float id = part; float tone = 0.0;
#ifndef SMALL
	// A number that differs by a hair from one point to the next is no number to draw lots with.
	if (close > 0.0) part = floor(part * 1024.0 + 0.5) / 1024.0;
	// Strakes, each with its butts somewhere else.
	float row = floor(UV.y / plate.y); float along = UV.x / plate.x + hash(vec2(row, part * 17.0)); float butt = floor(along); id = hash(vec2(row + part * 31.0, butt));
	vec2 f = vec2(fract(along), fract(UV.y / plate.y)); vec2 off = min(f, 1.0 - f) * plate; vec2 which = sign(f - 0.5);
	if (close > 0.0) { id = hash(vec2(part * 31.0, 3.0)); f = vec2(0.5); off = plate; }  // it is one plate, as it was modelled
	float a = line(off.x, seam, px.x); float c = line(off.y, seam, px.y); weld = max(a, c);
	lean += which * vec2(a * step(0.012, off.x), c * step(0.012, off.y)) * 0.55 * smoothstep(0.10, 0.02, wide);
	tone = (id - 0.5) * 0.16 + (step(0.95, id) * 0.12 - step(id, 0.04) * 0.12); tone *= uneven;
	// No two plates were set quite alike, and each has drawn in along its welds: from far off that is all that the light has to break on.
	lean += ((vec2(hash(vec2(id, 3.1)), hash(vec2(id, 7.7))) - 0.5) * vec2(1.0, 1.6) + (f - 0.5) * vec2(0.5, 1.3) * smoothstep(0.30, 0.08, wide / plate.y)) * tilt;
	// Dished between frames, and here and there pushed in further than that.
	vec2 w = UV / cell; float deep = 0.35 + 1.3 * hash(floor(w) + part * 7.0); float seen = smoothstep(0.32, 0.06, wide / cell.x);
	lean += vec2(sin(fract(w.x) * TAU) * smoothstep(0.0, 0.25, 0.5 - abs(fract(w.y) - 0.5)), sin(fract(w.y) * TAU) * 0.35 * (0.5 - 0.5 * cos(fract(w.x) * TAU))) * bow * deep * seen;
	// Each frame is welded on behind, and the plate has drawn in along it.
	float from = abs(fract(w.x + 0.5) - 0.5) * cell.x; float behind = line(from, 0.07, px.x) * frames * (0.5 + hash(floor(w + vec2(0.5, 0.0)) + part)); weld = max(weld, behind * step(0.001, bow));
	vec2 g = UV * vec2(0.031, 0.052) + part * 3.0; vec2 e = vec2(0.03, 0.0); float big = textureLod(grime, g, 5.0).r;
	lean += vec2(textureLod(grime, g + e.xy, 5.0).r - big, textureLod(grime, g + e.yx, 5.0).r - big) * bow * crumple;
#endif
	if (ribs > 0.0) { float u = fract(UV.y / ribs); float near = smoothstep(0.55, 0.15, px.y / ribs); lean.y += sin(u * TAU) * 0.42 * near; weld = max(weld, (1.0 - smoothstep(0.0, 0.22, min(u, 1.0 - u))) * 0.6 * near + (1.0 - near) * 0.12); }

	// The scan twice at two sizes, that it may not be seen to repeat.
	vec2 at = UV / metres + part * 5.3; vec3 s1 = texture(scan, at).rgb; vec3 s2 = texture(scan, at.yx * 0.37 + 0.31).rgb; float scuff = clamp((s1.r * 0.6 + s2.r * 0.4 - 0.5) * 1.5 + 0.5, 0.0, 1.0); scuff = mix(0.5, scuff, smoothstep(0.30, 0.06, wide)); float rough = s1.g * 0.6 + s2.g * 0.4;
	vec3 fine = texture(nor, at).xyz * 2.0 - 1.0; lean += fine.xy * 0.05 * smoothstep(0.08, 0.01, wide);
	float brushed = 0.0; float pits = 0.0;
	if (close > 0.0) {
		// Laid on by hand in strokes as long as an arm and none quite level, over pits that were there before it.
		float here = close * smoothstep(0.012, 0.0025, wide); vec2 s = vec2(UV.x * 0.55 + texture(grime, UV * 0.11).r * 0.12, UV.y * 7.5 + texture(grime, UV * vec2(0.23, 0.17) + 0.4).r * 0.9);
		brushed = (texture(grime, s + part).r - 0.5) * here; vec2 q = mat2(vec2(0.86, 0.51), vec2(-0.51, 0.86)) * UV / 0.61; float p0 = texture(scan, q).r;
		pits = smoothstep(0.34, 0.20, p0) * here * smoothstep(0.45, 0.62, texture(grime, UV * 0.31 + 0.7).r); lean += (texture(nor, q).xy * 2.0 - 1.0) * 0.08 * here; lean.y += brushed * 0.22; }
	float cloud = texture(grime, UV * vec2(0.013, 0.021) + part).r; float speck = texture(grime, UV * vec2(0.19, 0.27) + part * 3.0).r;

	// Painted steel is one colour with an uneven shine. Uneven colour looks like concrete: only bare metal has much of it.
	vec3 col = paint * (1.0 + tone) * mix(1.0 - blotch, 1.0 + blotch * 0.8, scuff) * mix(0.96, 1.04, cloud); float r = clamp(1.0 - gloss + (id - 0.5) * tilt * 2.4 + (rough - 0.5) * 0.28 + (0.5 - scuff) * 0.10 + (cloud - 0.5) * 0.14, 0.12, 1.0); float m = metal; col *= 1.0 + brushed * 0.16; col *= 1.0 - pits * 0.16; r = clamp(r + brushed * 0.18 + pits * 0.2, 0.12, 1.0); vec3 bare = vec3(0.30, 0.295, 0.285);
	// The sun has been on some of it for a hundred years, and what it was on is chalk.
	float bleached = smoothstep(0.25, 0.9, dot(n, vec3(-0.74, 0.60, -0.22))) * lamps.a; col = mix(col, vec3(dot(col, vec3(0.3, 0.55, 0.15))) * 1.18 + 0.012, bleached * 0.18); r = mix(r, 0.85, bleached * 0.5);
#ifndef SMALL
	// It yellows too, slowly, as much as the sun and the heat of the mills under it have been at it: most high up and where it looks the sun in the
	// face, hardly at all under a ledge. That knows nothing of where one bay ends and the next begins.
	if (aged > 0.0) {
		float faced = smoothstep(0.10, 0.95, dot(n, vec3(-0.74, 0.60, -0.22))) * mix(0.25, 1.0, lamps.a) * smoothstep(0.25, 0.85, on.b); vec2 far = vec2(spot.z, spot.y + spot.x * 0.6);
		float slow = textureLod(grime, far * vec2(0.0061, 0.0083) + 0.37, 5.0).r * 0.65 + textureLod(grime, far * vec2(0.021, 0.034), 4.0).r * 0.35;
		col *= mix(vec3(1.0), vec3(1.03, 0.975, 0.845), aged * faced * mix(0.35, 1.0, smoothstep(2.0, 34.0, spot.y)) * smoothstep(0.34, 0.62, slow)); }
#endif
	// Trodden dust, that lies as it was carried and not plate by plate.
	if (dusty > 0.0) { float lies = texture(grime, spot.zx * vec2(0.017, 0.055) + 0.2).r * 0.7 + texture(grime, spot.zx * vec2(0.071, 0.13)).r * 0.3; col *= mix(1.0 - dusty, 1.0 + dusty, smoothstep(0.32, 0.68, lies)); }
	float ragged = (speck - 0.5) * 0.75 + (scuff - 0.5) * 0.55;
#ifndef SMALL
	if (torn > 0.5) {
		// Cloth gone: the drum itself, and on it what it breathed out, frozen.
		float hole = smoothstep(0.46, 0.54, on.a + ragged * 0.30); float hem = smoothstep(0.24, 0.5, on.a + ragged * 0.2) * (1.0 - hole); float ice = smoothstep(0.30, 0.62, cloud * 0.6 + speck * 0.5 + (0.5 - weld) * 0.1);
		vec3 drum = mix(vec3(0.115, 0.108, 0.10) * mix(0.8, 1.15, scuff), vec3(0.62, 0.68, 0.72), ice * 0.8); col = mix(col * (1.0 - hem * 0.55), drum, hole); r = mix(r, mix(0.42, 0.75, ice), hole); m = mix(m, 0.55 * (1.0 - ice), hole); lean *= 1.0 - hole * 0.8; weld *= 1.0 - hole;
	} else {
		float theirs = smoothstep(0.66, 0.80, on.a); float bald = (on.a * (1.0 - theirs) + ragged * 0.22 + weld * 0.05) * peels; float gone = smoothstep(0.24, 0.34, bald); float rim = smoothstep(0.17, 0.24, bald) * (1.0 - gone);
		col = mix(col, other * mix(0.8, 1.15, scuff) * mix(0.85, 1.1, cloud), theirs); col *= 1.0 + rim * 0.16; col = mix(col, under * mix(0.75, 1.25, scuff), gone); r = mix(r, 0.82, gone);
	}
	// Rubbed bright where things have been dragged or pushed.
	float rub = smoothstep(0.38, 0.62, on.r + ragged * 0.5) * rubs; col = mix(col, bare * mix(0.8, 1.2, scuff), rub * 0.85); r = mix(r, 0.42, rub); m = mix(m, 0.75, rub * 0.8);
#endif
	// Scorch and stone dust.
	float soot = smoothstep(0.02, 1.0, on.g * mix(0.8, 1.2, speck)); col = mix(col, vec3(0.022, 0.019, 0.017) + col * 0.10, soot * 0.93); r = mix(r, 0.93, soot * 0.8); m *= 1.0 - soot * 0.8;
	col *= 1.0 - weld * 0.42 * step(0.001, seam);

	vec3 bent = normalize(n + 0.0001 * looks); NORMAL = normalize(NORMAL - t * lean.x - b * lean.y);
	vec3 turned = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz * mat3(MODEL_MATRIX));
	ALBEDO = col; ROUGHNESS = clamp(r, 0.14, 1.0); METALLIC = clamp(m, 0.0, 1.0);

	// What her own lamps throw on her. Dents and welds take their shade from there. Small things take it that the lamps hang above them, as nearly all do.
	float rake = clamp(1.0 + (turned.y - n.y) * 2.6 * (1.0 - abs(n.y)), 0.25, 2.2); vec3 lamp = normalize(n * (0.55 + 0.45 * abs(n.y)) + vec3(0.0, 0.8, 0.0) * (1.0 - abs(n.y)));
#ifndef SMALL
	// Where it grows brighter, there the lamp is. That is on the page too: a metre and a half to each side of here, along her and round her.
	vec2 ux = dFdx(UV); vec2 uy = dFdy(UV); float area = ux.x * uy.y - ux.y * uy.x;
	if (lamps.r > 0.02 && abs(area) > 1e-12) {
		vec2 lx = dFdx(UV2); vec2 ly = dFdy(UV2); vec2 du = (lx * uy.y - ly * ux.y) / area * 1.5; vec2 dv = (ly * ux.x - lx * uy.x) / area * 1.5; float far = max(length(du), length(dv)); float fair = min(1.0, 0.0006 / max(far, 1e-9)); du *= fair; dv *= fair;
		vec4 l = vec4(textureLod(lamplight, UV2 + du, 1.0).r, textureLod(lamplight, UV2 - du, 1.0).r, textureLod(lamplight, UV2 + dv, 1.0).r, textureLod(lamplight, UV2 - dv, 1.0).r); l *= l; float all = l.x + l.y + l.z + l.w + 0.004;
		vec2 to = clamp(vec2(l.x - l.y, l.z - l.w) / all * 3.0, -1.0, 1.0);
		// A plate no wider than that has other plates' light a metre and a half off on the page. The lamps over it hang above it, and that is known.
		if (close > 0.0) to = vec2(0.0, 0.85);
		rake = clamp(1.0 - dot(lean, to) * 2.6, 0.25, 2.4);
		vec3 along = normalize((INV_VIEW_MATRIX * vec4(t * to.x + b * to.y, 0.0)).xyz * mat3(MODEL_MATRIX) + 1e-9); lamp = normalize(n * 0.6 + along * min(length(to), 1.0) * 0.9);
	}
#endif
	vec3 v = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz * mat3(MODEL_MATRIX));
	// In full sun a lamp is hardly to be seen.
	float drowned = 1.0 - 0.93 * smoothstep(0.06, 0.40, dot(n, vec3(-0.74, 0.60, -0.22)) * lamps.a);
	vec3 hers = flood_light * roots(lamps.r) * flood_most * power * rake * drowned + window_light * roots(lamps.g) * window_most * home + red_light * roots(lamps.b) * red_most * red;
	// The rocks and hulls that lie over against her have the sun full on them, and that comes back: it is all that is in her shade.
	float back = pow(clamp(dot(turned, normalize(fill_from)) * 0.5 + 0.5, 0.0, 1.0), 1.5); hers += (fill * back + around) * on.b;
	float gleam = pow(1.0 - clamp(dot(turned, v), 0.0, 1.0), 5.0) * (1.0 - ROUGHNESS); vec3 f0 = mix(vec3(0.04), col, METALLIC);
	// And they shine in it.
	vec3 glare = shine(turned, lamp, v, clamp(ROUGHNESS * 0.85, 0.2, 1.0), f0) * flood_light * roots(lamps.r) * flood_most * power * drowned * PI * 0.8;
	EMISSION = glare + hers * (col * (1.0 - METALLIC * 0.75) + f0 * 0.5 + gleam * 0.4);
	EMISSION += through * max(0.0, -dot(n, vec3(-0.71, 0.58, -0.21))) * mix(0.75, 1.1, cloud);
	AO = 1.0;
}

void light() {
	float a = ATTENUATION * (LIGHT_IS_DIRECTIONAL ? sunny * sun_held : 1.0);
	DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * a * LIGHT_COLOR / PI;
	SPECULAR_LIGHT += shine(NORMAL, LIGHT, VIEW, ROUGHNESS, mix(vec3(0.04), ALBEDO, METALLIC)) * a * LIGHT_COLOR * SPECULAR_AMOUNT;
}
