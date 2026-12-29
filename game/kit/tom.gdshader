shader_type spatial;
render_mode ambient_light_disabled;
#include "res://kit/tom.gdshaderinc"
uniform sampler2D scan : repeat_enable, filter_linear_mipmap_anisotropic; uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic; uniform sampler2D grime : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 under : source_color = vec3(0.40, 0.39, 0.36);   // primer, and that is grey here: nothing rusts where there is no air
uniform vec2 plate = vec2(9.0, 2.4);        // how long a plate is and how wide a strake. 0: it has none
uniform float seam = 0.05; uniform vec2 cell = vec2(0.75, 2.4); uniform float frames = 0.22; uniform float bow = 0.045; uniform float tilt = 0.06; uniform float uneven = 0.7;
uniform float dark = 0.42;                    // of a seam
uniform float mapped = 1.0;                  // 0: only the great plain shapes shade it, and not what stands about on them: drums and vents on the roof threw scallops on the wings
uniform float ribs = 0.0; uniform float blotch = 0.08; uniform float peels = 0.0; uniform float metres = 3.4;
uniform float pits = 0.0;                    // grit has come through it, or stopped in it
uniform float scoured = 0.0;                // 1: heat has been at it, and what it left is bare and of many shades

float line(float off, float wide, float px) { float w = max(wide, px * 1.2); return (1.0 - smoothstep(w * 0.25, w, off)) * wide / w; }

