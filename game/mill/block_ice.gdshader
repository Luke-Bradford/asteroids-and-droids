shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, diffuse_burley, specular_disabled;
// The ice that fills the Kettle's long way, as great clear blocks of it are found: dark, and bluer the more of it there is; every edge that was
// cut catches a lamp in a line; white only for a hand along the steel, in its breaks, and where the last of it froze round its own air.
// Which blocks are left is known here too, so the eye's line is walked through them, bent at every face as light is, and what is behind is
// fetched from where that comes out.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depths : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler3D lumps : filter_linear_mipmap, repeat_enable;
// One dot to each block that is left.
uniform sampler3D left : filter_nearest, repeat_disable;
// Where the sill of her hatch is, from which the way is measured.
uniform vec3 sill = vec3(0.0);
// What a metre of it takes out of the light. Ice keeps the red.
uniform vec3 drinks = vec3(0.30, 0.155, 0.115);
// The lamp frozen in, in the world, and how bright; and the one that is carried, which shines the way it is looked.
uniform vec4 lamp = vec4(0.0);
uniform vec3 lamp_hue : source_color = vec3(1.0, 0.72, 0.42);
uniform vec4 torch = vec4(0.0);
// Blocks that somebody is at: where the middle of each is, and how far through the work is. It goes white along the breaks first.
uniform vec4 worked[4];
// Where it has parted inside and not let go: the middle of each break, and how big; and which way it lies.
uniform vec4 breaks[8];
uniform vec3 lies[8];

const float BLOCK = 0.6;
const float THICKER = 1.31;
// The way itself: from the middle of it to a side, how high, how round it is at the top; its axis along z; and where the blocks begin and how many.
const vec3 BORE = vec3(1.31, 2.50, 0.50);
const float AXIS = -16.575;
const vec3 FIRST = vec3(14.1, 0.0, -17.775);
const ivec3 MANY = ivec3(13, 4, 4);
// What runs along her: across from the axis, up, and how thick.
const vec3 LINES[6] = {vec3(-0.30, 2.19, 0.105), vec3(0.00, 2.24, 0.030), vec3(0.13, 2.25, 0.024), vec3(0.45, 2.27, 0.12), vec3(-1.03, 1.06, 0.023), vec3(1.03, 1.06, 0.023)};
// A turn that lies along nothing, so that small lumps laid by it are not seen to come again.
const mat3 TURNED = mat3(vec3(0.36, 0.48, -0.80), vec3(-0.80, 0.60, 0.00), vec3(0.48, 0.64, 0.60));
const vec3 COLD = vec3(0.80, 0.93, 1.0);

varying vec3 world;
varying vec3 world_n;
varying flat vec3 mine;

float lump(vec3 p) { return texture(lumps, p * 0.31).r * 0.65 + texture(lumps, p * 1.13).r * 0.35; }
vec3 rough(vec3 p) { return vec3(texture(lumps, p).r, texture(lumps, p + vec3(0.31, 0.57, 0.13)).r, texture(lumps, p + vec3(0.71, 0.19, 0.43)).r) - 0.5; }

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; world_n = normalize(mat3(MODEL_MATRIX) * NORMAL); mine = round(COLOR.rgb * 255.0);
}

