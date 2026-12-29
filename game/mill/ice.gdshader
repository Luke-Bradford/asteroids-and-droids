shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, diffuse_burley, specular_schlick_ggx;
// Ice as it is found in the dark. Laid down slowly it is clear, and what is behind it is seen bent and a little drowned. Laid down fast it is
// white, for it is full of nothing. How thick it is under each point is had from the picture behind it.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depths : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler3D lumps : filter_linear_mipmap, repeat_enable;

// 0 is glass, 1 is milk.
uniform float white : hint_range(0.0, 1.0) = 0.0;
// How far it stands off what it grew on, in metres; and how uneven that is.
uniform float stands = 0.1;
uniform float uneven : hint_range(0.0, 1.0) = 0.35;
uniform float bends = 0.10;
// What a metre of it takes out of the light. Ice keeps the red.
uniform vec3 drinks = vec3(0.55, 0.22, 0.16);
// A lamp frozen in, in the world, and how bright; and the one that is carried, which shines the way it is looked.
uniform vec4 lamp = vec4(0.0);
uniform vec3 lamp_hue : source_color = vec3(1.0, 0.72, 0.42);
uniform vec4 torch = vec4(0.0);
// How much a clear metre of it hides, and how much of the carried lamp it throws back.
uniform float fogs = 0.10;
uniform float throws = 0.22;
// Blocks of it that somebody is at: where the middle of each is, and how far through the work is. It goes white along the breaks first.
uniform vec4 worked[4];
uniform float block = 0.6;
// 1 is ice in great blocks, that has cracked: a line on its face where each crack comes out, a mottled veil that hangs in from there and thins away,
// and dark clear ice between them.
uniform float cracks : hint_range(0.0, 1.0) = 0.0;

varying vec3 world;
varying vec3 world_n;
// How much is seen bent here: 1, or less where the maker of the mesh says so by the clearness of its corners.
varying float swerves;

float lump(vec3 p) { return texture(lumps, p * 0.31).r * 0.65 + texture(lumps, p * 1.13).r * 0.35; }

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 n = normalize(mat3(MODEL_MATRIX) * NORMAL);
	float e = 0.07; vec3 side = normalize(abs(n.y) < 0.9 ? cross(n, vec3(0, 1, 0)) : cross(n, vec3(1, 0, 0))); vec3 up = cross(side, n);
	// Where it runs out to nothing at its rim is told by the colour of the corners.
	float here = stands * (1.0 + uneven * 2.4 * (lump(p) - 0.5)) * COLOR.r;
	float a = stands * (1.0 + uneven * 2.4 * (lump(p + side * e) - 0.5)); float b = stands * (1.0 + uneven * 2.4 * (lump(p + up * e) - 0.5));
	vec3 bent = normalize(n - side * (a - here) / e - up * (b - here) / e);
	VERTEX += NORMAL * here; NORMAL = normalize(transpose(mat3(MODEL_MATRIX)) * bent); world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; world_n = bent; swerves = COLOR.a;
}

// A crack, met at `at`, so far along the line of sight, on a sheet that lies square to v: a line where it comes out of the face n, and behind that a veil
// that goes in as deep as it got there. `lie` tells one sheet from the next.
float crack(vec3 at, vec3 n, float in_, vec3 v, float slant, float far, float lie) {
	float under = max(0.0, -dot(at - world, n)); vec3 top = at + n * under;
	float is = smoothstep(0.50, 0.58, texture(lumps, top * 0.15 + lie * 0.37).r); if (is <= 0.0) { return 0.0; }
	float goes = mix(0.05, 0.75, smoothstep(0.30, 0.70, texture(lumps, top * 0.41 + lie * 0.23).r)); float veil = pow(max(0.0, 1.0 - under / goes), 1.4);
	float speckled = 0.25 + 0.75 * smoothstep(0.40, 0.66, texture(lumps, at * 2.3 + lie).r) * (0.5 + smoothstep(0.42, 0.62, texture(lumps, at * 7.0).r));
	float line = smoothstep(0.004 + 0.0014 * far, 0.0, abs(slant) * in_);
	return is * (veil * speckled * (0.10 + 0.50 * pow(1.0 - abs(slant), 2.0)) * exp(-in_ * 0.5) + 0.40 * line);
}

