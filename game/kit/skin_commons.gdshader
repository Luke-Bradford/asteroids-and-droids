shader_type spatial;
// The commons' floor: crushed stone in a mineral mix, poured into pans of folded steel, ground flat, sealed. The pans are a metre and a quarter each way and
// lift out, for the great plant is right under them; a bronze strip goes round every eight. Nothing of it is on a page: what a place looks like goes by where in the room it is. tools/commons_plan.py's two pictures say what forty people did to each hand's breadth of it; whatever is smaller is here.
#include "res://kit/air.gdshaderinc"
#include "res://kit/commons_shows.gdshaderinc"
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic; // the mix, tools/screed.py
uniform sampler2D nor : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;                // open, how the trowel left it shining, how high
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic;                // chips, scratches, blotches, what has run down
uniform sampler2D trod : repeat_disable, filter_linear_mipmap_anisotropic;              // walked through, dirt at the foot of things, dust, bleached
uniform sampler2D left : repeat_disable, filter_linear_mipmap_anisotropic;              // water, scrapes, what a thing that lay there kept, how far the steel under it works
uniform vec3 colour = vec3(0.08);       // all of it together, for tools/blender/place.py
uniform vec3 sealed = vec3(0.0780, 0.0735, 0.0650);
uniform vec3 worn = vec3(0.152, 0.148, 0.135);
uniform vec3 bleached = vec3(0.152, 0.1445, 0.1270);
uniform vec3 filler = vec3(0.082, 0.067, 0.050); // what the cracks were made good with, out of another tin
uniform vec3 bronze = vec3(0.42, 0.265, 0.135);
uniform vec3 steel = vec3(0.155, 0.152, 0.144);
uniform float metres = 1.28;
uniform float bump = 1.0;
const vec2 ROOM = vec2(28.0, 50.0);
const vec3 DUST = vec3(0.165, 0.152, 0.132);
const vec2 TREE = vec2(0.0, 27.0);
const float ROUND = 4.30;               // the strip round the garden
const float CUTS[13] = float[13](0.0, 1.266, 2.5315, 3.797, 5.063, 6.329, 7.596, 8.8635, 9.1365, 10.343, 11.55, 12.765, 13.98); // from pan to pan, out from the middle; the odd ones as far as 6.329, and 11.55, are strips
const float PAN = 1.25;                 // and along the room
const vec3 SPILT[8] = vec3[8](vec3(9.92, 20.55, 0.21), vec3(10.62, 24.35, 0.13), vec3(4.35, 23.9, 0.17), vec3(-5.62, 15.55, 0.16), vec3(-7.72, 35.25, 0.11), vec3(2.75, 12.25, 0.24), vec3(-3.3, 42.4, 0.19), vec3(8.2, 11.6, 0.10)); // what went over, and how wide it ran
const float RUN = 5.00;                 // and the middle of the tiled way round it
const float WIDE = 0.70;                // half of how wide that way is
const vec4 WAYS[5] = vec4[5](vec4(0.0, 10.75, WIDE, 11.25), vec4(0.0, 41.25, WIDE, 9.25), vec4(11.75, 22.5, 0.67, 2.25), vec4(7.40, 7.5, 7.10, WIDE), vec4(6.90, 22.5, 4.75, WIDE)); // to the garden, on to the homes' door, before the counter; from the crew's lock, to the galley. Middle x, z, half as wide, as long
const float TILE = 0.347;
const float DRAIN = 4.228;              // the middle of the drain, which has the way's inner edge for one of its own
const vec3 RUBBER = vec3(0.0172, 0.0161, 0.0144);
varying vec3 pos;

