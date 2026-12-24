shader_type spatial;
render_mode depth_draw_never, shadows_disabled, cull_back;
// Frost on a cold plate, creeping in from the rim and out from the gaps as the cold is let on. Thin round every die, where the metal is.
uniform float cold = 0.0; uniform float wide = 5.0; uniform sampler2D grain : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec2 at;
void vertex() { at = VERTEX.xz; }
float ring(float r, float rad, float many) { float a = atan(at.y, at.x) / 6.28318 * many; float d = length(vec2((fract(a) - 0.5) / many * 6.28318 * rad, r - rad)); return smoothstep(0.10, 0.26, d); }
void fragment() {
	float r = length(at); float n = texture(grain, at * 0.31).r * 0.65 + texture(grain, at * 1.7 + 0.3).r * 0.35; n = (n - 0.5) * 1.1 + 0.5; vec2 seam = vec2(abs(fract(atan(at.y, at.x) / 0.5235988) - 0.5) / 0.5, abs(r - 3.46)); float by = max(smoothstep(0.80, 1.0, seam.x), 1.0 - smoothstep(0.05, 0.30, seam.y));
	float bare = ring(r, 4.72, 44.0) * ring(r, 4.30, 40.0) * ring(r, 3.10, 30.0); float edge = max(smoothstep(3.0, 5.0, r), 1.0 - smoothstep(2.5, 3.4, r));
	float ice = smoothstep(1.05 - cold * 0.72, 1.45 - cold * 0.62, n + edge * 0.40 + by * 0.12) * mix(1.0, bare, 0.75);
	ALBEDO = vec3(0.150, 0.190, 0.225) * mix(0.55, 1.25, texture(grain, at * 4.3).r); ROUGHNESS = 0.7; SPECULAR = 0.25; ALPHA = ice * 0.88 * step(2.66, r);
}
