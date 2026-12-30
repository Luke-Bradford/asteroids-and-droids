// The light there is behind the Parasol's shade, for the outside of her (mill/mill_parasol_outside.gd). Five things light her: the shaft through the
// tear, that goes round; the burning rim, faintly, on what looks up or out; what it throws up from whatever it lands on, and the shade throws down again; the Harrow's stern, when it lands there;
// and one small lamp of her own. Which of them reaches what was worked out once, and is on her pages. Where the shaft is now is worked out here,
// the way MillGlare does it. Points are in her own metres, from the foot of the stem.
#include "res://kit/harrow.gdshaderinc"
uniform float turned = 0.0; uniform float laced = 0.0; uniform vec2 holes[12]; uniform int many = 0;
uniform float in_ = 20.0; uniform float out_ = 50.0; uniform float wide = 0.178; uniform float hole = 1.3; uniform float high = 60.0; uniform float blurs = 0.0155;
uniform float sun = 9.0;       // the shaft itself
uniform float shade = 0.0;     // off the back of the shade
uniform float stern = 0.0;     // off the other ship
uniform float rim = 0.05;      // the ring of light round the shade, on all that has it in sight
uniform float lamp = 1.0;      // her own
uniform vec3 burns = vec3(0.60, 0.40, 0.24);   // what is left of its colour where the sun has had it
uniform float quilted = 0.0;   // 1: not plate but cloth, sewn through
uniform vec3 lamp_at = vec3(0.0); uniform vec3 lamp_to = vec3(0.0, -1.0, 0.0);
uniform float slack = 0.0;     // film: how much sun comes through it from behind
const vec3 SUN = vec3(1.0, 0.95, 0.88); const vec3 RING = vec3(1.0, 0.86, 0.68); const vec3 SHADE = vec3(1.0, 0.93, 0.84); const vec3 STERN = vec3(0.93, 0.96, 1.0); const vec3 LAMP = vec3(1.0, 0.74, 0.45);

float soft(float inside, float blur) { return smoothstep(-blur, blur, inside); }
vec2 on_shade(vec3 p) { float c = cos(turned); float s = sin(turned); return vec2(p.x * c + p.z * s, -p.x * s + p.z * c); }
float falls(vec3 p) {
	float blur = max(blurs * (high - p.y), 0.02); vec2 q = on_shade(p); float r = length(q);
	float much = laced < 1.0 ? soft(min(min(r - mix(in_, out_, laced), out_ - r), r * sin(clamp(wide - abs(atan(q.y, q.x)), -1.5, 1.5))), blur) : 0.0;
	for (int k = 0; k < many; k++) much += soft(hole - distance(q, holes[k]), blur);
	return min(much, 1.0);
}
// What is lit so hard lights what is near it.
float beside(vec3 p) { vec2 q = on_shade(p); vec2 on = vec2(clamp(q.x, mix(in_, out_, laced) + 2.0, out_ - 2.0), 0.0); float d = distance(q, on); return exp(-d * d / 130.0) * (1.0 - laced); }
// `bent`: which way it looks with its dents in; `flat_`: without. `lamps`: what reaches it, as on the page. `open_`: how open it is.
vec3 lit(vec3 p, vec3 bent, vec3 flat_, vec4 lamps, float open_) {
	float lean = bent.y - flat_.y; float into = falls(p) * lamps.a;
	vec3 all = SUN * sun * into * max(bent.y, 0.0);
	all += SHADE * shade * roots(lamps.r) * clamp(1.0 + lean * 1.8, 0.2, 2.2);
	all += STERN * stern * roots(lamps.g) * clamp(1.0 - lean * 1.8, 0.2, 2.2);
	all += SUN * sun * 0.028 * beside(p) * open_ * clamp(1.0 + dot(bent - flat_, vec3(-p.z, 0.0, p.x) / max(length(p.xz), 1.0)) * 1.2, 0.3, 1.8);
	all += RING * rim * open_ * max(0.0, 0.225 * sqrt(max(0.0, 1.0 - bent.y * bent.y)) + 0.46 * bent.y + 0.25 * bent.y * bent.y);   // a ring as far out as it is high
	return all + LAMP * lamp * roots(lamps.b) * clamp(1.0 + lean * 1.4, 0.3, 2.0) + vec3(0.0011, 0.0012, 0.0014) * open_;
}
// What there is to be mirrored: the shade, over her, and below her the dark with one ship in it.
vec3 mirrored(vec3 way, vec4 lamps, float open_) { return (SHADE * shade * 0.8 * smoothstep(-0.15, 0.5, way.y) * (0.25 + 0.75 * roots(lamps.r)) + STERN * stern * 0.55 * smoothstep(0.25, -1.0, way.y)) * open_; }
// The ring the tear goes over, on what looks up out of it.
float has_had(vec3 p, vec3 n, float clear) { float r = length(p.xz); float blur = max(blurs * (high - p.y), 0.05); return soft(r - in_, blur) * soft(out_ - r, blur) * smoothstep(0.0, 0.55, n.y) * clear * 0.85; }