void vertex() { pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

vec2 lean(vec3 n) { return n.xy * 2.0 - 1.0; }

void fragment() {
	vec2 p = pos.xz - stands; vec2 dx = dFdx(p); vec2 dy = dFdy(p); vec2 wide = vec2(length(vec2(dx.x, dy.x)), length(vec2(dx.y, dy.y))); float px = max(wide.x, wide.y);
	vec2 on = vec2(p.x / ROOM.x + 0.5, p.y / ROOM.y);
	vec4 near = textureGrad(age, p * 0.71 + 0.07, dx * 0.71, dy * 0.71); vec4 fine = textureGrad(age, p * 2.3 + 0.17, dx * 2.3, dy * 2.3);
	float slow = cloud(p * 0.55 + 3.0); float mid = cloud(p * 2.1 + 11.0) * 0.6 + cloud(p.yx * 5.3) * 0.4; float small = mix(0.5, cloud(p * 17.0) * 0.6 + cloud(p.yx * 41.0) * 0.4, clamp(1.6 - px * 26.0, 0.0, 1.0));
	vec2 stray = (vec2(mid, cloud(p.yx * 2.3 + 5.0)) - 0.5) * 0.0024 + (vec2(small, cloud(p * 19.0 + 9.0)) - 0.5) * 0.0007;
	vec4 t = texture(trod, on + stray * vec2(0.36, 0.20)); t.r = mix(t.r, textureGrad(trod, on, vec2(max(wide.x, 0.22) / ROOM.x, 0.0), vec2(0.0, max(wide.y, 0.22) / ROOM.y)).r, 0.80); vec4 l = texture(left, on + stray * vec2(0.30, 0.17)); // a path has no coast: it fades out over a foot's breadth

	// The mix itself, twice over at different places, so that it does not show where it repeats.
	vec2 u = p / metres; vec2 ux = dx / metres; vec2 uy = dy / metres; float other = smoothstep(0.42, 0.58, slow);
	vec2 v = vec2(-u.y, u.x) + vec2(0.37, 0.71); vec2 vx = vec2(-ux.y, ux.x); vec2 vy = vec2(-uy.y, uy.x);
	float tone = mix(textureGrad(diff, u, ux, uy).g, textureGrad(diff, v, vx, vy).g, other) / 0.162;
	vec3 a = mix(textureGrad(arm, u, ux, uy).rgb, textureGrad(arm, v, vx, vy).rgb, other);
	vec2 b = lean(textureGrad(nor, v, vx, vy).xyz); vec2 grain = mix(lean(textureGrad(nor, u, ux, uy).xyz), vec2(b.y, -b.x), other);

	// Which bay of it, and how far from its strips. Round the garden the bays are cut by a ring, and inside it the mix is darker.
	float ax = abs(p.x); float from = length(p - TREE); float ring = ROUND - from; float inside = step(0.0, ring);
	float lines[6] = float[6](1.266, 3.797, 6.329, 11.55, 30.0, 30.0); float d_x = 30.0; float col_ = 0.0;
	for (int k = 0; k < 4; k++) { float d = ax - lines[k]; if (abs(d) < abs(d_x)) d_x = d; if (d > 0.0) col_ = float(k) + 1.0; }
	col_ *= sign(p.x); float row = floor(p.y / 5.0); float d_z = p.y - round(p.y / 5.0) * 5.0;
	float turn = atan(p.y - TREE.y, p.x) / TAU * 8.0 + 0.5; float d_r = (fract(turn) - 0.5) * TAU / 8.0 * from; float px_r = length(vec2(dFdx(from), dFdy(from)));
	vec2 id = inside > 0.5 ? vec2(40.0 + floor(turn), 9.0) : vec2(col_, row); float lot = dice(id * 3.7 + 1.3); float lot2 = dice(id * 5.1 + 8.1);
	float cover; float across; // the strips' share of this dot, and where across one it lies, -1 to 1
	const float W = 0.0035;
	if (inside > 0.5) { cover = stripe(d_r, W, px); across = d_r / W; } else {
		float cx = stripe(d_x, W, wide.x); float cz = stripe(d_z, W, wide.y); cover = max(cx, cz); across = cx > cz ? d_x / W : d_z / W; }
	float cr = stripe(ring, W, px_r); if (cr > cover) { cover = cr; across = ring / W; }

	// Which pan of the bay, and how far from its rim. Inside the ring there are none: there it was poured in one, over the bed's own steel.
	int pk = 0; for (int k = 1; k < 12; k++) if (ax >= CUTS[k]) pk = k; float has = (1.0 - inside) * (pk == 7 ? 0.0 : 1.0);
	vec2 pan = vec2((float(pk) + 1.0) * (p.x < 0.0 ? -1.0 : 1.0), floor(p.y / PAN)); vec2 ph = vec2((CUTS[pk + 1] - CUTS[pk]) * 0.5, PAN * 0.5); vec2 pq = vec2(ax - CUTS[pk] - ph.x, p.y - (pan.y + 0.5) * PAN); vec2 pe = ph - abs(pq); float to_rim = mix(9.0, min(pe.x, pe.y), has);
	float pl = dice(pan * 1.9 + 41.3); float pl2 = dice(pan * 3.1 + 7.7); float pl3 = dice(pan * 2.3 + 90.1); float plate = has * step(pl3, 0.050); float fresh = has * step(0.930, pl3); // a few are studded steel, and a few were poured long after the rest
	// A lane goes from pan to pan, and each is worn as much as was walked over all of it: the mixes were not equally hard, and a worn pan was ground again as a whole.
	float walked = t.r; vec2 mid_pan = vec2((CUTS[pk] + ph.x) * sign(pan.x), (pan.y + 0.5) * PAN); float even = textureGrad(trod, vec2(mid_pan.x / ROOM.x + 0.5, mid_pan.y / ROOM.y), vec2(ph.x * 1.6 / ROOM.x, 0.0), vec2(0.0, ph.y * 1.6 / ROOM.y)).r;
	t.r = mix(t.r, clamp(even * mix(0.72, 1.28, pl2), 0.0, 1.0), 0.88 * has);

	// Dirt nobody ever got out lies along both sides of every strip, and that is what one sees of them from the door.
	float grit = 0.55 + 0.45 * smoothstep(0.35, 0.60, cloud(p * 47.0) * 0.6 + cloud(p.yx * 13.0) * 0.4); float grime = inside > 0.5 ? stripe(abs(d_r) - W - 0.0022, 0.0022, px) : max(stripe(abs(d_x) - W - 0.0022, 0.0022, wide.x), stripe(abs(d_z) - W - 0.0022, 0.0022, wide.y)); grime = clamp(max(grime, stripe(abs(ring) - W - 0.0022, 0.0022, px_r)) * 2.0, 0.0, 1.0) * grit;

	// How far the seal is walked through. It goes slowly, and last out of what the trowel left hollow.
	float rub = t.r + ((mid - 0.5) * 0.02 + (small - 0.5) * 0.12 + (fine.b - 0.5) * 0.08 + (a.b - 0.5) * 0.14) * smoothstep(0.02, 0.4, t.r) + 0.14 * smoothstep(0.03, 0.0, min(abs(d_x), abs(d_z)));
	float through = smoothstep(0.04, 0.46, rub); float dull = through;
	float own_p = mix(1.0, mix(0.84, 1.16, pl), has) * mix(0.93, 1.07, lot); vec3 hue = mix(vec3(1.0), mix(vec3(1.035, 1.0, 0.95), vec3(0.97, 1.0, 1.045), pl2), has); // no two pans out of one tub
	vec3 col = sealed * own_p * hue; col *= mix(1.0, 0.80, inside);
	float r = 0.54 + (a.g - 0.5) * 0.30 + (pl2 - 0.5) * 0.12 * has;
	float sun = t.a * (1.0 - 0.55 * inside); col = mix(col, bleached * own_p * hue, sun * 0.85); r = mix(r, 0.62 + (a.g - 0.5) * 0.30, sun * 0.8);
	col = mix(col, worn * mix(1.0, own_p, 0.6) * mix(1.0, 0.82, inside), through * 0.80); r = mix(r, 0.80, through);
	col = mix(col, bleached * vec3(0.94, 0.98, 1.0) * mix(0.96, 1.08, pl), fresh * 0.55); r = mix(r, 0.46, fresh * 0.6);
	col *= max(mix(1.0, tone, 1.55), 0.22); // the stones in it stand out: it was ground until they were cut through
	float verge = smoothstep(0.01, 0.12, t.r) * smoothstep(0.50, 0.12, t.r); col *= 1.0 - 0.06 * verge * grit; // what feet carried out of a lane they left along either side of it
	// What a rug, a table, the feet of a seat kept from feet and from the sun: dark, shining still, and a line of dirt that no broom got out of its edge.
	float kept = l.b; col = mix(col, sealed * mix(1.0, tone, 1.5) * 0.98, kept * 0.70); r = mix(r, 0.42 + (a.g - 0.5) * 0.4, kept); col *= 1.0 - 0.20 * smoothstep(0.0, 0.35, kept) * smoothstep(0.72, 0.40, kept) * (0.75 + 0.35 * small);

	// Water stood here: the salts it brought up lie where it dried.
	float tide = smoothstep(0.42, 0.80, l.r + (small - 0.5) * 0.45 + (fine.b - 0.5) * 0.2); float stood = smoothstep(0.02, 0.16, l.r) * (1.0 - tide); col *= 1.0 - 0.20 * stood; r = mix(r, 0.62, stood * 0.6);
	col = mix(col, mix(vec3(0.150, 0.128, 0.096), vec3(0.260, 0.250, 0.222), smoothstep(0.45, 0.65, small)), tide * 0.62); r = mix(r, 0.95, tide); // a crust, crumbled where it was thick
	for (int k = 0; k < 8; k++) { vec2 q = p - SPILT[k].xy; float g = length(q * vec2(1.0, 0.82 + 0.06 * float(k % 3))); if (g > SPILT[k].z * 1.6) continue; float a_ = atan(q.y, q.x); float e = g - SPILT[k].z * (0.78 + 0.42 * cloud(vec2(cos(a_), sin(a_)) * 1.6 + float(k) * 7.0) + 0.06 * cloud(vec2(a_ * 9.0, float(k)))); float d_ = max(px, 0.0015);
		float in_ = smoothstep(d_, -d_, e); float lip = stripe(e + 0.004, 0.0035, px); col *= 1.0 - in_ * (0.20 + 0.10 * float(k % 2)) - lip * 0.26 * in_; r = mix(r, 0.72, in_ * 0.7); }

	// What a pan has gone through: a corner let go where somebody levered it up by the rim, and crumbs are out of it along the steel.
	float relief = 1.0; vec2 slope = vec2(0.0); float tile = 0.0; // how much of a shine there is on a tile
	float works = l.a; float edge = (cloud(p * 37.0) - 0.5) * 0.0052 + (cloud(p.yx * 110.0) - 0.5) * 0.0030; float filled = 0.0; float hair = 0.0;
	if (has > 0.5 && plate < 0.5) {
		if (pl3 > 0.20 && pl3 < 0.315) { vec2 c = vec2(pl > 0.5 ? pq.x : -pq.x, pl2 > 0.5 ? pq.y : -pq.y) + ph; float cut = dot(c, normalize(vec2(1.0, 0.55 + 0.9 * lot2 + 0.4 * pl))) - (0.16 + 0.34 * fract(pl * 7.0)) + (cloud(p * 6.0) - 0.5) * 0.09 + (cloud(p * 23.0) - 0.5) * 0.018;
			hair = stripe(cut, 0.0009, px) ; if (pl3 < 0.245) { filled = stripe(cut + edge * 1.4, 0.0042, px); hair = 0.0; } else if (pl3 > 0.29) col *= 1.0 - 0.16 * smoothstep(0.002, -0.002, cut); }
		float crumb = smoothstep(0.62, 0.70, cloud(p * 29.0) * 0.75 + cloud(p.yx * 83.0) * 0.25) * smoothstep(0.020, 0.007, to_rim) * smoothstep(0.45, 0.62, cloud(p * 1.9 + 31.0)); col = mix(col, filler * 0.62 * mix(0.8, 1.2, small), crumb * 0.85); r = mix(r, 0.93, crumb); }
	// Round the garden, where the water got under it: the same, but running round and out from the rim.
	{ float a_ = atan(p.y - TREE.y, p.x); float wet = smoothstep(0.62, 0.95, works) * step(from, 5.4) * step(3.0, from);
		float c1 = (from - 3.42 - 0.20 * sin(a_ * 3.0 + 0.6) - (cloud(vec2(a_ * 6.0, 2.0)) - 0.5) * 0.22 - (cloud(vec2(a_ * 31.0, 3.0)) - 0.5) * 0.035); float here = smoothstep(0.42, 0.50, cloud(vec2(a_ * 1.9 + 4.0, 8.0))) * wet;
		filled = max(filled, stripe(c1 + edge, 0.0048, px_r) * here); hair = max(hair, stripe(c1 + edge, 0.0007, px_r) * wet * (1.0 - here));
		float spoke = a_ * 11.0 / TAU + 0.3; float k_ = floor(spoke); float c2 = (fract(spoke) - 0.5 + (dice(vec2(k_, 4.0)) - 0.5) * 0.5) * TAU / 11.0 * from + (cloud(vec2(from * 3.1, k_)) - 0.5) * 0.16 + (cloud(vec2(from * 17.0, k_)) - 0.5) * 0.02;
		hair = max(hair, stripe(c2, 0.0007, px) * wet * step(0.45, dice(vec2(k_, 9.0))) * smoothstep(3.6 + 1.1 * dice(vec2(k_, 2.0)), 3.4, from));
		float rust = wet * (exp(-pow(c1 / 0.035, 2.0)) * (0.35 + 0.65 * smoothstep(0.35, 0.7, mid))) * smoothstep(0.45, 0.75, cloud(vec2(a_ * 2.7, 14.0))); col = mix(col, vec3(0.098, 0.046, 0.021) * mix(0.8, 1.2, small), rust * 0.65); r = mix(r, 0.85, rust); }
	col = mix(col, filler * mix(1.0, tone, 0.6), filled * 0.70); r = mix(r, 0.62, filled); relief *= 1.0 - 0.8 * filled;
	col *= 1.0 - 0.80 * hair; r = mix(r, 0.95, hair);

	// Scraped by chairs, seats and whatever was dragged out of here; and the six feet of the long table, that stood in one place for forty years.
	float scraped = smoothstep(0.07, 0.52, l.g + (fine.g - 0.1) * 0.25 * step(0.02, l.g)); col = mix(col, worn * 1.35, scraped * 0.50); r = mix(r, 0.78, scraped * 0.8);
	{ vec2 q = vec2(abs(p.x - 7.45) - 0.31, p.y - 24.55); float k = clamp(round(q.y / 1.22), 0.0, 5.0); q.y = abs(q.y - k * 1.22) - 0.16; float e = length(q); const float R = 0.019; float dent = smoothstep(R + px * 0.6, R - px * 0.6 - 0.002, e) * clamp(R / max(px, R), 0.0, 1.0);
		col *= 1.0 - 0.45 * dent; r = mix(r, 0.42, dent); slope += normalize(q + 1e-5) * vec2(sign(p.x - 7.45), 1.0) * -0.35 * smoothstep(0.35 * R, 0.95 * R, e) * smoothstep(1.15 * R, R, e) * clamp(1.0 - px * 90.0, 0.0, 1.0); }

	// The strips. One side of each stands a hair higher than the mix beside it, and there feet have kept it bright; the rest has gone brown under the seal.
	float seg = dice(vec2(floor(p.x / 2.53) + 3.0 * inside, floor(p.y / 2.5))); float high = seg > 0.5 ? across : -across; float bright = clamp(smoothstep(-0.2, 0.9, high) * (0.35 + 0.9 * dull) + 0.7 * through, 0.0, 1.0) * (0.8 + 0.4 * mid);
	bright = mix(bright, 0.40 + 0.35 * dull, smoothstep(0.004, 0.012, px)); float own = dice(vec2(floor(p.x / 2.53 + 0.5) * 3.0 + floor(p.x / 2.53), floor(p.y / 2.5 + 0.02) * 5.0 + 2.0) + inside * 17.0); float lost = step(own, 0.075) * (1.0 - inside); // one length in fourteen is gone, and made good with mix
	vec3 met = mix(bronze * vec3(0.34, 0.29, 0.25), bronze, clamp(bright * mix(0.45, 1.2, fract(own * 7.0)), 0.0, 1.0)); met = mix(met, bronze * 0.30, smoothstep(0.004, 0.016, px) * 0.7); met = mix(met, filler * 0.62, lost); float me = cover * mix(0.55, 0.92, bright) * (1.0 - lost);
	float shrunk = max(stripe(d_x - W - 0.0004, 0.0006, wide.x), max(stripe(d_z - W - 0.0004, 0.0006, wide.y), 0.0)) * (1.0 - inside) * smoothstep(0.40, 0.60, cloud(p * 1.3 + 40.0)); col *= 1.0 - 0.75 * shrunk;
	float by_it = max(min(inside > 0.5 ? abs(d_r) : min(abs(d_x), abs(d_z)), abs(ring)) - W, 0.0); col *= 1.0 - (mix(0.32, 0.55, sun) * exp(-by_it / 0.028) + mix(0.10, 0.18, sun) * exp(-by_it / 0.14)) * mix(0.7, 1.15, small) * (1.0 - 0.5 * lost); // and thins out to a hand's breadth from it, where no pad came
	col *= 1.0 - 0.82 * grime * (1.0 - 0.5 * lost); col = mix(col, met, cover); r = mix(r, mix(0.55, 0.30, bright), cover); relief *= 1.0 - cover;
	slope += (inside > 0.5 ? vec2(0.0) : (abs(d_x) < abs(d_z) ? vec2(sign(d_x), 0.0) : vec2(0.0, sign(d_z)))) * 0.10 * cover * (seg > 0.5 ? 1.0 : -1.0) * smoothstep(0.006, 0.001, px);

	// The pans' own steel: a rim as thick as a coin that the mix was ground flush to, a crack as wide between two of them and all of it full of grit, a screw at every corner
	// sunk under the rubbing, and in some a pair of holes for the lifting key. What is let in later is a plain studded plate.
	if (has > 0.5) {
		if (plate > 0.5) { vec2 g = vec2(p.x + p.y, p.y - p.x) * 0.70711 / 0.0215; vec2 c = floor(g); vec2 f = fract(g) - 0.5; bool over_ = mod(c.x + c.y, 2.0) > 0.5; vec2 to_ = (over_ ? f.yx : f) / vec2(0.62, 0.185); float e = length(to_) - 1.0; if (over_) to_ = to_.yx; to_ = vec2(to_.x - to_.y, to_.x + to_.y) * 0.70711; float near_ = smoothstep(0.0130, 0.0060, px); float bar = mix(0.30, smoothstep(0.10, -0.10, e), near_); float rubbed = clamp(0.35 + 1.1 * t.r + 0.25 * (mid - 0.5), 0.0, 1.0);
			col = mix(mix(steel * 0.42, DUST * 0.30, 0.45 * grit), mix(steel * 0.70, steel * 1.55, rubbed), bar) * mix(0.88, 1.12, pl); r = mix(0.78, 0.40, bar * rubbed); me = mix(0.30, 0.85, bar); slope = to_ * smoothstep(0.45, 0.0, abs(e)) * 0.30 * near_; relief = 0.15; }
		float gap_ = max(stripe(pe.x, 0.0017, wide.x), stripe(pe.y, 0.0017, wide.y)); float rim_ = max(stripe(pe.x - 0.0049, 0.0030, wide.x), stripe(pe.y - 0.0049, 0.0030, wide.y)) * (1.0 - cover);
		float by_ = max(to_rim - 0.006, 0.0); col *= 1.0 - (0.46 * exp(-by_ / 0.0085) * grit + 0.13 * exp(-by_ / 0.060) * mix(0.6, 1.2, small)) * (1.0 - cover);
		float shone = clamp(0.25 + 1.3 * t.r + 0.5 * (cloud(p * 3.1 + 9.0) - 0.5), 0.0, 1.0); col = mix(col, steel * mix(0.62, 1.60, shone), rim_ * 0.92); r = mix(r, mix(0.65, 0.34, shone), rim_); me = mix(me, 0.75 * shone, rim_);
		col = mix(col, vec3(0.0125, 0.0112, 0.0095) * mix(0.7, 1.7, grit), gap_ * (1.0 - cover)); r = mix(r, 0.95, gap_); me *= 1.0 - gap_ * (1.0 - cover); relief *= 1.0 - max(gap_, rim_);
		vec2 sc = abs(pq) - (ph - 0.045); float sd = length(sc); float corner = dice(pan * 5.3 + sign(pq) * 3.0); float spx = max(px, 0.0006); float fade = min(1.0, 0.00040 / (spx * spx)); float seat = clamp(0.5 - (sd - 0.0140) / spx, 0.0, 1.0) * fade; float head = clamp(0.5 - (sd - 0.0108) / spx, 0.0, 1.0) * fade * step(0.06, corner); vec2 su = vec2(cos(corner * 20.0), sin(corner * 20.0)); float slot = clamp(0.5 - (abs(dot(sc, su)) - 0.0012) / spx, 0.0, 1.0) * smoothstep(0.0035, 0.0012, px);
		col = mix(col, vec3(0.014, 0.0125, 0.0105), seat * 0.92); col = mix(col, steel * mix(1.0, 1.9, corner) * (1.0 - 0.85 * slot), head); r = mix(r, 0.45, head); me = mix(me * (1.0 - seat), 0.7 * (1.0 - slot), head); relief *= 1.0 - seat;
		if (fract(pl * 13.0) < 0.36) { float kd = length(vec2(pq.x, abs(pq.y) - (ph.y - 0.115))); float key_ = clamp(0.5 - (kd - 0.0125) / spx, 0.0, 1.0) * fade; float collar = clamp(0.5 - (kd - 0.0165) / spx, 0.0, 1.0) * fade; float open_ = step(dice(pan * 3.1 + sign(pq) + 7.0), 0.12); vec3 plug = steel * mix(0.55, 1.0, corner) * (1.0 - 0.85 * clamp(0.5 - (abs(dot(vec2(pq.x, abs(pq.y) - (ph.y - 0.115)), su)) - 0.0012) / spx, 0.0, 1.0) * smoothstep(0.0035, 0.0012, px)); col = mix(col, steel * 0.30, collar); me = mix(me, 0.4, collar); col = mix(col, mix(plug, vec3(0.004), open_), key_); me = mix(me, 0.6 * (1.0 - open_), key_); r = mix(r, mix(0.5, 0.9, open_), key_); } // a plug sits in most of them
	}

	// The way: studded tile, four across, laid dry in a thin bronze edge that the mix was ground flush to. Feet have taken the studs off down its middle.
	// Where two ways meet the one that was laid first runs through, and the other is cut to it.
	float by[6]; float dot_[6]; by[0] = abs(from - RUN) - WIDE; dot_[0] = px_r;
	for (int k = 0; k < 5; k++) { vec2 q = abs(p - WAYS[k].xy) - WAYS[k].zw; by[k + 1] = max(q.x, q.y); dot_[k + 1] = q.x > q.y ? wide.x : wide.y; float gap = 0.1405 - abs(ax - 9.0); if (gap > by[k + 1]) { by[k + 1] = gap; dot_[k + 1] = wide.x; } }
	int which_ = -1; float rim = 9.0; float rim_px = px; float off_it = 9.0; float off_px = px;
	for (int k = 0; k < 6; k++) { if (by[k] < off_it) { off_it = by[k]; off_px = dot_[k]; } if (which_ >= 0) continue; if (by[k] < dot_[k] * 0.5) { which_ = k; if (-by[k] < rim) { rim = -by[k]; rim_px = dot_[k]; } } else if (by[k] < rim) { rim = by[k]; rim_px = dot_[k]; } }
	float in_way = clamp(0.5 - off_it / max(off_px, 1e-5), 0.0, 1.0); float seal = 1.0 - in_way;
	col *= 1.0 - (0.55 * stripe(off_it - 0.004, 0.004, off_px) + 0.22 * exp(-max(off_it, 0.0) / 0.030)) * mix(0.6, 1.1, mid) * seal; // what a broom left against the edge of it
	if (which_ >= 0) {
		vec2 u_; vec2 half_t = vec2(TILE * 0.5); vec2 to_px; vec2 e_u; float lane; // across it and along it, in tiles; a dot's size that way; where across is; and how far off its middle
		if (which_ == 0) { e_u = (p - TREE) / max(from, 0.01); lane = from - RUN; u_.x = (lane + TILE * 2.0) / TILE; float mean_r = RUN + (clamp(floor(u_.x), 0.0, 3.0) - 1.5) * TILE; float many = round(TAU * mean_r / TILE); u_.y = (atan(e_u.y, e_u.x) / TAU + 0.5) * many + 0.31 * floor(u_.x); half_t.y = PI * from / many; to_px = vec2(px_r, length(vec2(dot(dx, vec2(-e_u.y, e_u.x)), dot(dy, vec2(-e_u.y, e_u.x))))); }
		else { bool over_ = which_ >= 4; vec2 q = over_ ? p.yx : p; lane = q.x - (over_ ? WAYS[which_ - 1].y : WAYS[which_ - 1].x); e_u = over_ ? vec2(0.0, 1.0) : vec2(1.0, 0.0); u_ = vec2((lane + TILE * 2.0) / TILE, q.y / TILE); u_.y += 0.5 * mod(floor(u_.x), 2.0); to_px = over_ ? wide.yx : wide; }
		vec2 e_w = which_ == 0 ? vec2(-e_u.y, e_u.x) : e_u.yx; vec2 one_ = vec2(clamp(floor(u_.x), 0.0, 3.0) + float(which_) * 10.0, floor(u_.y)); vec2 q = (u_ - vec2(clamp(floor(u_.x), 0.0, 3.0), floor(u_.y)) - 0.5) * 2.0 * half_t; float it = dice(one_ * 1.7 + 3.3); float it2 = dice(one_ * 2.9 + 11.0); float tpx = max(to_px.x, to_px.y);
		vec2 mid_tile = p - e_u * q.x - e_w * q.y; float whole_ = textureGrad(trod, vec2(mid_tile.x / ROOM.x + 0.5, mid_tile.y / ROOM.y), vec2(TILE / ROOM.x, 0.0), vec2(0.0, TILE / ROOM.y)).r; // rubber goes tile by tile: some were harder, and some were changed
		float trod_ = clamp(mix(whole_, walked, 0.20) * 1.25 + (it2 - 0.5) * 0.24 + (small - 0.5) * 0.05, 0.0, 1.0); float smooth_ = smoothstep(0.30, 0.86, trod_);
		// Studs as wide as a thumb. Too far off to be told apart they are the mean of themselves.
		const float PITCH = 0.0385; vec2 g = q - clamp(round(q / PITCH), -4.0, 4.0) * PITCH; float ds = length(g) - 0.0125; float near_ = smoothstep(0.0170, 0.0080, tpx); float stud = mix(0.36, clamp(0.5 - ds / max(tpx, 0.0012), 0.0, 1.0), near_); float left_ = 1.0 - 0.74 * smooth_; // a stud goes lower and shines, and what lay between them is still there
		float joint = max(stripe(half_t.x - abs(q.x), 0.0013, to_px.x) * step(abs(lane), WIDE - 0.1), stripe(half_t.y - abs(q.y), 0.0013, to_px.y));
		vec3 rub_ = RUBBER * mix(0.86, 1.18, it) * mix(vec3(1.03, 1.0, 0.95), vec3(0.97, 1.0, 1.05), it2); float other_ = step(0.965, dice(one_ * 4.3 + 1.0)); rub_ = mix(rub_, (it > 0.5 ? vec3(0.0315, 0.0335, 0.0265) : vec3(0.0205, 0.0250, 0.0285)), other_); // out of another box
		rub_ = mix(rub_, rub_ * 1.12 + 0.001, t.a * 0.8);
		vec3 low_ = mix(rub_ * 0.62, DUST * 0.36, 0.22 * (1.0 - 0.7 * trod_) * (0.6 + 0.8 * mid)); vec3 top_ = mix(rub_ * 1.12, rub_ * 1.50 + 0.0035, smooth_ * 0.9); vec3 own_ = mix(mix(low_, top_, stud), top_ * mix(0.94, 1.06, small), 1.0 - left_); float own_r = mix(mix(0.86, 0.56, stud), mix(0.60, 0.38, stud) + 0.10 * (small - 0.5), 1.0 - left_);
		own_ *= 1.0 - 0.45 * left_ * near_ * smoothstep(0.0045, 0.0, ds) * step(0.0, ds); // the corner a broom does not reach, round the foot of each
		vec2 lean_ = normalize(g + 1e-6) * smoothstep(0.0030, 0.0, abs(ds)) * 0.55 * left_ * near_ * smoothstep(0.0030, 0.0012, tpx); lean_ += (vec2(it, it2) - 0.5) * 0.010; // and no two lie quite flat
		own_ *= 1.0 - 0.80 * joint; own_r = mix(own_r, 0.95, joint);
		if (dice(one_ * 7.1 + 5.0) < 0.012 && which_ != 3) { // Lifted, and never put back: the bed it lay in, with the comb's lines in what stuck it down. It lies as deep as the tile was thick.
			vec2 from_ = half_t - abs(q); float side_ = min(from_.x, from_.y); float comb = length(q + vec2(0.31, 0.12) * (it > 0.5 ? 1.0 : -1.0)); float lines_ = mix(0.5, abs(fract(comb / 0.0105) - 0.5) * 2.0, smoothstep(0.0055, 0.002, tpx)); float torn = smoothstep(0.42, 0.58, cloud(q * 23.0 + one_ * 5.0));
			own_ = mix(vec3(0.044, 0.041, 0.035) * mix(1.0, tone, 1.5), vec3(0.060, 0.050, 0.034) * mix(0.60, 1.18, lines_), torn * 0.85); own_ *= 1.0 - 0.78 * exp(-max(side_, 0.0) / 0.0050) - 0.16 * exp(-max(side_, 0.0) / 0.022); own_ = mix(own_, DUST * 0.40, 0.22 * mid); own_r = 0.93; lean_ = normalize(q + vec2(0.31, 0.12) + 1e-6) * (fract(comb / 0.0105) > 0.5 ? 0.16 : -0.16) * torn * smoothstep(0.004, 0.0015, tpx); smooth_ = 0.0; }
		float edge_ = stripe(rim - 0.003, 0.003, rim_px); float lit_ = clamp(0.30 + 0.75 * trod_ + (mid - 0.5) * 0.5, 0.0, 1.0); own_ *= 1.0 - 0.6 * stripe(rim - 0.0075, 0.0015, rim_px);
		vec3 both = mix(own_, bronze * mix(vec3(0.34, 0.30, 0.26), vec3(0.85), lit_), edge_); col = mix(col, both, in_way); r = mix(r, mix(own_r, mix(0.58, 0.34, lit_), edge_), in_way); me = mix(me, edge_ * mix(0.55, 0.88, lit_), in_way); relief = mix(relief, 0.10, in_way);
		slope = mix(slope, (e_u * lean_.x + e_w * lean_.y) * (1.0 - edge_), in_way); tile = in_way * (1.0 - edge_) * mix(0.20, 0.75, smooth_) * (1.0 - joint); }
	// The drain, that the first garden wanted: a trough in the floor, under cast covers each as long as an arm, with slots a heel does not catch in.
	{ float v_ = from - DRAIN; float wet_ = clamp(0.5 - (abs(v_) - 0.0685) / max(px_r, 1e-4), 0.0, 1.0); if (wet_ > 0.0) {
		vec2 e_r = (p - TREE) / max(from, 0.01); vec2 e_t = vec2(-e_r.y, e_r.x); float px_t = length(vec2(dot(dx, e_t), dot(dy, e_t))); float len = TAU * DRAIN / 36.0; float a_ = (atan(e_r.y, e_r.x) / TAU + 0.5) * 36.0; float s_ = (fract(a_) - 0.5) * len; const float STEP = 0.0345; float slot_ = round(s_ / STEP); float at_slot = s_ - slot_ * STEP; float in_it = step(abs(slot_), 9.5);
		vec3 look_ = normalize(vec3(p.x, pos.y, p.y) - (CAMERA_POSITION_WORLD - vec3(stands.x, 0.0, stands.y))); vec2 deep = look_.xz / max(-look_.y, 0.12) * 0.007; float cut_ = 0.0060 * sqrt(clamp(1.0 - pow(max(abs(v_) - 0.040, 0.0) / 0.0060, 2.0), 0.0, 1.0)); float along_ = stripe(at_slot, cut_, px_t) * in_it * clamp(0.5 - (abs(v_) - 0.046) / max(px_r, 1e-4), 0.0, 1.0);
		float below = along_ * clamp(0.5 - (abs(at_slot + dot(deep, e_t)) - 0.0060) / max(px_t, 5e-4), 0.0, 1.0) * clamp(0.5 - (abs(v_ + dot(deep, e_r)) - 0.046) / max(px_r, 5e-4), 0.0, 1.0); float own = dice(vec2(floor(a_), 21.0)); float full = smoothstep(0.30, 0.58, cloud(vec2(a_ * 1.7, 5.0)) * 0.6 + 0.4 * dice(vec2(slot_, floor(a_))));
		vec3 iron = vec3(0.150, 0.146, 0.136) * mix(0.75, 1.20, own) * mix(0.80, 1.15, mid) * mix(0.9, 1.1, small); vec3 cast_ = mix(iron, vec3(0.098, 0.050, 0.024), 0.45 * smoothstep(0.55, 0.75, cloud(vec2(a_ * 2.3, 9.0)) + 0.15 * (small - 0.5))); cast_ = mix(cast_, iron * 0.28, along_); cast_ = mix(cast_, mix(vec3(0.004), vec3(0.050, 0.041, 0.029) * (0.5 + 1.0 * small), full), below);
		float seam_ = max(stripe(len * 0.5 - abs(s_), 0.0018, px_t), stripe(0.0655 - abs(v_), 0.0016, px_r)); cast_ *= 1.0 - 0.85 * seam_; float hold = clamp(0.5 - (length(vec2(abs(s_) - len * 0.5 + 0.0165, v_)) - 0.0065) / max(max(px_t, px_r), 5e-4), 0.0, 1.0); cast_ *= 1.0 - 0.5 * hold; // a screw at either end of each
		float frame_ = stripe(abs(v_) - 0.0685, 0.0018, px_r); cast_ = mix(cast_, bronze * 0.40, frame_); col = mix(col, cast_, wet_); r = mix(r, mix(0.52, 0.95, max(along_, seam_)), wet_); me = mix(me, 0.50 * (1.0 - max(along_, seam_)), wet_); relief = mix(relief, 0.3, wet_); slope = mix(slope, vec2(0.0), wet_); tile *= 1.0 - wet_; seal *= 1.0 - wet_; } }

	// Dust, which lies thickest where nobody has been; and what was swept to the foot of everything and stayed there.
	float film = t.b * (0.42 + 0.30 * smoothstep(0.35, 0.65, fine.b)) * (1.0 - 0.8 * smoothstep(0.1, 0.6, t.r)); col = mix(col, DUST, film * 0.14); r = mix(r, 0.90, film * 0.35); me *= 1.0 - film * 0.5; relief *= 1.0 - 0.3 * film;
	float pack = smoothstep(0.22, 0.80, t.g + (mid - 0.5) * 0.10 + (small - 0.5) * 0.34); col = mix(col, vec3(0.022, 0.019, 0.0155) * mix(0.8, 1.4, small), pack * 0.80); r = mix(r, 0.92, pack); me *= 1.0 - pack; relief *= 1.0 - 0.5 * pack;
	col *= 1.0 + 0.60 * smoothstep(0.12, 0.40, max(near.g, fine.g * 0.8)) * (0.45 + 0.55 * dull) * mix(0.5, 1.0, seal); // scratches, that grit under a sole made
	{ float gone_by = cloud(p * 1.9 + 60.0); vec4 heel = textureGrad(age, p.yx * vec2(0.45, 0.9) + 0.31, dx.yx * vec2(0.45, 0.9), dy.yx * vec2(0.45, 0.9)); col *= 1.0 - 0.60 * smoothstep(0.24, 0.50, heel.g) * smoothstep(0.42, 0.62, gone_by) * (0.4 + 0.6 * dull) * seal; } // and what heels left black

	// Ground flat, by hand: it dishes a hair between the strips, which only a low light shows.
	vec2 dish = vec2(cloud(p * 1.15 + vec2(0.35, 0.0)) - cloud(p * 1.15 - vec2(0.35, 0.0)), cloud(p * 1.15 + vec2(0.0, 0.35)) - cloud(p * 1.15 - vec2(0.0, 0.35))) * 0.003;
	slope += dish + grain * bump * relief * mix(0.16, 1.0, max(through, sun * 0.8)) * smoothstep(0.012, 0.002, px);
	// What lies on it stands in it, but hardly: a hundred years of grit have taken the glass off the seal. A few pans have kept some of theirs, and those that lie side by side
	// do not lie in one plane, so that what a lamp throws is a dull patch on this one and nothing on the next, and never a streak across the room.
	vec3 eye = CAMERA_POSITION_WORLD - vec3(stands.x, 0.0, stands.y); vec3 at = vec3(p.x, pos.y, p.y); vec3 look = at - eye; float dist = max(length(look), 0.05); look /= dist; vec3 show = vec3(0.0); r = clamp(r, 0.12, 1.0);
	float whole = (1.0 - smoothstep(0.10, 0.38, rub)) * (1.0 - 0.45 * sun); whole = max(whole, kept * 0.85); whole *= (1.0 - 0.55 * film) * (1.0 - 0.9 * pack) * (1.0 - tide) * (1.0 - 0.6 * stood) * (1.0 - scraped) * (1.0 - clamp(grime + filled + hair, 0.0, 1.0)) * mix(1.0, mix(0.06, 1.0, pl2 * pl2), has) * (1.0 - plate) * seal; whole *= 1.0 - 0.75 * smoothstep(0.10, 0.40, max(near.g, fine.g));
	float glaze = whole * mix(0.4, 1.0, smoothstep(0.30, 0.62, a.g + (small - 0.5) * 0.4)); // hollows in the seal, that the pad never reached
	whole = max(whole, tile * 0.30 * (1.0 - 0.6 * pack));
	if (max(whole, me) > 0.004 && look.y < -0.001) {
		vec2 its = (vec2(dice(mix(id, pan, has) * 2.3 + 4.1), dice(mix(id, pan, has) * 6.1 + 2.7)) - 0.5) * 0.046 + (vec2(small, cloud(p * 19.0 + 9.0)) - 0.5) * 0.030; vec3 n = normalize(vec3(dish.x * 0.32 + its.x, 1.0, dish.y * 0.32 + its.y)); float edge_ = clamp(dot(n, -look), 0.0, 1.0); float shine = 0.04 + 0.96 * pow(1.0 - edge_, 5.0); vec3 way = reflect(look, n); way.y = max(way.y, 0.002); way = normalize(way);
		vec2 tight = vec2(1.0, max(way.y, 0.03)) * mix(0.19, 0.12, whole); vec2 wide_ = vec2(1.0, max(way.y, 0.12)) * 0.34;
		show = shows(at, way, dist, px / dist * edge_ + 0.0002, tight, wide_, vec2(0.17 * glaze * glaze, 0.05 * whole), 0.14 * whole) * shine;
		show = mix(show, shows(at, way, dist, px / dist * edge_ + 0.0002, vec2(0.16), vec2(0.0), vec2(1.0, 0.0), 1.0) * mix(met, col, has) * 0.7 * step(0.05, me), me * step(0.05, me));
		vec2 to_ = normalize(way.xz + vec2(1e-5, 0.0)); vec2 oc = p - BED; float m = dot(oc, to_); float k = m * m - dot(oc, oc) + 9.6; if (k > 0.0 && m < 0.0) show *= mix(1.0 - 0.9 * smoothstep(0.0, 2.0, k), 1.0, smoothstep(0.45, 0.65, (-m - sqrt(k)) * way.y / max(length(way.xz), 1e-3))); } // the garden's rim stands before it
	EMISSION = show;
	ALBEDO = col; ROUGHNESS = clamp(r, 0.12, 1.0); METALLIC = me; SPECULAR = 0.5;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(slope.x, 1.0, slope.y)), 0.0)).xyz);
	AO = a.r * (1.0 - 0.35 * t.g); AO_LIGHT_AFFECT = 0.25;
	vec4 off = air_at(pos, vec3(0.0, 1.0, 0.0)); IRRADIANCE = vec4(off.rgb * (1.0 - 0.30 * t.g), off.a);
}

// Lamps on things lie in it as they are, above; so of what the engine would add only the sun's own glare is kept, and that of a lamp at the eye.
void light() {
	float on = clamp(dot(NORMAL, LIGHT), 0.0, 1.0); DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * on / PI; float much = LIGHT_IS_DIRECTIONAL ? 0.12 : smoothstep(0.90, 0.985, dot(VIEW, LIGHT));
	if (much > 0.0 && on > 0.0) { vec3 h = normalize(VIEW + LIGHT); float a = max(ROUGHNESS * ROUGHNESS, 0.02); float nh = clamp(dot(NORMAL, h), 0.0, 1.0); float nv = max(dot(NORMAL, VIEW), 1e-3); float d = nh * nh * (a * a - 1.0) + 1.0;
		vec3 f0 = mix(vec3(0.04), ALBEDO, METALLIC); SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * much * on * (a * a / (PI * d * d)) * (0.5 / max(mix(2.0 * on * nv, on + nv, a), 1e-3)) * (f0 + (1.0 - f0) * pow(1.0 - clamp(dot(VIEW, h), 0.0, 1.0), 5.0)); }
}
