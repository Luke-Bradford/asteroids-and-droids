// The ground of the Parasol, cloth and steel alike: what its light is (shaft.gdshaderinc), and what tools/parasol_plan.py says a hundred years did to
// each hand's breadth of it. Every length is metres from the foot of her stem, so that one line, or the arc, runs on from the one to the other.
#define OWN_AIR
#include "res://kit/air.gdshaderinc"
#include "res://kit/shaft.gdshaderinc"
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic; // chips, scratches, blotches, what has run down
uniform sampler2D marks : repeat_disable, filter_linear_mipmap_anisotropic;
uniform sampler2D plan : repeat_disable, filter_linear_mipmap_anisotropic; // boots, wheels, kept from the light, near an edge
uniform sampler2D told : repeat_disable, filter_linear_mipmap_anisotropic; // mended, torn, spilled, hands
uniform sampler2D feet : repeat_disable, filter_linear_mipmap_anisotropic, hint_default_white; // what stands on it keeps light off its own foot: tools/parasol_feet.py
uniform vec3 colour = vec3(0.6);
uniform float metres = 0.5;
uniform float rough = 0.9;
uniform float bump = 1.0;
uniform float grain = 1.0;
instance uniform float which = 0.0;
varying vec3 pos;
varying vec3 nrm;
const vec4 PLAN = vec4(-9.0, -26.0, 45.0, 48.0);

vec2 lot2(float k) { return fract(sin(vec2(k * 127.1 + 3.7, k * 311.7 + 9.2)) * 43758.5453); }
vec2 on_plan(vec2 p) { return (p - PLAN.xy) / PLAN.zw; }
float foot(vec2 p) { float a = texture(feet, on_plan(p)).r; return max(a * sqrt(a), 0.26 + 0.2 * a); }
// And of the sun, where that lies on it: how much is left under what stands or is stretched over it.
float under(vec3 p) { float a = texture(feet, on_plan(p.xz)).g; return mix(1.0, mix(0.14, 1.0, a * a), struck(p)); }
// The edge between what the light had and what it did not is as sharp as cloth lets it be. `kept`: the plan's own shape of what stood there. What stood there
// and was moved since has had the light since.
float baked(vec3 p, vec3 n, float kept, float stray) { return sunned(p + vec3(stray, 0.0, stray), n) * (1.0 - smoothstep(0.48, 0.52, kept) * mix(0.84, 1.0, smoothstep(0.72, 0.82, kept))); }
