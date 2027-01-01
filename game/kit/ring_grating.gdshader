shader_type spatial;
render_mode cull_disabled;
#include "res://kit/ring.gdshaderinc"
// The weigh house's porch (GuardSheet in tools/blender/ring_guard.py) from far enough off that nothing shows between its bars. Every bar is reckoned and
// none is sampled, so that it can neither crawl nor flicker; and one sees through it as much as one would, down between the bars or not at all from the side.
uniform vec3 steel : source_color = vec3(0.4);
uniform sampler2D grime : repeat_enable, filter_linear_mipmap_anisotropic;
const vec2 BAR = vec2(0.095, 0.014); const float TALL = 0.032; // from one to the next, how wide, how deep: they lie along z
const vec2 ROD = vec2(0.299, 0.012);
varying vec3 spot; varying vec3 there;
void vertex() { spot = VERTEX; there = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float upto(float x, vec2 of) { return floor(x / of.x) * of.y + min(mod(x, of.x), of.y); }
float share(float x, vec2 of) { float w = max(fwidth(x), 1e-4); x += of.y * 0.5; return clamp((upto(x + w * 0.5, of) - upto(x - w * 0.5, of)) / w, 0.0, 1.0); }
void fragment() {
	vec3 to = normalize(CAMERA_POSITION_WORLD - there); float steep = max(abs(to.y), 0.02);
	float top = 1.0 - (1.0 - share(spot.x, BAR)) * (1.0 - share(spot.z, ROD));
	float side = clamp(TALL * abs(to.x) / steep / BAR.x, 0.0, 1.0) * (1.0 - top); float worn = texture(grime, there.xz * vec2(0.23, 0.17)).r;
	float much = top + side; vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz) * (FRONT_FACING ? 1.0 : -1.0);
	ALBEDO = steel * mix(0.55, 1.0, worn) * mix(1.0, 0.45, side / max(much, 0.01)); ALPHA = much; METALLIC = 0.3; ROUGHNESS = 0.6; SPECULAR = 0.4;
	if (!FRONT_FACING) NORMAL = -NORMAL;
	IRRADIANCE = vec4(thrown(there - ground, n), 1.0);
}
