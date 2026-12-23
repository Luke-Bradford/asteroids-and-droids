shader_type spatial;
render_mode cull_disabled;
// Satin paint over steel, laid on by position so a part of any size fits. The model says where
// paint would really go: COLOR.r is how open a spot is to the room, COLOR.g how far it stands
// out as an edge, COLOR.b a number for each separate part. Rust is a scan of rust, not noise.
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
uniform float filth = 0.0;     // ore dust: thick on ledges, caked round the foot of things
uniform bool in_world = true;
varying vec3 pos; varying vec3 nrm; varying vec3 made; varying float mirrored;
void vertex() {
	pos = in_world ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX;
	nrm = in_world ? normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz) : NORMAL;
	mirrored = sign(determinant(mat3(MODEL_MATRIX))); made = COLOR.rgb; made.b = fract(made.b + sin(dot(MODEL_MATRIX[3].xyz, vec3(12.99, 78.23, 37.72))) * 43.7);
}
vec3 tri_d(vec3 p, vec3 w) { return texture(diff, p.zy).rgb * w.x + texture(diff, p.xz).rgb * w.y + texture(diff, p.xy).rgb * w.z; }
vec3 tri_a(vec3 p, vec3 w) { return texture(arm, p.zy).rgb * w.x + texture(arm, p.xz).rgb * w.y + texture(arm, p.xy).rgb * w.z; }
vec3 tri_r(vec3 p, vec3 w) { return texture(rusted, p.zy).rgb * w.x + texture(rusted, p.xz).rgb * w.y + texture(rusted, p.xy).rgb * w.z; }
vec3 tri_g(vec3 p, vec3 w) { return texture(grime, p.zy).rgb * w.x + texture(grime, p.xz).rgb * w.y + texture(grime, p.xy).rgb * w.z; }
void fragment() {
	vec3 n = normalize(nrm) * (FRONT_FACING ? mirrored : -mirrored); vec3 w = pow(abs(n), vec3(8.0)); w /= w.x + w.y + w.z; vec3 p = pos / metres;
	float open = made.r; float shut = 1.0 - open; float rim = made.g;
	vec3 scan = tri_d(p, w); float lum = dot(scan, vec3(0.33)); vec3 a = tri_a(p, w);
	vec2 bx = texture(nor, p.zy).xy * 2.0 - 1.0; vec2 by = texture(nor, p.xz).xy * 2.0 - 1.0; vec2 bz = texture(nor, p.xy).xy * 2.0 - 1.0;
	vec3 bent = normalize(n + (vec3(0.0, bx.y, bx.x) * w.x + vec3(by.x, 0.0, by.y) * w.y + vec3(bz.x, bz.y, 0.0) * w.z) * bump);
	float broad = tri_g(pos * 0.07, w).r; float fine = tri_g(pos * 1.3 + 1.7, w).r;
	vec3 rs = tri_r(pos * 0.85 + made.b * 7.0, w); float speck = clamp((rs.r - rs.b) * 1.9, 0.0, 1.0);
	float upright = 1.0 - smoothstep(0.3, 0.75, abs(n.y)); float ledge = smoothstep(0.6, 0.95, n.y);
	float painted = step(-0.5, chips);
	// Paint: one colour, barely uneven, with the scan's own scuffs in how it shines.
	vec3 col = paint * mix(0.93, 1.06, made.b) * mix(0.90, 1.10, smoothstep(0.05, 0.55, lum)) * mix(0.95, 1.04, broad);
	float r = (1.0 - gloss) * mix(0.72, 1.30, a.g) + (fine - 0.5) * 0.12; float m = metal;
	// Rubbed to bright steel along edges, more where the scan is scuffed.
	float grit = tri_g(pos * 4.3 + 3.1, w).r;
	float rub = smoothstep(0.66, 0.94, rim * (0.62 + worn * 0.3 + chips * 0.35) + (grit - 0.5) * 0.7 + (lum - 0.25) * 0.35) * painted * open * (1.0 - metal * 0.8);
	// Rust starts at edges and in corners that hold water, and only then on the flat.
	float hold = max(0.0, shut - 0.25) * 0.55 + rim * 0.20; float rot = smoothstep(0.0, 0.22, speck - (1.02 - chips * 0.55 - hold - (broad - 0.5) * 0.7)) * painted;
	vec3 steel = vec3(0.52, 0.51, 0.49) * mix(0.75, 1.1, lum); vec3 rust = rs * vec3(0.50, 0.36, 0.30);
	col = mix(col, steel, rub); r = mix(r, 0.34, rub); m = mix(m, 0.92, rub);
	col = mix(col, rust, rot); r = mix(r, 0.90, rot); m = mix(m, 0.05, rot);
	// What has run down from above: narrow, faint, broken up.
	float across = mix(pos.x, pos.z, step(abs(n.z), abs(n.x)));
	float run = texture(grime, vec2(across * 2.3, pos.y * 0.05 + 0.3)).r * 0.6 + texture(grime, vec2(across * 0.41 + 0.5, pos.y * 0.03)).r * 0.5;
	float streak = smoothstep(0.62, 0.86, run) * upright * dirt * painted; col *= mix(vec3(1.0), vec3(0.62, 0.50, 0.40), streak * 0.6); r = mix(r, 0.75, streak * 0.4);
	// Dirt lives in corners and round the foot of things.
	float crud = smoothstep(0.22, 0.75, shut + (fine - 0.5) * 0.45) * dirt; col = mix(col, col * vec3(0.30, 0.25, 0.21), crud * 0.9); r = mix(r, 0.92, crud * 0.7); m *= 1.0 - crud * 0.6;
	float dust = ledge * clamp(smoothstep(0.1, 1.0, broad) * 0.5 + shut * 0.8 + (grit - 0.5) * 0.2, 0.0, 1.0) * dirt; col = mix(col, vec3(0.30, 0.275, 0.245), dust * 0.40); r = mix(r, 0.96, dust * 0.6); m *= 1.0 - dust * 0.6;
	// The works: ore dust up from the deck and on every ledge.
	float foot = in_world ? smoothstep(2.2, 0.0, pos.y + (fine - 0.5) * 1.2) * step(-0.4, pos.y) : 0.25;
	float cake = clamp(foot * 0.55 * upright + shut * 0.7 + streak * 0.35, 0.0, 1.0) * filth; col = mix(col, col * vec3(0.34, 0.27, 0.22) + vec3(0.016, 0.010, 0.006), cake * 0.85); r = mix(r, 0.93, cake * 0.7); m *= 1.0 - cake * 0.8;
	float lay = ledge * clamp(0.10 + smoothstep(0.15, 0.95, broad) * 0.55 + shut * 0.9 + (grit - 0.5) * 0.25 - lum * 0.35, 0.0, 1.0) * filth; col = mix(col, vec3(0.17, 0.125, 0.095) * (0.85 + grit * 0.3), lay * 0.85); r = mix(r, 1.0, lay); m *= 1.0 - lay; bent = normalize(mix(bent, n + (vec3(fine, broad, lum) - 0.5) * 0.3, lay * 0.8));
	NORMAL = normalize((VIEW_MATRIX * (in_world ? vec4(bent, 0.0) : MODEL_MATRIX * vec4(bent, 0.0))).xyz);
	ALBEDO = col; ROUGHNESS = clamp(r, 0.08, 1.0); METALLIC = m; AO = a.r * mix(0.25, 1.0, open); AO_LIGHT_AFFECT = 0.35;
}
