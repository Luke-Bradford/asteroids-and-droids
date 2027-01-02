shader_type canvas_item;
// A picture off the other one's line: in rows, from the top, the last of them still bright; some came in torn or not at all, and the colour did not all
// come with it.
uniform float come = 1.0;
uniform float there = 1.0;
uniform float lot = 0.0;
const float ROWS = 180.0;
float odd(float k) { return fract(sin((k + lot) * 78.233) * 43758.5453); }
void fragment() {
	float row = floor(UV.y * ROWS); float at = (row + 0.5) / ROWS; float band = floor(at * 23.0);
	float torn = step(0.93, odd(row)) * (odd(row + 7.0) - 0.5) * 0.05 + step(0.86, odd(band + 31.0)) * (odd(band + 3.0) - 0.5) * 0.02;
	vec3 c = textureLod(TEXTURE, vec2(clamp(UV.x + torn, 0.002, 0.998), at), 0.0).rgb; float grey = dot(c, vec3(0.30, 0.59, 0.11));
	c = mix(vec3(grey), c, 0.45) * vec3(0.86, 1.0, 1.05); c = (c - 0.5) * 1.12 + 0.53;
	c *= 0.90 + 0.10 * step(0.25, fract(UV.y * ROWS)); c += (odd(row * 3.1 + floor(UV.x * 320.0)) - 0.5) * 0.05; c *= 1.0 - 0.6 * step(0.985, odd(row + 50.0));
	float front = come * 1.04; float got = step(at, front); float new = got * exp(-(front - at) * 40.0) * step(come, 0.999); c += vec3(0.30, 0.55, 0.60) * new;
	vec2 e = min(UV, 1.0 - UV) * vec2(1.78, 1.0); float edge = smoothstep(0.0, 0.012, min(e.x, e.y));
	COLOR = vec4(mix(vec3(0.006, 0.016, 0.020), clamp(c, 0.0, 1.0), got), there * mix(0.55, 0.96, got) * edge);
}
