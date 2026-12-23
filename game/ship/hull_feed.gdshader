shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled;
// A display carrying one hull camera's picture: coarse, compressed, late, and marked up by
// the ship. Every pane has its own camera, so they never quite agree.
uniform sampler2D view : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform float pane = 0.0;
uniform vec2 shape = vec2(1.0);   // metres across and up
uniform float health = 0.6;       // the camera network's condition
uniform float live = 1.0;         // 0 without main power

float h1(float x) { return fract(sin(x * 91.345 + 7.1) * 47453.5453); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float range_at(vec2 uv, mat4 inv) { vec4 v = inv * vec4(uv * 2.0 - 1.0, texture(depth_tex, uv).r, 1.0); return -v.z / v.w; }

void fragment() {
	float bad = 1.0 - health; float me = h1(pane);
	vec2 cells = shape * mix(250.0, 120.0, bad * (0.5 + me));
	vec2 px = vec2(dFdx(UV.x), dFdy(UV.y));
	// One picture cell of this display, measured on the droid's own view.
	vec2 id = floor(UV * cells);
	float beat = floor(TIME * mix(14.0, 6.0, bad) + me * 9.0);
	float tear = step(1.0 - 0.10 * bad, h2(vec2(floor(UV.y * 26.0), beat))) * (h1(beat + UV.y) - 0.5) * 0.05;
	vec2 block = floor(UV * shape * 11.0);
	float lost = step(1.0 - 0.05 * bad - 0.012, h2(block + beat + pane * 3.0));
	vec2 size = mix(cells, shape * 22.0, lost);
	vec2 to = (floor(UV * size) + 0.5) / size - UV + vec2(tear, 0.0) + lost * (h1(beat) - 0.5) * 0.06;
	// Carry that step across to the droid's view through the pane's own slope there.
	vec2 dudx = vec2(dFdx(UV.x), dFdy(UV.x)); vec2 dvdx = vec2(dFdx(UV.y), dFdy(UV.y));
	float det = dudx.x * dvdx.y - dudx.y * dvdx.x;
	vec2 move = abs(det) > 1e-12 ? vec2(to.x * dvdx.y - to.y * dudx.y, to.y * dudx.x - to.x * dvdx.x) / det : vec2(0.0);
	vec2 at = clamp(SCREEN_UV + move / VIEWPORT_SIZE, vec2(0.001), vec2(0.999));
	vec3 raw = texture(view, at).rgb;
	float grey = dot(raw, vec3(0.3, 0.59, 0.11));
	// The sensor's own idea of colour, then few steps of it.
	vec3 tint = mix(vec3(1.0, 0.86, 0.66), vec3(0.66, 0.92, 1.0), me);
	vec3 col = mix(raw, grey * tint * 1.25, 0.62);
	col = pow(max(col, 0.0), vec3(0.82)) * (0.85 + 0.3 * h1(pane + 4.0));
	float steps = mix(26.0, 10.0, bad);
	col = floor(min(col, 1.6) * steps + 0.5 * h2(id)) / steps;
	// The ship outlines what it ranges, and rules the outlines with distance.
	vec2 e = 1.6 / VIEWPORT_SIZE;
	float d = range_at(at, INV_PROJECTION_MATRIX);
	float dx = range_at(at + vec2(e.x, 0.0), INV_PROJECTION_MATRIX); float dy = range_at(at + vec2(0.0, e.y), INV_PROJECTION_MATRIX);
	float solid = step(d, 1800.0);
	float edge = smoothstep(0.04, 0.14, (abs(dx - d) + abs(dy - d)) / max(min(d, min(dx, dy)), 1.0));
	float rule = smoothstep(0.86, 1.0, abs(fract(d / 9.0) * 2.0 - 1.0)) * solid * smoothstep(24.0, 40.0, d);
	vec3 mark = mix(vec3(1.0, 0.62, 0.25), vec3(0.35, 0.85, 0.9), smoothstep(40.0, 500.0, d));
	col += mark * (edge * 0.55 + rule * 0.09) * step(h2(id + beat), 0.93);
	// The panel itself: cell gaps, a slow refresh bar, noise, a faint grid.
	vec2 g = fract(UV * cells); float fine = clamp(1.0 - fwidth(UV.x * cells.x) * 1.2, 0.0, 1.0);
	col *= 1.0 - 0.38 * fine * max(step(0.82, g.x), step(0.76, g.y));
	col *= 1.0 + 0.10 * smoothstep(0.09, 0.0, abs(fract(UV.y - TIME * 0.13 + me) - 0.5));
	col += (h2(id + fract(TIME) * 40.0) - 0.5) * (0.035 + 0.07 * bad);
	col += vec3(0.010, 0.016, 0.018);
	vec2 rim = min(UV, 1.0 - UV) * shape;
	col *= smoothstep(0.0, 0.03, min(rim.x, rim.y));
	// Now and then a feed drops out altogether.
	float gone = step(1.0 - 0.05 * bad, h2(vec2(floor(TIME * 1.7), pane)));
	vec3 snow = vec3(h2(id + TIME)) * 0.10 + vec3(0.01, 0.014, 0.016);
	col = mix(col, snow, gone);
	ALBEDO = col * live + vec3(0.004, 0.005, 0.006);
}