// What one lamp in the ice throws along a line of sight into the eye, from o along d for so far.
float haze(vec3 o, vec3 d, float far, vec3 at) {
	vec3 to = at - o; float along = dot(to, d); float off = max(0.14, length(to - d * along)); return (atan((far - along) / off) + atan(along / off)) / off;
}

void fragment() {
	vec3 look = normalize(world - CAMERA_POSITION_WORLD);
	// Small unevenness, from the same lumps, much finer.
	vec3 w = world * 2.6; float c = texture(lumps, w).r; vec3 fine = vec3(texture(lumps, w + vec3(0.02, 0, 0)).r, texture(lumps, w + vec3(0, 0.02, 0)).r, texture(lumps, w + vec3(0, 0, 0.02)).r) - c;
	vec3 n = normalize(normalize(world_n) - fine * mix(0.35, 1.2, white)); vec3 seen = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	// What is lit in clear ice is lit inside it, whichever way its face looks. So a face seen nearly along itself is lit as if it leaned this way.
	NORMAL = normalize(seen + vec3(0.0, 0.0, (1.0 - max(0.0, seen.z)) * (1.0 - white)));

	// How much ice there is behind this point, and what is seen through it.
	float here = -VERTEX.z; vec4 q = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depths, SCREEN_UV).r, 1.0); float deep = max(0.0, -q.z / q.w - here) / max(0.2, -normalize(VERTEX).z);
	// A face looked at along itself would have to show what is not in the picture, so it bends nothing.
	vec2 to = SCREEN_UV - seen.xy * max(0.0, seen.z) * bends * swerves * min(1.0, deep) / max(1.0, here * 0.7);
	// What stands before the ice is not seen through it: near its edge the bend dies away and leaves no torn rim.
	vec4 r = INV_PROJECTION_MATRIX * vec4(to * 2.0 - 1.0, texture(depths, to).r, 1.0); float past = -r.z / r.w - here; float bent = smoothstep(0.0, 0.12 + 0.02 * here, past); to = mix(SCREEN_UV, to, bent); deep = mix(deep, max(0.0, past) / max(0.2, -normalize(VERTEX).z), bent);
	deep = min(deep, 14.0);

	// Old breaks in it: flat veils at a few slants, each only here and there, brightest seen edge on. And bubbles in strings, the way it grew.
	float flaws = 0.0; const vec3 LIES[4] = {vec3(0.83, 0.31, 0.46), vec3(-0.52, 0.68, 0.52), vec3(0.22, -0.40, 0.89), vec3(-0.71, -0.15, 0.69)}; const vec3 CUTS[4] = {vec3(0.21, 0.10, 0.97), vec3(-0.27, 0.93, 0.25), vec3(0.15, -0.62, 0.77), vec3(0.62, 0.46, 0.63)};
	for (int k = 0; k < 4; k++) {
		vec3 v = cracks > 0.0 ? CUTS[k] : LIES[k]; float slant = dot(look, v); float every = 0.62 + 0.23 * float(k); float warp = (texture(lumps, world * 0.17 + float(k) * 0.29).r - 0.5) * (0.35 + 0.35 * cracks);
		float d = mod((every - mod(dot(world, v) + warp, every)) * sign(slant) + (slant < 0.0 ? every : 0.0), every) / max(0.08, abs(slant)); if (d > deep) { continue; }
		vec3 at = world + look * d;
		if (cracks > 0.0) { flaws += crack(at, normalize(world_n), d, v, slant, here, float(k) + 7.0 * floor((dot(at, v) + warp) / every + 0.5)); continue; }
		float patchy = smoothstep(0.58, 0.68, texture(lumps, at * 0.33 + float(k) * 0.41).r); float grain = texture(lumps, at * vec3(2.2, 0.7, 2.2)).r;
		flaws += patchy * (0.10 + 0.55 * pow(1.0 - abs(slant), 3.0)) * smoothstep(0.30, 0.75, grain) * exp(-d * 0.5);
	}
	for (int k = 0; k < 3; k++) { float d = 0.05 + 0.17 * float(k); if (d > deep) { break; } vec3 at = world + look * d; flaws += smoothstep(0.76, 0.86, texture(lumps, at * vec3(6.1, 1.9, 5.3) + float(k) * 0.3).r) * smoothstep(0.56, 0.72, texture(lumps, at * 0.27 + 0.7).r) * 0.22; }
	float broken = 0.0;
	for (int k = 0; k < 4; k++) {
		if (worked[k].w <= 0.0) { continue; }
		vec3 off = abs(world - worked[k].xyz); float edge = block * 0.5 - max(off.x, max(off.y, off.z)) + (texture(lumps, world * 3.1).r - 0.5) * 0.09; float two = block * 0.5 - (off.x + off.y + off.z - max(off.x, max(off.y, off.z)) - min(off.x, min(off.y, off.z)));
		broken = max(broken, smoothstep(-0.03, 0.02, edge) * (smoothstep(0.02 + 0.30 * worked[k].w, 0.0, abs(two) + 0.10 * texture(lumps, world * 7.0).r) * 0.75 * smoothstep(0.0, 0.25, worked[k].w) + 0.25 * worked[k].w));
	}
	flaws += broken * 1.6;
	// Its face: hazed a little where it meets the steel.
	float face = 0.0;
	if (cracks > 0.0) { face = cracks * (0.03 + 0.10 * pow(1.0 - swerves, 1.6) * smoothstep(0.32, 0.62, lump(world * 2.3)));
		// Close to the lamp in it the haze would be lit like a sheet of paper.
		if (lamp.w > 0.0) { face *= smoothstep(0.4, 2.2, distance(world, lamp.xyz)); } }
	float milk = 1.0 - (1.0 - white) * (1.0 - clamp(flaws * 0.8, 0.0, 0.75)); float hides = 1.0 - exp(-deep * mix(fogs, 46.0, white * white)) * (1.0 - clamp(flaws * 0.55, 0.0, 0.7));
	milk = max(milk, face * 1.6); hides = 1.0 - (1.0 - hides) * (1.0 - face);
	vec3 behind = textureLod(screen, to, mix(0.0, 5.0, clamp(white * 1.6, 0.0, 1.0)) + min(1.6, deep * 0.25)).rgb * exp(-drinks * deep);

	vec3 glow = vec3(0.0); float thick = mix(0.045, 0.5, white);
	if (lamp.w > 0.0) { glow += lamp_hue * lamp.w * thick * haze(world, look, deep, lamp.xyz) * exp(-drinks * distance(world, lamp.xyz) * 0.8); }
	if (torch.w > 0.0) { float t = distance(world, torch.xyz); glow += torch.w * thick * throws * (1.0 - exp(-deep * 1.3)) / (1.0 + t * t * 0.35) * vec3(0.80, 0.93, 1.0) * smoothstep(0.72, 0.98, dot(look, normalize(-(INV_VIEW_MATRIX[2].xyz)))); }

	ALBEDO = mix(vec3(0.0), vec3(0.80, 0.84, 0.87), hides * mix(0.12, 1.0, milk)); ROUGHNESS = mix(0.10, 0.62, white) + 0.12 * c; SPECULAR = 0.32; METALLIC = 0.0;
	EMISSION = behind * (1.0 - hides) + glow; BACKLIGHT = vec3(0.10, 0.13, 0.15) * white; ALPHA = 1.0;
}
