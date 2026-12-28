shader_type spatial;
render_mode cull_disabled;
// Open grating from far enough off that nothing shows between its bars (MillRock._grates): bright tops, and the dark sides of the next one. How
// much of each lies under a point of the screen is worked out and not sampled, so it can neither crawl nor flicker. In metres of the panel.
uniform vec3 steel : source_color = vec3(0.6);
uniform vec3 dark : source_color = vec3(0.1);
uniform sampler2D grime : repeat_enable, filter_linear_mipmap_anisotropic;
const vec2 BAR = vec2(0.095, 0.014);    // from one to the next, and how wide
const vec2 ROD = vec2(0.300, 0.016);
const float FIRST = -0.970;             // where the panel begins along the deck, and each row out from the hull
const vec2 ROWS = vec2(2.610, 4.310);
const vec3 SIDES = vec3(0.050, 0.049, 0.045);  // the sides of the bars and what lies on them, that is all one sees of it from a way off
varying vec3 spot; varying vec3 there;
void vertex() { spot = VERTEX; there = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float upto(float x, vec2 of) { return floor(x / of.x) * of.y + min(mod(x, of.x), of.y); }
float share(float x, vec2 of) { float w = max(fwidth(x), 1e-4); x += of.y * 0.5; return clamp((upto(x + w * 0.5, of) - upto(x - w * 0.5, of)) / w, 0.0, 1.0); }
void fragment() {
	float bar = share(spot.x - FIRST, BAR); float rod = share(spot.z - (spot.z < 4.28 ? ROWS.x : ROWS.y), ROD) * 0.5; float much = 1.0 - (1.0 - bar) * (1.0 - rod);
	float worn = texture(grime, there.xz * vec2(0.23, 0.17)).r;
	vec3 under = mix(dark, SIDES, smoothstep(4.0, 22.0, length(VERTEX)));
	ALBEDO = mix(under, steel * mix(0.55, 1.0, worn), much); METALLIC = 0.8 * much; ROUGHNESS = mix(0.9, mix(0.62, 0.42, worn), much); SPECULAR = 0.5 * much;
	if (!FRONT_FACING) NORMAL = -NORMAL;
}
