// The boat's line when it runs: what is drawn of it is a length of it that lies still while the line goes by, or stays with the post while its end is hauled in.
uniform float slid = 0.0;                    // how much of the line has gone by the place where this is drawn from, metres
uniform vec2 shown = vec2(-1.0e6, 1.0e6);    // from where on the line to where on it there is any
uniform float sways = 0.0;                   // loose, with nothing to stop it: how far it still goes to and fro, metres
uniform vec3 sags = vec3(0.0);               // how far its middle hangs out of true, in its own axes: it is `long_` metres from end to end
uniform float long_ = 1.0;
uniform float round_by = 0.0;                // how far round it a strand is that begins at nought: where it is two pieces, one goes on in the other
uniform float now = 0.0;                     // seconds: the beads on it are moved by the script, and have to go along

vec2 runs(vec2 uv, inout vec3 v) {
	float s = uv.y; float far = smoothstep(2.0, 60.0, s);
	v += vec3(sin(s * 0.11 - now * 0.21), 0.7 * sin(s * 0.083 + 1.7 + now * 0.16), sin(s * 0.137 + 0.6 + now * 0.13)) * sways * far;
	v += sags * sin(3.14159 * clamp(s / max(long_, 0.1), 0.0, 1.0));
	return vec2(uv.x + round_by, s + slid);
}
// Where it goes round the ring under her hatch it is bent, and not mitred: `comes` is the way it comes in there, in its own axes, and none at all
// where there is no bend. From so far before the ring to so far below it, and what is drawn there was drawn hanging straight down.
uniform vec3 comes = vec3(0.0);
const float BENDS = 0.30;
// And it is the end of the turns on the post: it comes out of the last of them, at `turn_at` and going `turn_way`, and is in its true run by `LEAVES`.
uniform vec3 turn_at = vec3(0.0); uniform vec3 turn_way = vec3(0.0);
const float LEAVES = 1.2;
void leaves(float s, inout vec3 v, inout vec3 n, inout vec3 t) {
	if (s >= LEAVES || dot(turn_way, turn_way) < 0.01) return;
	float u = s / LEAVES; float q = 1.0 - u; vec3 up = vec3(0.0, 1.0, 0.0); vec3 b = turn_at + turn_way; vec3 c = up * (LEAVES * 0.62); vec3 e = up * LEAVES;
	vec3 d = normalize(3.0 * q * q * (b - turn_at) + 6.0 * q * u * (c - b) + 3.0 * u * u * (e - c)); vec3 ax = cross(up, d); float k = dot(up, d); vec3 w = (v - up * s) * mix(0.77, 1.0, smoothstep(0.0, 0.7, u));
	v = q * q * q * turn_at + 3.0 * q * q * u * b + 3.0 * q * u * u * c + u * u * u * e + w * k + cross(ax, w) + ax * dot(ax, w) / (1.0 + k);
	n = n * k + cross(ax, n) + ax * dot(ax, n) / (1.0 + k); t = t * k + cross(ax, t) + ax * dot(ax, t) / (1.0 + k);
}
void bends(float s, inout vec3 v, inout vec3 n, inout vec3 t) {
	if (s >= BENDS || dot(comes, comes) < 0.5) return;
	float u = s / BENDS; vec3 down = vec3(0.0, -1.0, 0.0); vec3 d = normalize(mix(comes, down, u)); vec3 ax = cross(down, d); float c = dot(down, d); vec3 w = v - down * s;
	v = down * BENDS * u * u - comes * BENDS * (1.0 - u) * (1.0 - u) + w * c + cross(ax, w) + ax * dot(ax, w) / (1.0 + c);
	n = n * c + cross(ax, n) + ax * dot(ax, n) / (1.0 + c); t = t * c + cross(ax, t) + ax * dot(ax, t) / (1.0 + c);
}
bool over(float m) { return m < shown.x || m > shown.y; }
