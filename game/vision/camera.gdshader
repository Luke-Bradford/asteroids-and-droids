shader_type canvas_item;
// What the droid's cameras do to the picture. Three sensors of different quality are
// stitched into one view; each has its own sharpness, colour and faults.
uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform float wear = 0.35;     // 0 factory new, 1 barely working
uniform float glitch = 0.0;    // short bursts of corruption
uniform float feed = 0.0;      // 1: a remote feed, coarser and greener
uniform float dead = 0.0;
uniform float calm = 0.0;      // 1: plugged into a station, so the good sensor covers more

float h1(float x) { return fract(sin(x * 91.345) * 47453.5453); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec2 res = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 uv = SCREEN_UV;
	vec2 c = uv - 0.5;
	// Lens: a slight bulge.
	uv = 0.5 + c * (1.0 + dot(c, c) * 0.07 * (0.5 + wear));
	// The three sensors: centre (good), left (soft, warm), right (coarse, cold).
	float left = step(uv.x, mix(0.235, 0.10, calm) + 0.01 * step(0.5, uv.y));
	float right = step(mix(0.782, 0.90, calm) - 0.012 * step(0.4, uv.y), uv.x);
	float side = max(left, right);
	uv += (left * vec2(0.0022, -0.0030) + right * vec2(-0.0028, 0.0024)) * (0.4 + wear);
	// Torn lines and knocked-out blocks, more of them when worn.
	float beat = floor(TIME * 11.0);
	float line = floor(uv.y * 90.0);
	float torn = step(1.0 - 0.02 * wear - 0.35 * glitch, h2(vec2(line, beat)));
	uv.x += torn * (h2(vec2(line, beat + 3.0)) - 0.5) * (0.015 + 0.10 * glitch);
	vec2 block = floor(uv * res / 24.0);
	float bad = step(1.0 - 0.0022 * wear - 0.10 * glitch - 0.004 * right * wear, h2(block + beat));
	uv += bad * (vec2(h2(block + 1.0), h2(block + 2.0)) - 0.5) * 0.06;
	// Each sensor's resolution.
	float grain_size = mix(1.0, 2.0 + 2.0 * wear, right) * mix(1.0, 3.0, feed) * mix(1.0, 7.0, bad);
	vec2 snapped = (floor(uv * res / grain_size) + 0.5) * grain_size / res;
	vec2 at = mix(uv, snapped, max(max(right, feed), bad));
	// Colour fringes, wider toward the edge.
	vec2 fringe = c * (0.0018 + 0.0045 * wear) * (0.4 + 2.0 * dot(c, c));
	vec3 col = vec3(texture(screen, at + fringe).r, texture(screen, at).g, texture(screen, at - fringe).b);
	// The soft left sensor, and a trace of sharpening halo on the centre one.
	vec2 px = SCREEN_PIXEL_SIZE * mix(1.2, 2.4, left);
	vec3 soft = (texture(screen, at + vec2(px.x, 0.0)).rgb + texture(screen, at - vec2(px.x, 0.0)).rgb
		+ texture(screen, at + vec2(0.0, px.y)).rgb + texture(screen, at - vec2(0.0, px.y)).rgb) * 0.25;
	col = mix(col + (col - soft) * 0.55 * (1.0 - left), soft, left * 0.8);
	// Bright things bleed upward and down in a cheap sensor.
	vec3 smear = vec3(0.0);
	for (int i = 1; i <= 5; i++) smear += max(texture(screen, at + vec2(0.0, float(i) * 0.022)).rgb - 0.82, 0.0) + max(texture(screen, at - vec2(0.0, float(i) * 0.022)).rgb - 0.82, 0.0);
	col += smear * (0.10 + 0.25 * wear) * vec3(0.7, 0.75, 1.0);
	// Colour: sensors disagree, and wear drains it.
	float grey = dot(col, vec3(0.299, 0.587, 0.114));
	col = mix(col, vec3(grey), 0.18 + 0.32 * wear + 0.25 * right);
	col *= mix(vec3(1.0), vec3(1.10, 0.98, 0.82), left) * mix(vec3(1.0), vec3(0.80, 1.0, 1.10), right);
	col = mix(col, grey * vec3(0.75, 1.1, 0.85) * 1.1, feed * 0.75);
	// Few brightness steps on the poor sensors.
	float steps = mix(96.0, 22.0, max(right * wear, feed * 0.7));
	col = mix(col, floor(col * steps + h2(at * res + TIME)) / steps, max(right, max(feed, 0.4)));
	// Deepen the blacks the sensors lift.
	col = max(col - 0.045, 0.0) * 1.09;
	// Noise, stronger in the dark, with a fixed pattern of stuck pixels.
	float n = h2(floor(uv * res / 1.5) + fract(TIME) * 61.0) - 0.5;
	col += n * (0.022 + 0.075 * wear + 0.04 * side) * (1.25 - grey);
	col += (h1(floor(uv.y * res.y / 2.0)) - 0.5) * 0.018 * (0.3 + wear);
	float stuck = step(0.99988 - 0.00025 * wear, h2(floor(uv * res / 2.0)));
	col = mix(col, vec3(0.9, 0.95, 1.0) * h2(floor(uv * res / 2.0) + 9.0), stuck);
	// Read-out lines, a slow rolling bar, seams between sensors, dark corners.
	col *= 1.0 - (0.05 + 0.07 * wear) * step(0.5, fract(uv.y * res.y / 3.0));
	col *= 1.0 + 0.05 * wear * smoothstep(0.12, 0.0, abs(fract(uv.y - TIME * 0.09) - 0.5));
	float seam = smoothstep(0.0011, 0.0, abs(SCREEN_UV.x - mix(0.235, 0.10, calm))) + smoothstep(0.0011, 0.0, abs(SCREEN_UV.x - mix(0.782, 0.90, calm)));
	col *= 1.0 - 0.35 * seam;
	col *= 1.0 - smoothstep(0.35, 0.95, length(c * vec2(1.05, 1.15))) * 0.85;
	col = mix(col, vec3(n * 0.12 + 0.02), dead);
	COLOR = vec4(max(col, 0.0), 1.0);
}
