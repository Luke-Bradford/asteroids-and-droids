shader_type spatial;
// Spilt rock: the bed of a heap, which goes on over the deck in kit/skin_deck.gdshader, and the stones that lie on it, each of its own kind.
#include "res://kit/air.gdshaderinc"
#include "res://kit/rubble.gdshaderinc"
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D marks : repeat_disable, filter_linear_mipmap_anisotropic; // near a corner, shut in, open to the room
uniform float across = 16.0;
uniform float metres = 0.4;
uniform float bump = 1.0;
uniform float loose = 0.0;                   // one stone, or the bed; past 1 one of hundreds of loose things, that have no page
uniform float made = 0.0;                    // no stone but scrap, of this colour
uniform vec3 colour = vec3(0.05);
const vec3 DUST = vec3(0.098, 0.093, 0.086);
varying vec3 pos;
varying vec3 nrm;
varying float part;

void vertex() {
	pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); part = COLOR.b;
	if (loose > 1.5) part = fract(part + float(INSTANCE_ID) * 0.618034);
}

// How damp it is down there: the deck is cold, and what the air leaves on it goes up into a heap a hand or two and no further.
float damp(vec3 p) { return smoothstep(0.17, 0.05, p.y + (cloud(p.xz * 2.3 + 11.0) - 0.5) * 0.20 + (cloud(p.xz * 9.0) - 0.5) * 0.05); }

void fragment() {
	vec3 m = texture(marks, UV2).rgb; vec3 n = normalize(nrm); vec3 col; float r; float open = mix(0.30, 1.0, m.b) * mix(1.0, 0.45, m.g); vec3 up = n;
	if (loose > 1.5) { m = vec3(0.3, 0.0, 1.0); open = mix(0.55, 1.0, smoothstep(-0.3, 0.6, n.y)); }
	if (loose < 0.5) {
		vec2 p = pos.xz; vec3 ex = dFdx(pos); vec3 ey = dFdy(pos); vec2 dx = ex.xz; vec2 dy = ey.xz;
		float coarse = clamp(smoothstep(0.40, 0.06, pos.y) * 1.15 + (cloud(p * 1.9) - 0.5) * 0.8, 0.0, 1.0);
		Stone s = rubble(p, dx, dy, smoothstep(0.35, 0.65, coarse)); vec3 leans = vec3(-s.lean.x, 0.0, -s.lean.y);
		// Where it stands steep the picture is laid on from the side, or every stone would be drawn out down the slope; it goes over stone by stone.
		float steep = smoothstep(0.84, 0.66, n.y);
		if (steep > 0.02) {
			bool along = abs(n.x) > abs(n.z); vec2 q = along ? pos.zy : pos.xy; Stone w = rubble(q + 5.3, along ? ex.zy : ex.xy, along ? ey.zy : ey.xy, smoothstep(0.35, 0.65, coarse));
			if (w.high + steep * 1.6 - 0.8 > s.high) { s = w; leans = along ? vec3(0.0, -w.lean.y, -w.lean.x) : vec3(-w.lean.x, -w.lean.y, 0.0); }
		}
		// High up it is mostly flour, with the stones just showing in it.
		float flour = smoothstep(0.12, 0.42, pos.y + (cloud(p * 2.7 + 5.0) - 0.5) * 0.36) * 0.62; float shows = smoothstep(0.10, 0.34, s.high);
		col = mix(s.col, DUST * mix(0.82, 1.08, cloud(p * 9.0)), flour * (1.0 - shows)); r = s.rough; open *= s.open;
		up = normalize(n + leans * mix(1.0, 0.45, flour * (1.0 - shows)));
	} else {
		vec2 at = (loose > 1.5 ? vec2(pos.x + pos.y, pos.z - pos.y) : UV2 * across) / metres + part * 17.0; float k = fract(part * 7.31);
		vec3 kind = k < 0.54 ? vec3(0.062, 0.061, 0.063) : k < 0.80 ? vec3(0.118, 0.104, 0.090) : k < 0.88 ? vec3(0.225, 0.215, 0.195) : vec3(0.088, 0.064, 0.050);
		vec3 scan = texture(diff, at).rgb / max(textureLod(diff, vec2(0.5), 16.0).rgb, vec3(0.004)); vec2 l = lean(texture(nor, at).xyz) * bump;
		col = kind * mix(vec3(1.0), scan, 0.85) * mix(0.72, 1.32, fract(part * 13.7)) * (1.0 + 0.28 * m.r);
		// Where it broke it is another colour than where it lay in the rock for ever.
		vec3 face = floor(n * 2.6 + part * 11.0); col *= mix(vec3(0.78, 0.76, 0.74), vec3(1.18, 1.17, 1.15), dice(face.xy + face.z * 3.7));
		if (made > 0.5) col = colour * mix(vec3(1.0), scan, 0.85) * mix(0.7, 1.5, fract(part * 13.7));
		r = mix(0.72, 0.92, fract(part * 5.1)); if (made > 0.5) r = 0.55;
		float lies = smoothstep(0.35, 0.95, n.y) * (0.22 + 0.45 * fract(part * 3.3)) * (1.0 - 0.5 * m.r) + 0.35 * m.g; col = mix(col, DUST, clamp(lies, 0.0, 0.8)); r = mix(r, 0.95, lies);
		vec3 a = normalize(cross(n, abs(n.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0))); up = normalize(n - (a * l.x + cross(n, a) * l.y) * (1.0 - 0.6 * lies));
	}
	float wet = damp(pos) * (loose < 0.5 ? 1.0 : 0.8) * (1.0 - 0.8 * made); col *= mix(vec3(1.0), vec3(0.50, 0.47, 0.45), wet); r = mix(r, 0.62, wet);
	ALBEDO = col; ROUGHNESS = r; METALLIC = made * 0.45; SPECULAR = 0.35; AO = open; AO_LIGHT_AFFECT = 0.45;
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	vec4 off = air_at(pos, up); IRRADIANCE = vec4(off.rgb * mix(1.0, open, 0.75), off.a);
}
