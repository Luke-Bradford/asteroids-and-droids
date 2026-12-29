shader_type spatial;
render_mode ambient_light_disabled, depth_draw_never, cull_back;
// Rails, rungs, stays and ropes at Long Tom. None is drawn thinner than a pixel, and is let through by as much as it was made too wide: see
// kit/harrow_fine.gdshader.
#include "res://kit/tom.gdshaderinc"
varying float thin;
// A stay that runs out of the sun is still there: what is round and hangs clear of everything has the whole of the lit works to shine on it.
uniform vec3 least = vec3(0.21, 0.198, 0.180);
void vertex() {
	float r = UV.x; vec3 middle = VERTEX - NORMAL * r; float far = -(MODELVIEW_MATRIX * vec4(middle, 1.0)).z; float pixel = abs(2.0 * max(far, 0.05) / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y));
	float now = max(r, pixel * 0.92); // three sides: it may show as little as one and a half of these
	 VERTEX = middle + NORMAL * now; thin = r / now; spot = VERTEX; looks = NORMAL;
}
void fragment() {
	vec3 n = normalize(looks); sunny = sun_at(spot, n); ALBEDO = paint; ROUGHNESS = 1.0 - gloss; METALLIC = metal * 0.5; EMISSION = paint * (max(shade_at(n, COLOR.b), least * max(COLOR.b, 0.75)) + lamp_light * COLOR.a * COLOR.a * lamp_most); ALPHA = clamp(thin, 0.0, 1.0) * smoothstep(0.02, 0.06, thin);
}
void light() {
	float a = ATTENUATION * (LIGHT_IS_DIRECTIONAL ? sunny * sun_held : 1.0); DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * a * LIGHT_COLOR / PI; SPECULAR_LIGHT += shine(NORMAL, LIGHT, VIEW, ROUGHNESS, mix(vec3(0.04), ALBEDO, METALLIC)) * a * LIGHT_COLOR;
}