void vertex() { spot = VERTEX; looks = NORMAL; }
void fragment() {
	vec2 px = fwidth(UV); vec3 n = normalize(looks) * (FRONT_FACING ? 1.0 : -1.0); float part = COLOR.r; float open = COLOR.b; sunny = sun_at(spot, n);
	vec3 dx = dFdx(VERTEX); vec3 dy = dFdy(VERTEX); vec3 px2 = cross(dy, NORMAL); vec3 px1 = cross(NORMAL, dx); vec3 t = px2 * dFdx(UV.x) + px1 * dFdy(UV.x); vec3 b = px2 * dFdx(UV.y) + px1 * dFdy(UV.y);
	float most = inversesqrt(max(dot(t, t), dot(b, b)) + 1e-20); t *= most; b *= most;
	float wide = max(px.x, px.y); vec2 lean = vec2(0.0); float weld = 0.0; float id = part; float tone = (part - 0.5) * 0.14 * uneven;
	if (plate.x > 0.0) {
		float row = floor(UV.y / plate.y + part * 5.0); float along = UV.x / plate.x + hash(vec2(row, part * 17.0)); float butt = floor(along); id = hash(vec2(row + part * 31.0, butt));
		vec2 f = vec2(fract(along), fract(UV.y / plate.y + part * 5.0)); vec2 off = min(f, 1.0 - f) * plate; vec2 which = sign(f - 0.5);
		float a = line(off.x, seam, px.x); float c = line(off.y, seam, px.y); weld = max(a, c); lean += which * vec2(a * step(0.012, off.x), c * step(0.012, off.y)) * 0.55 * smoothstep(0.10, 0.02, wide);
		tone += ((id - 0.5) * 0.18 + (step(0.93, id) * 0.16 - step(id, 0.05) * 0.16)) * uneven;
		lean += ((vec2(hash(vec2(id, 3.1)), hash(vec2(id, 7.7))) - 0.5) * vec2(1.0, 1.6) + (f - 0.5) * vec2(0.5, 1.3) * smoothstep(0.30, 0.08, wide / plate.y)) * tilt;
		vec2 w = UV / cell; float deep = hash(floor(w) + part * 7.0); deep = 0.15 + 2.2 * deep * deep * deep; float seen = smoothstep(0.32, 0.06, wide / cell.x);
		lean += vec2(sin(fract(w.x) * TAU) * smoothstep(0.0, 0.25, 0.5 - abs(fract(w.y) - 0.5)), sin(fract(w.y) * TAU) * 0.35 * (0.5 - 0.5 * cos(fract(w.x) * TAU))) * bow * deep * seen;
		float from = abs(fract(w.x + 0.5) - 0.5) * cell.x; weld = max(weld, line(from, 0.06, px.x) * frames * (0.5 + hash(floor(w + vec2(0.5, 0.0)) + part)));
	}
	if (ribs > 0.0) { float u = fract(UV.y / ribs); float near = smoothstep(0.55, 0.15, px.y / ribs); lean.y += sin(u * TAU) * 0.20 * near; weld = max(weld, (1.0 - smoothstep(0.0, 0.16, min(u, 1.0 - u))) * 0.45 * near + (1.0 - near) * 0.07); }

	vec2 at = UV / metres + part * 5.3; vec3 s1 = texture(scan, at).rgb; vec3 s2 = texture(scan, at.yx * 0.37 + 0.31).rgb; float scuff = clamp((s1.r * 0.6 + s2.r * 0.4 - 0.5) * 1.5 + 0.5, 0.0, 1.0); scuff = mix(0.5, scuff, smoothstep(0.30, 0.06, wide)); float rough = s1.g * 0.6 + s2.g * 0.4;
	vec3 fine = texture(nor, at).xyz * 2.0 - 1.0; lean += fine.xy * 0.05 * smoothstep(0.08, 0.01, wide);
	float cloud = texture(grime, UV * vec2(0.013, 0.021) + part).r; float speck = texture(grime, UV * vec2(0.19, 0.27) + part * 3.0).r;
	vec3 col = paint * (1.0 + tone) * mix(1.0 - blotch, 1.0 + blotch * 0.8, scuff) * mix(0.95, 1.05, cloud); float r = clamp(1.0 - gloss + (id - 0.5) * tilt * 2.4 + (rough - 0.5) * 0.28 + (0.5 - scuff) * 0.10 + (cloud - 0.5) * 0.14, 0.12, 1.0); float m = metal;
	// Heat plate goes straw, brown and blue as it is cooked, plate by plate, and each a little otherwise.
	if (scoured > 0.0) { float hot = clamp(id * 0.6 + cloud * 0.5 + smoothstep(-118.0, -127.0, spot.y) * 0.3 - 0.15, 0.0, 1.0); vec3 cooked = mix(vec3(1.08, 1.02, 0.93), mix(vec3(0.94, 0.84, 0.74), vec3(0.82, 0.80, 0.80), smoothstep(0.55, 0.85, hot)), smoothstep(0.25, 0.60, hot)); col *= mix(vec3(1.0), cooked, scoured); }
	// The sun goes over all of it, turn after turn, so it is bleached all round alike. Paint lifts off in the lee of the welds and where it was knocked.
	float ragged = (speck - 0.5) * 0.75 + (scuff - 0.5) * 0.55; float bald = peels * (0.15 + ragged * 0.36 + weld * 0.06 + (cloud - 0.5) * 0.34); float gone = smoothstep(0.24, 0.32, bald); float rim = smoothstep(0.17, 0.24, bald) * (1.0 - gone);
	col *= 1.0 + rim * 0.14; col = mix(col, under * mix(0.75, 1.25, scuff), gone); r = mix(r, 0.82, gone);
	if (pits > 0.0) {
		vec2 g = UV / 0.55; vec2 c = floor(g); float h = hash(c + part * 91.0); vec2 q = (fract(g) - 0.3 - 0.4 * vec2(hash(c + 3.7), hash(c + 9.1))) * 0.55; float wide_ = 0.012 + 0.05 * h * h * h; float w = max(wide_, wide * 1.2);
		float pit = step(0.80, hash(c.yx + part * 37.0)) * (1.0 - smoothstep(w * 0.6, w, length(q))) * wide_ * wide_ / (w * w); col = mix(col, vec3(0.05, 0.047, 0.043), pit * pits); r = mix(r, 0.9, pit);
		float old = smoothstep(0.35, 0.75, texture(grime, UV * vec2(0.07, 0.10) + part * 11.0).r * 0.6 + part * 0.5); col *= mix(vec3(1.0), vec3(0.80, 0.735, 0.60), old * 0.55 * pits); }
	float soot = smoothstep(0.02, 1.0, COLOR.g * mix(0.75, 1.25, speck)); col = mix(col, vec3(0.022, 0.019, 0.017) + col * 0.10, soot * 0.92); r = mix(r, 0.93, soot * 0.8); m *= 1.0 - soot * 0.8;
	col *= 1.0 - weld * dark; col *= mix(0.50, 1.0, smoothstep(0.08, 0.72, open));

	NORMAL = normalize(NORMAL - t * lean.x - b * lean.y); vec3 turned = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz * mat3(MODEL_MATRIX));
	ALBEDO = col; ROUGHNESS = clamp(r, 0.14, 1.0); METALLIC = clamp(m, 0.0, 1.0);
	vec3 v = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz * mat3(MODEL_MATRIX)); vec3 lamp = normalize(lamp_at - spot); float rake = clamp(dot(turned, lamp) / max(dot(n, lamp), 0.12), 0.2, 2.2);
	vec3 hers = shade_at(turned, open) + lamp_light * COLOR.a * COLOR.a * lamp_most * rake;
	vec3 f0 = mix(vec3(0.04), col, METALLIC); float gleam = pow(1.0 - clamp(dot(turned, v), 0.0, 1.0), 5.0) * (1.0 - ROUGHNESS);
	EMISSION = hers * (col * (1.0 - METALLIC * 0.75) + f0 * 0.5 + gleam * 0.4) + shine(turned, lamp, v, clamp(ROUGHNESS * 0.85, 0.2, 1.0), f0) * lamp_light * COLOR.a * COLOR.a * lamp_most * 2.5; AO = 1.0;
}
void light() {
	float a = LIGHT_IS_DIRECTIONAL ? mix(1.0, ATTENUATION, mapped) * sunny * sun_held : ATTENUATION; DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * a * LIGHT_COLOR / PI; SPECULAR_LIGHT += shine(NORMAL, LIGHT, VIEW, ROUGHNESS, mix(vec3(0.04), ALBEDO, METALLIC)) * a * LIGHT_COLOR * SPECULAR_AMOUNT;
}
