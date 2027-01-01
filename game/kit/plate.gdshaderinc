// Satin paint over steel, laid on by position so a part of any size fits. The model says where
// paint would really go: COLOR.r is how open a spot is to the room, COLOR.g how far it stands
// out as an edge, COLOR.b a number for each separate part. Rust is a scan of rust, not noise.
#include "res://kit/air.gdshaderinc"
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D rusted : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grime : repeat_enable, filter_linear_mipmap;
uniform vec3 paint : source_color = vec3(0.6);
uniform float metres = 2.0;
uniform float gloss = 0.5;
uniform float metal = 0.0;
uniform float bump = 0.6;
uniform float chips = 0.35;    // below -0.5: not paint at all, never chips or rusts
uniform float worn = 0.0;
uniform float dirt = 0.6;
uniform float aired = 1.0;    // 0: never had air to rust in, so what shows under the paint is primer
uniform float filth = 0.0;     // ore dust: thick on ledges, caked round the foot of things
uniform float frost = 0.0;     // sprayed with coolant: white in patches, most of it at edges
uniform float rime = 0.0;      // how far ice has grown out of the air on something very cold, from the two places it is coldest
uniform vec3 rime_from = vec3(0.0); uniform vec3 rime_too = vec3(0.0); uniform float rime_reach = 1.5;
uniform bool in_world = true;
instance uniform float which = 0.0; // for what moves: which of its kind it is
#ifdef STRIP
// Taken apart: how much of it has gone. Whole parts loosen one after another, eaten from their edges, hot where they part.
uniform float gone = 0.0;
uniform float heat = 1.0;                    // and how hot: what is done in the reclaim's own light is 1
uniform vec2 layers = vec2(0.0);             // or from the top down, as the printer makes it from the bottom up: where it stands, and how high it is
#endif
#ifdef OUTSIDE
// Out along the ship, what is not lit by a lamp is lit by the planet's face, as the rest of her is.
#include "res://kit/harrow_near.gdshaderinc"
uniform float here = 1.0;    // how much of it has taken the place of what is seen from afar
#endif
#ifdef OUTSIDE
#define SOOT vec3(0.27, 0.265, 0.26)    // stone dust, and no rust in it
#else
#define SOOT vec3(0.30, 0.25, 0.21)
#endif
varying vec3 pos; varying vec3 nrm; varying vec3 made; varying float mirrored;
void vertex() {
	pos = in_world ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX;
	nrm = in_world ? normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz) : NORMAL;
	mirrored = sign(determinant(mat3(MODEL_MATRIX))); made = COLOR.rgb;
	// Two copies of one piece are not cut from the same place. What moves must not shimmer as it goes.
	made.b = fract(made.b + which); if (in_world) made.b = fract(made.b + sin(dot(MODEL_MATRIX[3].xyz, vec3(12.99, 78.23, 37.72))) * 43.7);
}
vec2 shift(float k) { return fract(sin(vec2(k * 127.1 + 3.7, k * 311.7 + 9.2)) * 43758.5453); }
struct Skin { vec3 scan; vec3 a; vec3 rs; vec2 b; float broad; float fine; float grit; };
// The surface seen square on from one side. A picture laid edge to edge shows where it repeats, so
// two copies are laid at random shifts and a slow noise wanders between them; and every separate
// part is cut from its own place, one way up or the other.
Skin plane(vec2 at, vec2 dx, vec2 dy, float part) {
	Skin k; float turn = part > 0.5 ? -1.0 : 1.0; vec2 own = shift(floor(part * 211.0) + 1.0);
	float slow = textureGrad(grime, at * 0.031 + 0.37, dx * 0.031, dy * 0.031).r; float n = slow * 9.0 + part * 5.0; float f = fract(n);
	vec2 g = turn / metres * vec2(1.0); vec2 u = at * g + own; vec2 ux = dx * g; vec2 uy = dy * g; vec2 one = u + shift(floor(n)); vec2 two = u + shift(floor(n) + 1.0);
	vec3 da = textureGrad(diff, one, ux, uy).rgb; vec3 db = textureGrad(diff, two, ux, uy).rgb; float mixed = smoothstep(0.25, 0.75, f - 0.25 * dot(da - db, vec3(1.0)));
	k.scan = mix(da, db, mixed); bool second = mixed > 0.5; vec2 best = second ? two : one;
	k.a = mixed < 0.02 || mixed > 0.98 ? textureGrad(arm, best, ux, uy).rgb : mix(textureGrad(arm, one, ux, uy).rgb, textureGrad(arm, two, ux, uy).rgb, mixed);
	k.b = (mixed < 0.02 || mixed > 0.98 ? textureGrad(nor, best, ux, uy).xy : mix(textureGrad(nor, one, ux, uy).xy, textureGrad(nor, two, ux, uy).xy, mixed)) * 2.0 - 1.0; k.b *= turn;
	k.rs = chips > -0.5 ? textureGrad(rusted, at * 0.85 + own * 3.0, dx * 0.85, dy * 0.85).rgb : vec3(0.0);
	k.broad = clamp((mix(textureGrad(grime, at * 0.07, dx * 0.07, dy * 0.07).r, slow, 0.4) - 0.5) * 1.35 + 0.5, 0.0, 1.0);
	vec2 v = at * mat2(vec2(0.921, 0.389), vec2(-0.389, 0.921)); vec2 vx = dx * mat2(vec2(0.921, 0.389), vec2(-0.389, 0.921)); vec2 vy = dy * mat2(vec2(0.921, 0.389), vec2(-0.389, 0.921));
	k.fine = textureGrad(grime, v * 1.07 + own, vx * 1.07, vy * 1.07).r; k.grit = textureGrad(grime, at * 4.3 + own.yx, dx * 4.3, dy * 4.3).r; return k;
}
void fragment() {
#ifdef OUTSIDE
	if (by_points(FRAGCOORD.xy) >= here) discard;
#endif
	vec3 n = normalize(nrm) * (FRONT_FACING ? mirrored : -mirrored); vec3 w = pow(abs(n), vec3(8.0)); w /= w.x + w.y + w.z; vec3 ddx = dFdx(pos); vec3 ddy = dFdy(pos);
#ifdef STRIP
	float hold_on = clamp(made.b * 0.55 + texture(grime, pos.xy * 1.7 + pos.zz * 0.9).r * 0.75 - 0.15, 0.02, 1.0);
	float hot_line = 0.10; if (layers.y > 0.0) { hold_on = clamp(1.0 - ((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).y - layers.x) / layers.y, 0.001, 1.0); hot_line = 0.035; }
	if (hold_on < gone) discard;
	EMISSION = (vec3(1.0, 0.42, 0.12) * smoothstep(hot_line, 0.0, hold_on - gone) * step(0.001, gone) * 9.0 + vec3(0.25, 0.75, 1.0) * gone * 0.10) * heat;
#endif
	float open = made.r; float shut = 1.0 - open; float rim = made.g;
	// Most of a ship is flat and faces one way: only a turn from one face to the next is looked at twice.
	w = max(w - 0.06, 0.0); w /= w.x + w.y + w.z;
	vec3 scan = vec3(0.0); vec3 a = vec3(0.0); vec3 rs = vec3(0.0); vec3 bend = vec3(0.0); float broad = 0.0; float fine = 0.0; float grit = 0.0;
	if (w.x > 0.0) { Skin k = plane(pos.zy, ddx.zy, ddy.zy, made.b); scan += k.scan * w.x; a += k.a * w.x; rs += k.rs * w.x; bend += vec3(0.0, k.b.y, k.b.x) * w.x; broad += k.broad * w.x; fine += k.fine * w.x; grit += k.grit * w.x; }
	if (w.y > 0.0) { Skin k = plane(pos.xz, ddx.xz, ddy.xz, made.b); scan += k.scan * w.y; a += k.a * w.y; rs += k.rs * w.y; bend += vec3(k.b.x, 0.0, k.b.y) * w.y; broad += k.broad * w.y; fine += k.fine * w.y; grit += k.grit * w.y; }
	if (w.z > 0.0) { Skin k = plane(pos.xy, ddx.xy, ddy.xy, made.b); scan += k.scan * w.z; a += k.a * w.z; rs += k.rs * w.z; bend += vec3(k.b.x, k.b.y, 0.0) * w.z; broad += k.broad * w.z; fine += k.fine * w.z; grit += k.grit * w.z; }
	vec3 bent = normalize(n + bend * bump); float lum = dot(scan, vec3(0.33)); float speck = clamp((rs.r - rs.b) * 1.9, 0.0, 1.0);
	float upright = 1.0 - smoothstep(0.3, 0.75, abs(n.y)); float ledge = smoothstep(0.6, 0.95, n.y);
	float painted = step(-0.5, chips);
	// Paint: one colour, barely uneven, with the scan's own scuffs in how it shines.
	vec3 col = paint * mix(0.93, 1.06, made.b) * mix(0.90, 1.10, smoothstep(0.05, 0.55, lum)) * mix(0.95, 1.04, broad);
	float r = (1.0 - gloss) * mix(0.72, 1.30, a.g) + (fine - 0.5) * 0.12; float m = metal;
	// A century of it. The sun and the scrubbing have taken the colour out in patches and left it chalky; where neither came it is still
	// deep and shines. The brighter the colour was, the more of it has gone.
	float loud = max(paint.r, max(paint.g, paint.b)) - min(paint.r, min(paint.g, paint.b)); float tired = smoothstep(0.30, 0.78, broad * 0.70 + fine * 0.42 + (made.b - 0.5) * 0.22) * open * painted * (1.0 - metal);
	float pale = dot(col, vec3(0.30, 0.55, 0.15)); col = mix(col, mix(vec3(pale), col, 0.62) * 1.12 + 0.012, tired * (0.35 + min(loud, 0.45) * 1.3)); col *= mix(1.0, 0.87 + 0.24 * fine, painted * clamp(filth + 0.10, 0.12, 0.8));
	r = mix(r * mix(1.0, 0.72, painted), mix(r, 0.86, 0.75), tired);
	// Things have been dragged along it: fine lines, in places, most of them only through the shine.
	vec2 lie = abs(n.y) > 0.6 ? pos.xz : vec2(mix(pos.x, pos.z, step(abs(n.z), abs(n.x))), pos.y); float slope = floor(made.b * 5.0) * 0.35 - 0.7; lie = vec2(lie.x + lie.y * slope, lie.y - lie.x * slope);
	float near = smoothstep(9.0, 2.5, -VERTEX.z); float line = near > 0.0 ? smoothstep(0.66, 0.80, texture(grime, vec2(lie.x * 0.35, lie.y * 21.0)).r) * smoothstep(0.50, 0.72, texture(grime, lie * vec2(0.55, 0.9) + 0.3).r) * near * painted * open : 0.0;
	col = mix(col, col * 1.35 + 0.02, line * 0.55); r = mix(r, 0.42, line * 0.6);
	// Rubbed to bright steel along edges, more where the scan is scuffed.
	float rub = smoothstep(0.62, 0.98, rim * rim * (0.60 + worn * 0.3 + chips * 0.35) + (grit - 0.5) * 0.28 + (fine - 0.5) * 0.30 + (lum - 0.25) * 0.35) * painted * open * (1.0 - metal * 0.8);
	// Rust starts at edges and in corners that hold water, and only then on the flat.
	float hold = max(0.0, shut - 0.25) * 0.55 + rim * 0.20; float rot = smoothstep(0.0, 0.22, speck - (1.02 - chips * 0.55 - hold - (broad - 0.5) * 0.7)) * painted * mix(1.0 - step(0.5, metal), 1.0, aired); // bare steel had no primer under it
	vec3 steel = vec3(0.52, 0.51, 0.49) * mix(0.75, 1.1, lum); vec3 rust = mix(vec3(0.178, 0.168, 0.155) * (0.65 + lum * 0.7), rs * vec3(0.50, 0.36, 0.30), aired);
	// What lies under the top coat shows round every place that has gone through it.
	float under = smoothstep(0.38, 0.62, rim * rim * (0.60 + worn * 0.3 + chips * 0.35) + (grit - 0.5) * 0.34 + (fine - 0.5) * 0.44 + (lum - 0.25) * 0.35) * smoothstep(0.40, 0.75, rim) * smoothstep(0.4, 2.0, fwidth(rim) / max(length(fwidth(pos)), 0.00001)) * painted * open * (1.0 - metal * 0.8); col = mix(col, vec3(0.105, 0.075, 0.062) * (0.7 + grit * 0.6), under * 0.80); r = mix(r, 0.80, under * 0.7);
	col = mix(col, steel, rub); r = mix(r, 0.34, rub); m = mix(m, 0.92, rub);
	col = mix(col, rust, rot); r = mix(r, 0.90, rot); m = mix(m, 0.05, rot);
	// What has run down from above: narrow, faint, broken up.
	float across = mix(pos.x, pos.z, step(abs(n.z), abs(n.x)));
	float run = texture(grime, vec2(across * 2.3, pos.y * 0.05 + 0.3)).r * 0.6 + texture(grime, vec2(across * 0.41 + 0.5, pos.y * 0.03)).r * 0.5;
	float streak = smoothstep(0.62, 0.86, run) * upright * dirt * painted;
#ifdef OUTSIDE
	streak = 0.0;    // nothing has ever run here
#endif
	col *= mix(vec3(1.0), vec3(0.62, 0.50, 0.40), streak * 0.6); r = mix(r, 0.75, streak * 0.4);
	// Dirt lives in corners and round the foot of things.
	float crud = smoothstep(0.22, 0.75, shut + (fine - 0.5) * 0.45) * dirt; col = mix(col, col * SOOT, crud * 0.9); r = mix(r, 0.92, crud * 0.7); m *= 1.0 - crud * 0.6;
	float dust = ledge * clamp(smoothstep(0.1, 1.0, broad) * 0.5 + shut * 0.8 + (grit - 0.5) * 0.2, 0.0, 1.0) * dirt; col = mix(col, vec3(0.30, 0.275, 0.245), dust * 0.40); r = mix(r, 0.96, dust * 0.6); m *= 1.0 - dust * 0.6;
	// The works: ore dust up from the deck and on every ledge.
	float foot = in_world ? smoothstep(2.2, 0.0, pos.y + (fine - 0.5) * 1.2) * step(-0.4, pos.y) : 0.25;
	float cake = clamp(foot * 0.55 * upright + shut * 0.7 + streak * 0.35, 0.0, 1.0) * filth; col = mix(col, col * vec3(0.34, 0.27, 0.22) + vec3(0.016, 0.010, 0.006), cake * 0.85); r = mix(r, 0.93, cake * 0.7); m *= 1.0 - cake * 0.8;
	float lay = ledge * clamp(0.10 + smoothstep(0.15, 0.95, broad) * 0.55 + shut * 0.9 + (grit - 0.5) * 0.25 - lum * 0.35, 0.0, 1.0) * filth; col = mix(col, vec3(0.17, 0.125, 0.095) * (0.85 + grit * 0.3), lay * 0.85); r = mix(r, 1.0, lay); m *= 1.0 - lay; bent = normalize(mix(bent, n + (vec3(fine, broad, lum) - 0.5) * 0.3, lay * 0.8));
	if (frost > 0.0) { float ice = smoothstep(1.12 - frost * 0.72, 1.50 - frost * 0.72, fine * 0.55 + grit * 0.35 + rim * 0.25 + broad * 0.15); col = mix(col, vec3(0.42, 0.49, 0.54), ice * 0.8); r = mix(r, 0.55 + grit * 0.3, ice); m *= 1.0 - ice; }
	if (rime > 0.0) {
		float off = min(distance(pos, rime_from), distance(pos, rime_too) * 1.35) + (broad - 0.5) * 0.9 + (fine - 0.5) * 0.55; float reach = rime_reach * rime;
		float thick = clamp(1.0 - off / max(reach, 0.01), 0.0, 1.0); float ice = smoothstep(0.02, 0.22, thick + (grit - 0.5) * 0.10 + (rim + shut) * 0.05 * step(0.01, thick));
		// It stands up off the steel in lumps: the slope of how thick it lies turns the light.
		float lump = ice * (0.008 + 0.034 * smoothstep(0.1, 0.6, thick)) * (fine * 0.88 + grit * 0.12) + ice * 0.006; vec3 a1 = cross(ddy, n); vec3 a2 = cross(n, ddx); float d1 = dot(ddx, a1);
		vec3 swell = normalize(abs(d1) * n - sign(d1) * (dFdx(lump) * a1 + dFdy(lump) * a2) + n * 1e-12);
		col = mix(col, mix(vec3(0.33, 0.39, 0.44), vec3(0.58, 0.64, 0.69), smoothstep(0.05, 0.45, thick) * (0.75 + grit * 0.5)), ice); r = mix(r, 0.55 + grit * 0.3, ice); m *= 1.0 - ice; bent = normalize(mix(bent, swell, ice));
	}
	NORMAL = normalize((VIEW_MATRIX * (in_world ? vec4(bent, 0.0) : MODEL_MATRIX * vec4(bent, 0.0))).xyz);
	ALBEDO = col; ROUGHNESS = clamp(r, 0.08, 1.0); METALLIC = m; AO = a.r * mix(0.25, 1.0, open); AO_LIGHT_AFFECT = 0.35;
#ifdef OUTSIDE
	IRRADIANCE = vec4(fill * pow(clamp(dot(bent, normalize(fill_from)) * 0.5 + 0.5, 0.0, 1.0), 1.5) + around, 1.0);
#else
	IRRADIANCE = air_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz));
#endif
}
