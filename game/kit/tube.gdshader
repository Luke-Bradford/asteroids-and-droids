shader_type spatial;
// A lamp's own bright glass. As bright as it truly is, a dot it covers a tenth of comes out as white as one it fills, and far off its edge is
// a flight of steps. So it is dimmed as it shrinks: still white where it fills a dot, and grey where it fills a part of one.
uniform vec3 colour = vec3(1.0);
uniform float glow = 16.0;
uniform vec3 glass = vec3(0.21); // what it is when it is out

void fragment() {
	float near = 5.0 / max(length(VERTEX), 0.1);
	ALBEDO = glass; ROUGHNESS = 0.25;
	EMISSION = colour * glow * clamp(near * near, 0.14, 1.0);
}
