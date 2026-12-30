shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// The hem of the front skin, where it has let go of its rim and hangs out in the sun: brown, creased, and with the metal gone from it, so that from
// behind one sees the light come through. UV: metres along the rim, and how far out, nothing to one. UV2.x: how long it is here.
uniform sampler2D grime : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float sun = 9.0;
#include "res://kit/parasol_crumple.gdshaderinc"
varying vec3 looks;
void vertex() { looks = NORMAL; }
void fragment() {
	vec2 at = vec2(UV.x, UV.y * UV2.x); float a = texture(grime, at * 0.11).r; float b = texture(grime, at * vec2(0.31, 0.47) + 0.3).r; float c = texture(grime, at * vec2(1.7, 0.6) + 0.7).r;
	vec4 p1 = crumpled(at * vec2(1.3, 1.9)); vec4 p2 = crumpled(at * vec2(4.6, 3.7) + p1.xy * 3.0); float seen = smoothstep(0.35, 0.05, max(fwidth(at.x), fwidth(at.y))); float fold = max(p1.w, p2.w * 0.6) * seen; float piece = mix(0.5, p1.z * 0.6 + p2.z * 0.4, seen); float edge = (1.0 - UV.y) * UV2.x + (a - 0.55) * 1.3 + (c - 0.5) * 0.5; float px = fwidth(edge) + 0.001;
	vec3 n = normalize(looks); float into = abs(n.y); vec3 eye = normalize((inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz - (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz); float front = step(0.0, dot(n, eye) * sign(n.y));
	vec3 lit = vec3(0.46, 0.275, 0.145) * mix(0.35, 1.7, piece) * mix(0.8, 1.2, a) * (1.0 - 0.45 * fold); vec3 come = vec3(0.52, 0.295, 0.13) * mix(0.35, 1.0, smoothstep(0.25, 0.75, b)) * mix(0.35, 1.5, piece) * (1.0 - 0.7 * fold) * 0.7;
	ALBEDO = mix(come, lit, front) * vec3(1.0, 0.95, 0.88) * sun * (0.15 + 0.85 * into); ALPHA = smoothstep(-px, px, edge) * smoothstep(0.0, 0.05, UV2.x - 0.12);
}
