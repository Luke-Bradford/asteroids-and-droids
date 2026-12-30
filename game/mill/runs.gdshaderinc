// The boat's line when it runs: what is drawn of it is a length of it that lies still while the line goes by, or stays with the post while its end is hauled in.
uniform float slid = 0.0;                    // how much of the line has gone by the place where this is drawn from, metres
uniform vec2 shown = vec2(-1.0e6, 1.0e6);    // from where on the line to where on it there is any
uniform float sways = 0.0;                   // loose, with nothing to stop it: how far it still goes to and fro, metres
uniform vec3 sags = vec3(0.0);               // how far its middle hangs out of true, in its own axes: it is `long_` metres from end to end
uniform float long_ = 1.0;
uniform float now = 0.0;                     // seconds: the beads on it are moved by the script, and have to go along

vec2 runs(vec2 uv, inout vec3 v) {
	float s = uv.y; float far = smoothstep(2.0, 60.0, s);
	v += vec3(sin(s * 0.11 - now * 0.21), 0.7 * sin(s * 0.083 + 1.7 + now * 0.16), sin(s * 0.137 + 0.6 + now * 0.13)) * sways * far;
	v += sags * sin(3.14159 * clamp(s / max(long_, 0.1), 0.0, 1.0));
	return vec2(uv.x, s + slid);
}
bool over(float m) { return m < shown.x || m > shown.y; }
