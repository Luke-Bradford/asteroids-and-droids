// The outside of Long Tom (tools/blender/tom.py, mill/tom_coat.gd). It turns end over end, so nothing the sun does can be painted on it: where its
// own shadow falls is worked out at each point against a dozen plain boxes, in its own space, and so it neither swims nor flickers.
// Each corner carries: red, which part it is; green, soot; blue, how open it is to the sky; alpha, what its one lamp throws there.
const int BOXES = 12;
uniform vec3 box_at[BOXES]; uniform vec3 box_half[BOXES];
uniform vec3 to_sun = vec3(0.0, 1.0, 0.0);       // as it is told from the station: set each frame
uniform vec3 fill_from = vec3(1.0, 0.0, 0.0);    // the planet's face, the same way
// Half the sky here is lit rings, and there are nine hundred square metres of white leaf beside it: what the sun does not reach can be read.
uniform vec3 fill = vec3(0.440, 0.408, 0.360); uniform vec3 around = vec3(0.085, 0.082, 0.079);
uniform vec3 lamp_at = vec3(11.0, -138.4, 0.0); uniform vec3 lamp_light = vec3(1.0, 0.42, 0.14); uniform float lamp_most = 1.6;
// The sun as a camera set for the sunny side would take it: pale paint in it comes near to white, as it does in every photograph.
uniform float sun_held = 0.47;
uniform vec3 paint : source_color = vec3(0.3);
uniform float gloss = 0.45; uniform float metal = 0.0;
varying vec3 spot; varying vec3 looks; varying float sunny;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
// How much of the sun gets to `p`. What stands within a box, being let into it or under its paint, is not shaded by that one.
float sun_at(vec3 p, vec3 n) {
	vec3 o = p + n * 0.45; vec3 back = 1.0 / (abs(to_sun) + 1e-5) * mix(vec3(-1.0), vec3(1.0), step(0.0, to_sun)); float open = 1.0;
	for (int k = 0; k < BOXES; k++) {
		vec3 q = o - box_at[k]; vec3 h = box_half[k]; if (h.x <= 0.0 || all(lessThan(abs(q), h + 0.2))) continue;
		vec3 a = (-h * sign(back) - q) * back; vec3 b = (h * sign(back) - q) * back; float from = max(max(a.x, a.y), a.z); float to = min(min(b.x, b.y), b.z);
		// It is a disc and not a point: the further off what stands in its way, the softer the edge.
		float soft = 0.06 + max(from, 0.0) * 0.009; if (to > 0.0) open = min(open, 1.0 - smoothstep(-soft, soft, to - max(from, 0.0)));
	}
	return open;
}
vec3 shine(vec3 n, vec3 l, vec3 v, float rough, vec3 f0) {
	vec3 h = normalize(l + v); float a = rough * rough; float a2 = a * a; float nh = max(dot(n, h), 0.0); float nl = max(dot(n, l), 0.0); float nv = max(dot(n, v), 0.02); float lh = max(dot(l, h), 0.0);
	float d = nh * nh * (a2 - 1.0) + 1.0; float k = a * 0.5 + 0.0001; float g = 0.25 / ((nl * (1.0 - k) + k) * (nv * (1.0 - k) + k));
	return (f0 + (1.0 - f0) * pow(1.0 - lh, 5.0)) * a2 / (3.14159 * d * d + 0.00001) * g * nl;
}
// What is in its shade is lit by the planet and by nothing else.
vec3 shade_at(vec3 n, float open) { return (fill * pow(clamp(dot(n, normalize(fill_from)) * 0.5 + 0.5, 0.0, 1.0), 1.5) + around) * open; }
