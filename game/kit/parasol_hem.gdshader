shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// The hem of the front skin, where it has let go of its rim and hangs out in the sun: brown, creased, and with the metal gone from it, so that from
// behind one sees the light come through. UV: metres along the rim, and how far out, nothing to one. UV2.x: how long it is here.
uniform sampler2D grime : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float sun = 9.0;
varying vec3 looks;
void vertex() { looks = NORMAL; }
void fragment() {
	vec2 at = vec2(UV.x, UV.y * UV2.x); float a = texture(grime, at * 0.11).r; float b = texture(grime, at * vec2(0.31, 0.47) + 0.3).r; float c = texture(grime, at * vec2(1.7, 0.6) + 0.7).r;
	vec2 g = vec2(dFdx(b), dFdy(b)); float fold = smoothstep(0.06, 0.0, abs(b - 0.5)) + smoothstep(0.05, 0.0, abs(a - 0.52)); float edge = (1.0 - UV.y) * UV2.x + (a - 0.55) * 1.3 + (c - 0.5) * 0.5; float px = fwidth(edge) + 0.001;
	vec3 n = normalize(looks); float into = abs(n.y); vec3 eye = normalize((inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz - (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz); float front = step(0.0, dot(n, eye) * sign(n.y));
	vec3 lit = vec3(0.36, 0.205, 0.105) * mix(0.7, 1.25, a) * (1.0 - 0.45 * min(fold, 1.0)); vec3 come = vec3(0.46, 0.245, 0.10) * mix(0.12, 1.0, smoothstep(0.25, 0.75, b)) * mix(0.55, 1.1, c) * (1.0 - 0.7 * min(fold, 1.0)) * 0.55;
	ALBEDO = mix(come, lit, front) * vec3(1.0, 0.95, 0.88) * sun * (0.15 + 0.85 * into); ALPHA = smoothstep(-px, px, edge) * smoothstep(0.0, 0.05, UV2.x - 0.12);
}
