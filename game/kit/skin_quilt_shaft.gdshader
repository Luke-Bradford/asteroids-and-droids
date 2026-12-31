shader_type spatial;
// The quilts on the Parasol's deck. How each of the four lies, thread by thread, is on tools/parasol_quilt.py's pages; what became of it is by where it lies.
// Inside the arc it is as white as it was sewn. Outside of it a hundred years of hard light have gone into it: brown where it lay open, paler down in its
// creases and under its cords, stiff, and torn along its threads. What one sees through a tear is the grit shield, that no light has dulled.
#include "res://kit/parasol_ground.gdshaderinc"
uniform sampler2D folds : repeat_disable, filter_linear_mipmap_anisotropic; // how it leans, across and down; hem and tape; how proud it is
uniform sampler2D split : repeat_enable, filter_linear_mipmap_anisotropic;  // how a torn lip leans; how far it is open; scorched beside it
uniform sampler2D digits : repeat_disable, filter_linear_mipmap_anisotropic;
uniform float loose = 0.0;                // gathered round something: it lies as it is drawn, and is on no page
uniform vec3 burnt = vec3(0.205, 0.112, 0.050);
uniform vec3 tanned = vec3(0.42, 0.285, 0.155);
uniform sampler2D letters : repeat_disable, filter_linear_mipmap_anisotropic; 
const vec4 NAME_ON = vec4(0.0, 0.212891, 0.625244, 0.100342); // her name on the sheet that tools/marks.py draws: "name" in assets/marks/parasol_deck.json
const vec4 NAME = vec4(-6.87, 2.26, 5.73, 0.92);       // and on the ward: from which z, how high its top is, how long, how tall
const vec4 LABEL = vec4(-0.885, -0.985, 0.17, 0.085);

void vertex() { pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }

void fragment() {
	vec3 here = lies * (pos - ground); vec3 flat_ = normalize(lies * nrm); 
	// On the deck it lies, and UV.y says which way it is turned; from 1000 on it hangs on a wall, and UV.y says which way that looks.
	float stands = step(999.0, UV.x); vec2 way_ = vec2(cos(UV.y), sin(UV.y)); vec3 out_ = mix(vec3(0.0, 1.0, 0.0), vec3(way_.x, 0.0, way_.y), stands);
	vec3 along = mix(vec3(way_.x, 0.0, way_.y), vec3(way_.y, 0.0, -way_.x), stands); vec3 downward = mix(vec3(-way_.y, 0.0, way_.x), vec3(0.0, -1.0, 0.0), stands);
	vec2 p = mix(here.xz, vec2(dot(here, along), -here.y), stands); vec2 dx = dFdx(p); vec2 dy = dFdy(p); float px = max(length(dx), length(dy));
	float number = floor(UV.x + 0.5); vec2 lot = lot2(number + 2.0); vec2 right = mix(way_, vec2(1.0, 0.0), stands); vec2 down_ = vec2(-right.y, right.x);
	vec4 m = texture(marks, UV2); vec4 f = texture(folds, UV2); f.rg = mix(f.rg, texture(folds, UV2, 4.8).rg, stands * 0.94); // the shaft comes down along a wall, and every thread of it would throw a shadow
	 vec2 slope = (f.rg - 0.5) * mix(3.2, 1.6, stands); float see = m.b; float proud = f.a; float hem = f.b; vec2 on = vec2(0.0);
	if (loose > 0.5) { m = vec4(0.0, 0.0, 1.0, 0.0); slope = vec2(0.0); see = 0.80 + 0.20 * smoothstep(0.055, 0.12, here.y); proud = 0.5; hem = 0.35; }
	vec2 q = fract(vec2(UV2.x, UV2.y) * 2.0); on = (q - 0.5) * 2.4;                    // where on its own panel
	vec4 far = textureGrad(age, p * 0.13 + 0.31, dx * 0.13, dy * 0.13); vec4 near = textureGrad(age, p * 0.71 + lot, dx * 0.71, dy * 0.71); vec4 fine = textureGrad(age, p * 2.7 + lot.yx, dx * 2.7, dy * 2.7);
	vec4 w = (1.0 - stands) * texture(plan, on_plan(p + (vec2(fine.b, fine.a) - 0.35) * 0.004)); vec4 t = (1.0 - stands) * texture(told, on_plan(p + (vec2(fine.a, fine.b) - 0.35) * 0.004));
	// The weave, which runs as the panel does.
	vec2 u = vec2(dot(p, right), dot(p, down_)) / metres + lot; vec2 ux = vec2(dot(dx, right), dot(dx, down_)) / metres; vec2 uy = vec2(dot(dy, right), dot(dy, down_)) / metres;
	vec3 mean = textureLod(diff, vec2(0.5), 16.0).rgb; vec3 scan = textureGrad(diff, u, ux, uy).rgb / max(mean, vec3(0.004)); vec3 weave = textureGrad(nor, u, ux, uy).xyz * 2.0 - 1.0;

	// Mended: another cloth, laid over it and hemmed.
	float patch_ = smoothstep(0.5 - 0.004, 0.5 + 0.004, t.r) * (1.0 - loose); float seam = patch_ * smoothstep(0.575, 0.565, t.r); float stitch = patch_ * smoothstep(0.010, 0.004, abs(t.r - 0.556)) * step(0.4, fract((p.x + p.y * 1.3) * 62.0));
	slope += patch_ * (1.0 - smoothstep(0.5, 0.53, t.r)) * vec2(0.5); see = mix(see, 0.5 + 0.5 * see, patch_); 

	// What the light did.
	float sun = baked(here, vec3(0.0, 1.0, 0.0), mix(w.b, 0.0, loose), (fine.b - 0.35) * 0.010) * mix(1.0, smoothstep(-0.3, 0.7, flat_.y), loose);
	// A wall had only what the ground threw at it, and what grazed it: most low down, and on whatever bellies out.
	sun = mix(sun, step(20.0, length(here.xz)) * clamp(0.30 + 0.55 * exp(-here.y / 0.7) - slope.y * 0.55 + (far.b - 0.35) * 0.5, 0.0, 0.85), stands);
	float lean = length(slope); float hid = clamp((1.0 - see) * 1.15 + lean * 0.34 + m.a * 0.12 - 0.16, 0.0, 1.0); // a crease that stands on edge had half as much, and the bottom of one none
	float took = sun * (1.0 - 0.24 * hid * (1.0 - patch_)) * mix(1.0, 0.62, patch_ * step(0.4, lot.y));
	float wide = mix(0.86, 1.10, lot.x) * mix(0.90, 1.10, far.b + 0.15);
	vec3 white = colour * mix(vec3(1.0), scan, grain) * mix(0.93, 1.03, lot.x) * mix(vec3(1.0), vec3(1.0, 0.975, 0.925), lot.y * 0.8) * (1.0 - 0.07 * hem);
	white *= 1.0 - 0.17 * m.a * smoothstep(0.2, 0.7, near.b + 0.2); // in a hundred years with no air what came off boots went no further than the next crease
	vec3 brown = mix(tanned, burnt, clamp(took * 1.5 - 0.42 + (far.b - 0.35) * 0.7 + (near.a - 0.35) * 0.35 + (proud - 0.5) * 0.7, 0.0, 1.0)) * mix(vec3(1.0), scan, min(1.0, grain * 1.4)) * wide;
	brown = mix(brown, brown * vec3(0.72, 0.66, 0.60), hem * 0.55);
	vec3 col = mix(white, brown, smoothstep(0.0, 0.34, took)); float r = mix(rough, rough * 0.97, took); float me = 0.0;

	// Its number.
	vec2 at = (on - LABEL.xy) / LABEL.zw + 0.5; 
	if (loose < 0.5 && number >= 0.0 && at.x > 0.12 && at.x < 0.88 && at.y > 0.1 && at.y < 0.9) {
		float k = (at.x - 0.12) / 0.76 * 4.0; float which_ = floor(k); float d = which_ < 1.0 ? floor(lot.x * 4.0) + 1.0 : which_ < 2.0 ? floor(number / 100.0) : which_ < 3.0 ? mod(floor(number / 10.0), 10.0) : mod(number, 10.0);
		vec2 g = vec2((d + clamp(fract(k), 0.03, 0.97)) / 10.0, (at.y - 0.1) / 0.8); float ink = textureGrad(digits, g, dFdx(at) * vec2(0.52, 1.25), dFdy(at) * vec2(0.52, 1.25)).r;
		col = mix(col, vec3(0.055, 0.052, 0.050) + col * 0.10, ink * mix(0.88, 0.42, took) * (0.75 + 0.5 * near.a));
	}
	if (stands > 0.5 && abs(here.x - 36.0) < 0.3) { // Her name, taller than whoever painted it. It has gone from the bottom up, and wherever the cloth stands out.
		vec2 l = (vec2(here.z, here.y) - NAME.xy) / vec2(NAME.z, -NAME.w); if (l.x > 0.0 && l.x < 1.0 && l.y > 0.0 && l.y < 1.0) {
			float ink = textureGrad(letters, NAME_ON.xy + l * NAME_ON.zw, dFdx(l) * NAME_ON.zw, dFdy(l) * NAME_ON.zw).a; float gone = l.y * 0.40 + (proud - 0.5) * 0.55 + (near.b - 0.35) * 0.55 + (fine.b - 0.35) * 0.45 + (far.b - 0.35) * 0.4 - 0.30;
			col = mix(col, mix(vec3(0.040, 0.043, 0.045), col * 0.42, 0.18), ink * smoothstep(0.42, 0.20, gone) * 0.96); }
	}
	// Boots and knees: grey, and only on what stands up.
	float up_ = smoothstep(0.30, 0.75, proud); float trod = w.r * mix(0.45, 1.0, up_) * clamp(0.45 + (near.b - 0.3) * 1.3 + (fine.b - 0.35) * 0.9, 0.0, 1.0);
	trod = max(trod, t.a * 0.40 * up_ * smoothstep(0.25, 0.6, near.b)); col = mix(col, col * vec3(0.44, 0.42, 0.40), trod * 0.92); r = mix(r, 0.62, trod * 0.7);
	float wheel = w.g * mix(0.35, 1.0, up_); col *= 1.0 - 0.45 * wheel;
	col = mix(col, col * vec3(0.40, 0.33, 0.25), t.b * 0.75); // oil, long since gone hard
	// Cord, thread, and the rings they go through.
	vec3 cord_ = mix(vec3(0.46, 0.43, 0.36), vec3(0.23, 0.145, 0.075), sun * 0.85); col = mix(col, cord_ * (0.75 + 0.5 * scan.r), m.g * 0.9); col = mix(col, cord_ * 1.1, stitch * 0.8); col *= 1.0 - 0.10 * seam;
	float ring = m.r * (1.0 - m.g); col = mix(col, mix(vec3(0.50, 0.49, 0.46), vec3(0.30, 0.24, 0.17), sun * 0.7), ring); me = ring * 0.8; r = mix(r, 0.40, ring);

	// Torn: it went where it was tightest, along its threads, and each panel by itself.
	float thin = clamp(1.0 - m.r * 2.0 - m.g - patch_, 0.0, 1.0) * (1.0 - loose) * step(0.0, number);
	vec2 s = vec2(dot(p, right), dot(p, down_)) / 3.2 + lot * 7.3; vec2 sx = vec2(dot(dx, right), dot(dx, down_)) / 3.2; vec2 sy = vec2(dot(dy, right), dot(dy, down_)) / 3.2;
	vec4 k = textureGrad(split, s, sx, sy); float much = smoothstep(0.90, 1.0, sun) * (1.0 - stands) * thin * smoothstep(0.18, 0.46, t.g * 0.72 + lot.y * 0.34) * (1.0 - 0.55 * hem);
	float gap = 0.5 + 0.16 * (1.0 - much); float soft_ = clamp(px / 0.008, 0.02, 0.5); float open_ = smoothstep(gap - soft_, gap + soft_, k.b) * step(0.05, much);
	slope += (k.rg - 0.5) * 2.0 * much * 1.5 * (1.0 - open_); col *= 1.0 - 0.42 * k.a * much * (1.0 - open_); col = mix(col, tanned * 0.95, smoothstep(0.30, 0.55, length(k.rg - 0.5)) * much * 0.55);
	float rim = smoothstep(gap, gap + 0.42, k.b); // the sheet under it lies a finger down: dark along its edges, bright in the middle
	col = mix(col, vec3(0.80, 0.79, 0.765) * mix(0.10, 0.95, rim), open_); me = mix(me, 0.86, open_); r = mix(r, 0.30 + 0.16 * near.b, open_); see = mix(see, 0.25 + 0.75 * rim, open_); slope = mix(slope, (vec2(near.b, near.a) - 0.35) * 0.5, open_);

	col *= mix(1.0, 0.60, struck(here) * smoothstep(0.1, 0.6, dot(out_, vec3(0.0, 1.0, 0.0)) + 0.35 * loose)); // one looks at what the sun is on with an eye that has stopped down for it
	float close = smoothstep(0.0075, 0.0010, px) * (1.0 - open_); // near to, one sees the threads, and that no two took the dirt alike
	slope += weave.xy * vec2(-1.0, 1.0) * bump * 0.9 * close * (1.0 - 0.75 * stands); float nap = dot(textureGrad(diff, u * 0.62 + 0.17, ux * 0.62, uy * 0.62).rgb / max(mean, vec3(0.004)), vec3(0.333));
	col *= clamp(1.0 + close * (1.0 + 0.8 * struck(here)) * ((dot(scan, vec3(0.333)) - 1.0) * 1.45 * (1.0 - 0.7 * stands) + (nap - 1.0) * 0.55 * (1.0 - 0.6 * stands) + (fine.a - 0.35) * 0.52 + (fine.b - 0.35) * 0.42 + (near.a - 0.35) * 0.14), 0.55, 1.3);
	vec3 way = normalize((loose > 0.5 ? flat_ : out_) + along * slope.x + downward * slope.y);
	see = mix(see, mix(1.0, see, 0.68), smoothstep(0.12, 0.45, see) * (1.0 - open_) * (1.0 - loose)); // what stands beside a crease throws light into it
	see *= 1.0 - 0.34 * smoothstep(0.80, 1.0, w.a) * (1.0 - loose);
	NORMAL = normalize((VIEW_MATRIX * vec4(transpose(lies) * way, 0.0)).xyz);
	ALBEDO = col; ROUGHNESS = r; METALLIC = me; SPECULAR = 0.22; AO = see; AO_LIGHT_AFFECT = 0.45;
	vec3 lit = thrown(here, way); IRRADIANCE = vec4(lit, 1.0); RADIANCE = vec4(lit * mix(0.8, 0.26 + 1.3 * smoothstep(0.36, 0.56, near.b * 0.6 + fine.b * 0.4), open_), 1.0); // the sheet has a black sky over it, and gives back the cloth only where it is creased
}