// How far a place is from the steel round it: less than nothing is in the steel. Across from the axis, and up.
float steel(vec2 q) {
	q.x = abs(q.x); vec2 c = q - BORE.xy + BORE.z; float d = c.x > 0.0 && c.y > 0.0 ? BORE.z - length(c) : min(BORE.x - q.x, BORE.y - q.y); return min(d, q.y);
}
bool is_left(ivec3 c) { return c.x >= 0 && c.x < MANY.x && texelFetch(left, ivec3(c.x, clamp(c.y, 0, 3), clamp(c.z, 0, 3)), 0).r > 0.5; }
// How far to the steel from here, that way.
float to_steel(vec3 p, vec3 d) {
	float z = ((d.z > 0.0 ? BORE.x : -BORE.x) - (p.z - AXIS)) / (abs(d.z) < 0.0001 ? 0.0001 : d.z); float y = ((d.y > 0.0 ? BORE.y : 0.0) - p.y) / (abs(d.y) < 0.0001 ? 0.0001 : d.y); return clamp(min(z, y), 0.0, 16.0);
}
// Where a place is in the picture; z is how deep it lies, and less than nothing when it is behind the eye.
vec3 pictured(vec3 p, mat4 sees) { vec4 q = sees * vec4(p + sill, 1.0); return vec3(q.xy / max(0.001, q.w) * 0.5 + 0.5, q.w); }
// How far inside the rim of the picture that is.
float inside(vec3 q) { vec2 e = min(q.xy, 1.0 - q.xy); return q.z > 0.0 ? min(e.x, e.y) : -1.0; }

// What one lamp in the ice throws along a line of sight into the eye, from o along d for so far.
float haze(vec3 o, vec3 d, float far, vec3 at) {
	vec3 to = at - o; float along = dot(to, d); float off = max(0.14, length(to - d * along)); return (atan((far - along) / off) + atan(along / off)) / off;
}

