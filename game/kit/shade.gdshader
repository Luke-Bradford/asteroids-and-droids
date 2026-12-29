shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
// One of the five skins of the Parasol's shade, from behind: film a fortieth of a millimetre thick with bright metal on it, folded small once,
// unfolded, and pulled at by fifteen booms ever since. It throws back what is under it, broken up in its creases.
#include "res://kit/shade_form.gdshaderinc"
instance uniform float layer = 0.0; // 0 is the one nearest the deck. Those in front of it come a little further into the tear, each one
varying vec2 at;
varying vec3 stands;
varying float at_y;

void vertex() { at = VERTEX.xz; at_y = VERTEX.y; stands = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	float r = length(at); float bare = left_(at); float jag = ragged(at + layer * 7.3);
	float d = bare + jag * (0.6 + 0.25 * layer) + layer * 0.055;
	if (d < 0.0) discard;
	float a = atan(at.y, at.x); float px = max(fwidth(at.x), fwidth(at.y)); vec2 o = at / max(r, 0.01);
	// Creases of four sizes; each is let go of before it is finer than a pixel, and what is lost goes into how rough it looks.
	float f1 = 1.0 - smoothstep(0.25, 0.7, px * 0.55 * 2.0); float f2 = 1.0 - smoothstep(0.25, 0.7, px * 1.7 * 2.0); float f3 = 1.0 - smoothstep(0.25, 0.7, px * 5.9 * 2.0); float f4 = 1.0 - smoothstep(0.25, 0.7, px * 21.0 * 2.0);
	vec2 bent = at + (vec2(swell(at * 0.8 + layer).z, swell(at * 0.8 + 31.0).z) - 0.5) * 0.22; vec2 u1 = mat2(vec2(0.86, 0.51), vec2(-0.51, 0.86)) * bent; vec2 u2 = mat2(vec2(0.31, 0.95), vec2(-0.95, 0.31)) * bent;
	vec3 c1 = crumpled(u1 * vec2(0.55, 0.36) + layer * 3.0); vec3 c2 = crumpled(u2 * vec2(1.7, 1.2) + 7.0 + layer * 5.0); vec3 c3 = f3 > 0.0 ? crumpled(u1 * 5.9 + 3.0) : vec3(0.0, 0.0, 1.0); vec3 c4 = f4 > 0.0 ? crumpled(u2 * 21.0) : vec3(0.0, 0.0, 1.0);
	vec3 s1 = swell(at * 0.33 + 11.0); vec3 s2 = swell(at * 1.3 + 4.0);
	// Between two booms it hangs slack, and off each of them small folds run out.
	float bay = fract(a * 15.0 / TAU) - 0.5; float off = abs(bay) * TAU / 15.0 * r; // metres from the middle of a bay; booms stand at the halves
	float by_boom = 0.5 * TAU / 15.0 * r - off; vec2 along = o; vec2 cross_ = vec2(-o.y, o.x);
	float ribs = sin(r * 5.3 + swell(at * 0.5).z * 7.0) * exp(-by_boom / 0.9) * f2;
	vec2 slope = s1.xy * 0.13 + s2.xy * 0.07 * f2 + c1.xy * 0.075 * f1 + c2.xy * 0.090 * f2 + c3.xy * 0.060 * f3 + c4.xy * 0.040 * f4 + along * ribs * 0.22 + cross_ * sin(bay * TAU) * -0.10;
	// Where the tear has been drawn together it is all pleats, that run in to the seam.
	float shut = smoothstep(0.03, -0.15, r - mix(in_, out_, laced)) * step(in_ - 0.4, r) * smoothstep(wide * 1.25, wide * 0.8, abs(a)) * step(0.001, laced); float lat = at.y;
	float pleat = r * 3.4 + swell(vec2(r * 1.3, sign(lat) * 4.0)).z * 3.0 + lat * 0.12; float gather = shut * (0.35 + 0.65 * exp(-abs(lat) / 1.6));
	slope += vec2(cos(pleat * TAU), 0.0) * 0.50 * gather * (1.0 - smoothstep(0.25, 0.8, px * 3.4 * 3.0)) + vec2(0.0, -sign(lat)) * 0.45 * shut * exp(-abs(lat) / 0.35);
	vec3 n = normalize(vec3(slope.x, -1.0, slope.y)); float under = step((inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).y, at_y); if (under < 0.5) n = -n; // she may lie any way up, seen from the ship
	vec3 nw = normalize((MODEL_MATRIX * vec4(n, 0.0)).xyz); NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	float crease = max(max(smoothstep(0.03, 0.0, c1.z) * f1, smoothstep(0.05, 0.0, c2.z) * 0.8 * f2), smoothstep(0.07, 0.0, c3.z) * 0.5 * f3);
	// Seams, where one width of film was welded to the next, and tape over the worst of them.
	float seam = abs(fract(r / 6.0) - 0.5) * 6.0; float line = smoothstep(0.018 + px, 0.012, seam) * (1.0 - smoothstep(0.02, 0.10, px)); float band = smoothstep(0.075 + px, 0.065, seam) * (1.0 - smoothstep(0.05, 0.3, px));
	// Brown toward the tear, and more so in the skins in front.
	float sun_ = smoothstep(3.2 + layer * 1.6, 0.0, bare + (swell(at * 0.9).z - 0.5) * 2.6 + (swell(at * 3.7).z - 0.5) * 0.9) * (0.75 + 0.06 * layer);
	vec3 film = mix(vec3(0.66, 0.655, 0.64), vec3(0.40, 0.29, 0.19), sun_) * (1.0 - 0.05 * crease) * (0.90 + 0.18 * swell(at * 0.23).z) * mix(1.0, 0.72, band) * mix(1.0, 0.45, line);
	ALBEDO = film; METALLIC = mix(0.92, 0.55, sun_); float lost = 0.075 * (1.0 - f1) + 0.09 * (1.0 - f2) + 0.075 * (1.0 - f3) + 0.045 * (1.0 - f4); ROUGHNESS = clamp(0.17 + lost * 1.4 + 0.15 * sun_ + 0.10 * band, 0.05, 1.0); SPECULAR = 0.5;
	// What it mirrors: her deck, and on it the lit place.
	vec3 see = normalize(stands - CAMERA_POSITION_WORLD); vec3 back = reflect(see, nw); vec3 turned_back = normalize((inverse(MODEL_MATRIX) * vec4(back, 0.0)).xyz);
	vec3 seen = mirrored(at, turned_back, 60.0, 60.0 * (0.10 + lost * 1.7)) * under;
	// The deck lights all of it a little, whichever way it leans.
	EMISSION = film * (seen * mix(0.80, 0.35, sun_) + thrown_up(at, 60.0) * under * clamp(0.75 + 2.4 * dot(slope, vec2(0.5, 0.3)), 0.20, 2.0) );
	// Its edge is lit from in front, and the light comes a little way into so thin a thing.
	float thin = exp(-max(d, 0.0) / (0.010 + 0.006 * layer)) * smoothstep(0.30, 0.72, swell(at * 2.9 + layer * 3.0).z * 0.6 + swell(at * 13.0 + layer).z * 0.4) * 1.3 * step(bare, 0.4) * step(r, over - 1.0); EMISSION += SUN * bright * BURNT * thin * 1.1;
	// And by the needle's holes along the seam, a thread of sun.
	float chink = smoothstep(0.012 + px * 0.5, 0.004, abs(lat + (swell(vec2(r * 2.2, 1.0)).z - 0.5) * 0.12)) * smoothstep(0.56, 0.70, swell(vec2(r * 6.5, 9.0)).z) * shut; EMISSION += SUN * bright * chink * 0.55 * under * (1.0 - smoothstep(0.02, 0.10, px));
	IRRADIANCE = vec4(vec3(0.006), 1.0); RADIANCE = vec4(vec3(0.0), 1.0); AO = 1.0 - 0.15 * crease;
}
