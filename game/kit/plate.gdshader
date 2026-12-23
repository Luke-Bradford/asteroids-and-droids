shader_type spatial;
render_mode cull_disabled;
// Industrial paint over steel, laid on by position so a part of any size fits. Chips show
// the metal, edges are worn bright, rust weeps down from the chips, dust lies on top.
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grime : repeat_enable, filter_linear_mipmap;
uniform vec3 paint : source_color = vec3(0.6);
uniform float metres = 2.0;
uniform float gloss = 0.5;
uniform float metal = 0.0;
uniform float bump = 0.6;
uniform float chips = 0.35;
uniform float worn = 0.0;      // 1 on bevels: nearly all bare metal
uniform float dirt = 0.6;
uniform float filth = 0.0;     // ore dust: thick on ledges, caked round the foot of things
uniform bool in_world = true;
varying vec3 pos; varying vec3 nrm; varying float tone;
void vertex() {
	pos = in_world ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX;
	nrm = in_world ? normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz) : NORMAL;
	tone = fract(sin(dot(MODEL_MATRIX[3].xyz, vec3(12.99, 78.23, 37.72))) * 43758.5);
}
vec3 tri_d(vec3 p, vec3 w) { return texture(diff, p.zy).rgb * w.x + texture(diff, p.xz).rgb * w.y + texture(diff, p.xy).rgb * w.z; }
vec3 tri_a(vec3 p, vec3 w) { return texture(arm, p.zy).rgb * w.x + texture(arm, p.xz).rgb * w.y + texture(arm, p.xy).rgb * w.z; }
vec3 tri_g(vec3 p, vec3 w) { return texture(grime, p.zy).rgb * w.x + texture(grime, p.xz).rgb * w.y + texture(grime, p.xy).rgb * w.z; }
void fragment() {
	vec3 n = normalize(nrm) * (FRONT_FACING ? 1.0 : -1.0); vec3 w = pow(abs(n), vec3(8.0)); w /= w.x + w.y + w.z; vec3 p = pos / metres;
	float lum = dot(tri_d( p, w), vec3(0.33)); vec3 a = tri_a( p, w);
	vec2 bx = texture(nor, p.zy).xy * 2.0 - 1.0; vec2 by = texture(nor, p.xz).xy * 2.0 - 1.0; vec2 bz = texture(nor, p.xy).xy * 2.0 - 1.0;
	vec3 bent = normalize(n + (vec3(0.0, bx.y, bx.x) * w.x + vec3(by.x, 0.0, by.y) * w.y + vec3(bz.x, bz.y, 0.0) * w.z) * bump);
	float broad = tri_g( pos * 0.09, w).r; float mid = tri_g( pos * 0.42 + 1.7, w).r; float fine = tri_g( pos * 1.9 + 3.7, w).r;
	float upright = 1.0 - smoothstep(0.3, 0.75, abs(n.y)); float ledge = smoothstep(0.6, 0.95, n.y);
	vec3 col = paint * mix(0.82, 1.16, smoothstep(0.1, 0.6, lum)) * mix(0.93, 1.05, tone);
	float r = mix(1.0 - gloss, 1.0, a.g * 0.35); float m = metal;
	// Paint gone: metal where it is rubbed, rust where it is not.
	float bare = smoothstep(0.70 - chips * 0.18, 0.74 - chips * 0.18, fine * 0.55 + mid * 0.5);
	bare = max(bare, worn * smoothstep(0.34, 0.50, fine * 0.6 + mid * 0.4));
	vec3 steel = vec3(0.50, 0.49, 0.47) * (0.65 + lum * 0.6); vec3 rust = mix(vec3(0.19, 0.085, 0.038), vec3(0.30, 0.15, 0.07), fine);
	float rusty = smoothstep(0.42, 0.62, broad * 0.6 + fine * 0.4);
	col = mix(col, mix(steel, rust, rusty), bare); r = mix(r, mix(0.38, 0.88, rusty), bare); m = mix(m, mix(0.9, 0.1, rusty), bare);
	// Rust and oil that has run down.
	float across = mix(pos.x, pos.z, step(abs(n.z), abs(n.x)));
	float run = texture(grime, vec2(across * 1.3, pos.y * 0.035 + 0.3)).r * 0.65 + texture(grime, vec2(across * 0.31 + 0.5, pos.y * 0.02)).r * 0.45;
	float streak = smoothstep(0.60, 0.82, run) * upright * dirt;
	col = mix(col, col * vec3(0.50, 0.38, 0.28), streak * 0.8); r = mix(r, 0.85, streak * 0.4);
	float soil = clamp(smoothstep(0.42, 0.90, broad * 0.85 + mid * 0.2), 0.0, 1.0) * dirt;
	col *= mix(vec3(1.0), vec3(0.58, 0.54, 0.50), soil); r = mix(r, 0.9, soil * 0.4);
	float dust = ledge * smoothstep(0.25, 0.85, broad * 0.75 + mid * 0.25) * dirt;
	col = mix(col, vec3(0.26, 0.24, 0.215), dust * 0.6); r = mix(r, 0.97, dust * 0.7); m *= 1.0 - dust * 0.7;
	// Soot high up, muck from the deck upward, ore dust on every ledge, handprints of a century.
	float foot = in_world ? smoothstep(3.2, 0.0, pos.y + (mid - 0.5) * 3.0) * step(-0.4, pos.y) : 0.3;
	float cake = clamp(foot * 0.75 * upright + smoothstep(0.36, 0.62, broad * 0.55 + mid * 0.45) * 0.75 + streak * 0.6, 0.0, 1.0) * filth;
	col = mix(col, col * vec3(0.30, 0.235, 0.19) + vec3(0.018, 0.011, 0.007), cake * 0.88); r = mix(r, 0.93, cake * 0.75); m *= 1.0 - cake * 0.8;
	float lay = ledge * smoothstep(0.22, 0.55, broad * 0.5 + mid * 0.35 + fine * 0.15) * filth;
	col = mix(col, vec3(0.20, 0.135, 0.098) * (0.75 + fine * 0.5), lay * 0.85); r = mix(r, 1.0, lay); m *= 1.0 - lay; bent = normalize(mix(bent, n + (vec3(fine, mid, broad) - 0.5) * 0.35, lay));
	// Wet on the deck, here and there.
	float wet = in_world ? ledge * smoothstep(0.56, 0.80, broad * 0.85 + mid * 0.18) * (1.0 - smoothstep(0.03, 0.12, abs(pos.y))) : 0.0;
	col *= 1.0 - wet * 0.6; r = mix(r, 0.05, wet); m = mix(m, 0.0, wet); bent = normalize(mix(bent, n, wet));
	NORMAL = normalize((VIEW_MATRIX * (in_world ? vec4(bent, 0.0) : MODEL_MATRIX * vec4(bent, 0.0))).xyz);
	ALBEDO = col; ROUGHNESS = clamp(r, 0.04, 1.0); METALLIC = m; AO = a.r; AO_LIGHT_AFFECT = 0.25;
}