void fragment() {
	vec3 p = world - sill; vec3 eye = CAMERA_POSITION_WORLD; vec3 look = normalize(world - eye); float here = distance(world, eye); vec3 ahead = -INV_VIEW_MATRIX[2].xyz;
	vec3 n0 = normalize(world_n);
	// It melted and froze again as it was cut, so no face of it is flat: long waves, and small ones on them.
	vec3 waves = rough(p * 0.75) * 0.30 + rough(p * 2.3) * 0.10; vec3 n = normalize(n0 + waves); vec3 smooth_n = normalize(n0 + waves * 0.20);
	float lit = torch.w * smoothstep(0.70, 0.96, dot(look, ahead)); float falls = lit / (1.0 + here * here * 0.10);

	// How much it bends the light. Less where the eye is right at it and towards the rim of the picture, past which nothing is known; less beside a pipe,
	// so that it goes on into the ice as it came; and less before whoever is in there, who stays in one piece.
	vec2 at = vec2(p.z - AXIS, p.y); float beside = 9.0; for (int k = 0; k < 6; k++) { beside = min(beside, length(at - LINES[k].xy) - LINES[k].z); }
	vec2 to_him = lamp.xz - eye.xz; vec2 level = normalize(look.xz + vec2(0.00001)); float by_him = lamp.w > 0.0 && dot(to_him, level) > 0.0 ? smoothstep(1.15, 0.60, length(to_him - level * dot(to_him, level))) : 0.0;
	float dense = 1.0 + (THICKER - 1.0) * smoothstep(0.03, 0.20, beside) * smoothstep(0.0, 0.20, inside(vec3(SCREEN_UV, 1.0))) * mix(0.25, 1.0, smoothstep(0.5, 1.9, here)) * mix(1.0, 0.30, by_him);

	// The line of sight, through what is left of it, block by block: each stretch between two bends is kept, with what was lost by then.
	mat4 sees = PROJECTION_MATRIX * VIEW_MATRIX; float depth0 = here * dot(look, ahead); vec3 dd = refract(look, smooth_n, 1.0 / dense); vec3 d = dd; vec3 lo = FIRST + mine * BLOCK; vec3 x = clamp(p, lo + 0.002, lo + BLOCK - 0.002);
	vec3 from[5]; vec3 goes[5]; vec4 then[5]; vec3 shone[5]; int legs = 1; float ice = distance(p, x); from[0] = x; goes[0] = d; then[0] = vec4(0.0, ice, 1.0, 1.0); shone[0] = vec3(0.0);
	ivec3 c = ivec3(mine); bool in_ = true; float gone = 0.0; float far = to_steel(p, d); float keeps = 1.0; vec3 shine = vec3(0.0); bool turned = false;
	for (int k = 0; k < 18; k++) {
		vec3 way = mix(vec3(0.00002), d, step(vec3(0.00002), abs(d))); vec3 next = (FIRST + (vec3(c) + step(vec3(0.0), way)) * BLOCK - x) / way; float s = max(0.0, min(next.x, min(next.y, next.z)));
		if (gone + s >= far) { gone = far; break; }
		x += d * s; gone += s; ice += in_ ? s : 0.0; int a = next.x <= next.y && next.x <= next.z ? 0 : next.y <= next.z ? 1 : 2; ivec3 to = c; to[a] += way[a] > 0.0 ? 1 : -1;
		if (to.y < 0 || to.y > 3 || to.z < 0 || to.z > 3) { gone += min(far - gone, to_steel(x, d)); break; }
		bool on = is_left(to); if (on == in_) { c = to; continue; }
		if (legs == 5) { break; }
		vec3 m = vec3(0.0); m[a] = way[a] > 0.0 ? -1.0 : 1.0; m = normalize(m + (rough(x * 1.3) * 0.05 + rough(x * 5.0) * 0.03) * (1.0 - 0.7 * by_him)); float slant = abs(dot(d, m)); vec3 out_ = refract(d, m, in_ ? dense : 1.0 / dense);
		float lost = 0.02 + 0.98 * pow(1.0 - (in_ ? sqrt(max(0.0, 1.0 - dense * dense * (1.0 - slant * slant))) : slant), 5.0);
		// Seen from inside at such a slant a face is a mirror.
		if (dot(out_, out_) < 0.5) { d = reflect(d, m); keeps *= 0.92; turned = true; }
		else { shine += keeps * COLD * falls * (pow(slant, 5000.0) * 3.0 + lost * 0.10) * exp(-drinks * ice * 2.0); keeps *= 1.0 - lost; d = normalize(out_); in_ = on; c = to; }
		far = gone + to_steel(x, d); from[legs] = x; goes[legs] = d; then[legs] = vec4(gone, ice, in_ ? 1.0 : 0.0, keeps); shone[legs] = shine; legs++;
	}
	// Then along the same bent line for the first solid thing on it: in strides, and closing in, so that it is found in one place and seen once.
	float t0 = 0.0; float t1 = gone; float hit = gone; bool found = false; int leg = 0; vec3 q; vec4 v;
	for (int k = 1; k <= 17; k++) {
		float t = found ? (t0 + t1) * 0.5 : gone * pow(float(k) / 12.0, 1.3); if (!found && k > 12) { break; }
		leg = 0; for (int j = 1; j < legs; j++) { if (then[j].x <= t) { leg = j; } }
		q = pictured(from[leg] + goes[leg] * (t - then[leg].x), sees); bool solid = false;
		if (inside(q) > 0.0) { v = INV_PROJECTION_MATRIX * vec4(q.xy * 2.0 - 1.0, texture(depths, q.xy).r, 1.0); float deep = -v.z / v.w; solid = deep > depth0 + 0.02 && deep < q.z - 0.01 && (found || q.z - deep < 0.35 + t - t0); }
		if (found) { if (solid) { t1 = t; } else { t0 = t; } if (t1 - t0 < 0.004) { break; } } else if (solid) { found = true; t1 = t; } else { t0 = t; }
	}
	if (found) { hit = t1; }
	leg = 0; for (int j = 1; j < legs; j++) { if (then[j].x <= hit) { leg = j; } }
	x = from[leg] + goes[leg] * (hit - then[leg].x); ice = then[leg].y + then[leg].z * (hit - then[leg].x); keeps = then[leg].w; shine = shone[leg];
	// What lies past the rim of the picture is not known. There it is plain pale ice, that has gone dull.
	q = pictured(x, sees); float dull = smoothstep(0.0, 1.0, smoothstep(0.02, -0.05, inside(q)) * 1.7 - 0.7 * texture(lumps, p * 1.9).r); vec2 to = clamp(q.xy, 0.002, 0.998);
	// What stands before the ice is not seen through it.
	v = INV_PROJECTION_MATRIX * vec4(to * 2.0 - 1.0, texture(depths, to).r, 1.0); if (-v.z / v.w < depth0 - 0.03) { to = SCREEN_UV; }
	vec3 behind = mix(textureLod(screen, to, min(1.4, ice * 0.22) + (turned ? 1.6 : 0.0)).rgb, textureLod(screen, mix(to, vec2(0.5), 0.25), 6.0).rgb * 0.8, dull) * keeps * exp(-drinks * ice);

	// Whoever is frozen in there is kept in sight.
	vec3 him = lamp.xyz - vec3(0.0, 0.25, 0.0) - eye; float clear = lamp.w > 0.0 ? smoothstep(0.45, 1.0, length(him - look * dot(him, look))) : 1.0;
	// White with air: a hand along the steel, and it ends as sharply as the cold did.
	float off = steel(at); float round_ = atan(p.y - 1.2, p.z - AXIS) * 1.3; float slow = lump(vec3(p.x, round_ * 0.9, 0.4) * 1.1); float pins = texture(lumps, p.zxy * 9.3).r * 0.5 + texture(lumps, p.yzx * 23.0).r * 0.5; pins = smoothstep(0.32, 0.68, pins);
	float tufts = texture(lumps, vec3(p.x * 1.6, round_ * 1.7, off * 0.9)).r; float under = smoothstep(0.02, 0.50, p.y); float reach = (0.030 + 0.17 * smoothstep(0.30, 0.70, slow * 0.7 + tufts * 0.3)) * mix(0.16, 1.0, under); float white = smoothstep(reach * 1.35 + 0.01, reach * 0.65, off + (pins - 0.5) * 0.05 * under) * mix(0.55, 0.50 + 0.45 * tufts, under);
	for (int k = 0; k < 6; k++) { float r = length(at - LINES[k].xy) - LINES[k].z; white = max(white, smoothstep(0.050, 0.015, r + (pins - 0.5) * 0.03 - 0.03 * (slow - 0.5)) * (0.55 + 0.40 * pins) * smoothstep(0.45, 0.75, abs(n0.x))); }
	// Smears of rime on the face, where a breath of vapour met it.
	float smear = smoothstep(0.50, 0.85, texture(lumps, p * 2.1 + waves * 0.5).r) * smoothstep(0.55, 0.80, lump(p * 0.6 + 0.7)); white = max(white, smear * (0.03 + 0.20 * pins) * clear * smoothstep(0.4, 1.8, here));
	// The hot edge left a skin on every face it cut, thin, and in waves.
	white = max(white, (abs(n0.x) > 0.7 && mine.x == 0.0 ? 0.0 : 1.0) * (0.020 + 0.050 * smoothstep(0.35, 0.85, texture(lumps, TURNED * p * 3.7).r * 0.55 + texture(lumps, TURNED * p * 15.0).r * 0.45) * smoothstep(0.2, 1.8, here) * (0.4 + 0.6 * texture(lumps, p * 0.95 + 0.2).r)) * mix(0.15, 1.0, clear) + (abs(n0.z) > 0.7 ? 0.045 * smoothstep(1.6, 0.6, here) : 0.0));

	// Inside: a pale core along the middle of the roof, where the last of it froze, and breaks that show as faces when a lamp stands right for them.
	vec3 glow = shine * mix(0.15, 1.0, clear); float cloud = 0.0; float core = 0.0; float scars = 0.0; float straight = min(hit, 7.0);
	{
		vec2 a = vec2(p.z - AXIS - 0.12, p.y - 1.74); vec2 g = vec2(dd.z, dd.y); float gg = max(0.0004, dot(g, g)); float mid = -dot(a, g) / gg; float half_ = 0.25 - (dot(a, a) - mid * mid * gg);
		if (half_ > 0.0) {
			half_ = sqrt(half_ / gg); t0 = clamp(mid - half_, 0.0, straight); t1 = clamp(mid + half_, 0.0, straight); float each = (t1 - t0) / 7.0; vec3 m = TURNED * (p + dd * clamp(mid, t0, min(t1, t0 + 0.8))); core = texture(lumps, m * 5.1).r * 0.5 + texture(lumps, m * 14.0).r * 0.5; core = smoothstep(0.30, 0.70, core);
			for (int k = 0; k < 7; k++) { vec3 i = p + dd * (t0 + each * (float(k) + 0.5)); if (!is_left(ivec3(floor((i - FIRST) / BLOCK)))) { continue; }
				vec2 r = vec2(i.z - AXIS - 0.12, i.y - 1.74); cloud += each * smoothstep(0.40, 0.04, length(r * vec2(1.3, 1.0)) + (texture(lumps, i * vec3(0.10, 0.9, 0.9)).r - 0.5) * 0.5) * (0.35 + 1.3 * smoothstep(0.25, 0.75, texture(lumps, i * vec3(0.16, 2.4, 2.4) + 0.3).r)) * 0.65 * exp(-drinks.g * distance(p, i)); }
		}
	}
	cloud = (1.0 - exp(-cloud)) * (0.62 + 0.30 * core);
	for (int k = 0; k < 8; k++) {
		vec3 l = lies[k]; float slant = dot(dd, l); if (abs(slant) < 0.05) { continue; }
		// Where it comes out at a face it is a thin white line, that goes on round the corner.
		float bow = (lump(p * 0.9 + float(k) * 0.37) - 0.5) * 0.30; vec3 arm = p - breaks[k].xyz; float edge = length(arm) / breaks[k].w + (lump(p * 0.8 + float(k) * 0.31) - 0.5) * 1.0; float lean = length(l - n0 * dot(l, n0));
		scars = max(scars, smoothstep(max(0.0035, here * 0.0011), 0.0, abs(dot(arm, l) - bow) / max(0.2, lean)) * smoothstep(1.0, 0.75, edge) * smoothstep(0.30, 0.62, texture(lumps, p * 3.7).r));
		float t = dot(breaks[k].xyz - p, l) / slant; vec3 i = p + dd * t; t += (lump(i * 0.9 + float(k) * 0.37) - 0.5) * 0.30 / (sign(slant) * max(0.35, abs(slant))); if (t <= 0.0 || t >= straight) { continue; } i = p + dd * t; if (!is_left(ivec3(floor((i - FIRST) / BLOCK)))) { continue; }
		arm = i - breaks[k].xyz; edge = length(arm) / breaks[k].w + (lump(i * 0.8 + float(k) * 0.31) - 0.5) * 1.0; float is = smoothstep(1.0, 0.55, edge) * smoothstep(0.0, 0.3, straight - t) * smoothstep(0.5, 1.4, here + t); if (is <= 0.0) { continue; }
		vec3 m = normalize(l + rough(i * 0.45) * 0.45 + rough(i * 1.9) * 0.16 + rough(i * 6.3) * 0.10); float r = here + t; float veil = smoothstep(0.40, 0.85, texture(lumps, TURNED * i * 1.5 + float(k) * 0.3).r) * (0.6 + 0.8 * texture(lumps, TURNED * i * 9.0).r);
		glow += is * COLD * lit * pow(abs(dot(dd, m)), 900.0) * 0.40 / (1.0 + r * r * 0.10); cloud = max(cloud, is * (0.08 * veil * smoothstep(0.35, 0.65, texture(lumps, TURNED * i * 5.3).r) + 0.04 * pow(1.0 - abs(slant), 3.0)) * exp(-t * 0.25));
	}
	white = max(white, scars * 0.75);
	white = max(white, dull * (0.26 + 0.06 * pins));
	// Where a cutter is at it.
	float broken = 0.0;
	for (int k = 0; k < 4; k++) {
		if (worked[k].w <= 0.0) { continue; }
		vec3 o = abs(world - worked[k].xyz); float edge = BLOCK * 0.5 - max(o.x, max(o.y, o.z)) + (texture(lumps, world * 3.1).r - 0.5) * 0.09; float two = BLOCK * 0.5 - (o.x + o.y + o.z - max(o.x, max(o.y, o.z)) - min(o.x, min(o.y, o.z)));
		broken = max(broken, smoothstep(-0.03, 0.02, edge) * (smoothstep(0.02 + 0.30 * worked[k].w, 0.0, abs(two) + 0.10 * texture(lumps, world * 7.0).r) * 0.75 * smoothstep(0.0, 0.25, worked[k].w) + 0.25 * worked[k].w));
	}
	white = max(white, clamp(broken, 0.0, 0.9));

	// Its edges. Each was cut square and has run a little round, and a lamp lies along it in a line that breaks where it was chipped.
	float edge = min(UV.x, UV.y); float wide = max(0.0045, here * 0.0013); float chip = texture(lumps, p * 1.7).r; float line = exp(-pow((edge - 0.006 - 0.012 * (chip - 0.5)) / wide, 2.0)) * (0.04 + 0.9 * smoothstep(0.42, 0.66, texture(lumps, p * 2.6 + 0.4).r) + 4.0 * smoothstep(0.66, 0.80, texture(lumps, p * 4.3 + 0.1).r)); white = max(white, smoothstep(0.030, 0.0, edge + (chip - 0.35) * 0.09) * 0.55 * smoothstep(0.42, 0.62, chip + 0.15 * pins));
	// And the lamp in its face, in broken pieces; but never across whoever is in there.
	float mirror = max(0.0, dot(n, -look)); float spark = pow(max(0.0, dot(normalize(n + rough(p * 6.1) * 0.20 + rough(p * 15.0) * 0.12), -look)), 3500.0) * 4.0 + pow(mirror, 90.0) * 0.05;
	vec3 aside = lamp.xyz - world; float near_ = length(aside); float ember = pow(max(0.0, dot(reflect(look, n), aside / near_)), 90.0) * lamp.w / (1.0 + near_ * near_);
	// What a face gives back of the passage itself: near nothing seen square on, all of it seen along.
	float gives = 0.018 + 0.98 * pow(1.0 - clamp(dot(n, -look), 0.0, 1.0), 5.0); vec3 back = reflect(look, smooth_n); vec3 r = pictured(p + n0 * 0.03 + back * to_steel(p, back), sees); float has = smoothstep(0.0, 0.08, inside(r));
	vec2 r2 = clamp(r.xy, 0.002, 0.998); vec3 given = mix(textureLod(screen, mix(r2, vec2(0.5), 0.12), 6.0).rgb * 0.6, textureLod(screen, r2, 1.5).rgb, has);

	// The body of it, lit from in front and by the lamp in there.
	vec3 body = COLD * vec3(0.55, 0.82, 1.0) * falls * 0.075 * (1.0 - exp(-ice * 0.9)) + lamp_hue * lamp.w * 0.024 * haze(world, look, min(ice, straight), lamp.xyz) * exp(-drinks * near_ * 0.8);
	vec3 pale = COLD * falls * 0.42 + lamp_hue * lamp.w * 0.10 / (0.5 + near_ * near_);
	vec3 seen = mix(behind + body, pale, cloud); seen = mix(seen, given, gives);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); ALBEDO = vec3(0.62, 0.66, 0.69) * white * mix(0.85, 0.45 + 0.55 * pins, smoothstep(0.12, 0.40, white)); ROUGHNESS = 0.6; SPECULAR = 0.0; METALLIC = 0.0;
	EMISSION = seen * (1.0 - white) + glow * (1.0 - white) + COLD * falls * (line * 1.1 + spark * clear * (1.0 - white * 0.7)) + lamp_hue * ember * 0.6; ALPHA = 1.0;
}
