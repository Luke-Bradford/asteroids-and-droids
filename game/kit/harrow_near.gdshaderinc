// What the ship as she is from afar and the finer plates at her deck have in common.
// A number for each point of the screen, none like its neighbours: two things that change places show, between them, every point once.
float by_points(vec2 at) { return fract(52.9829189 * fract(dot(floor(at), vec2(0.06711056, 0.00583715)))); }
// All that is in her shade is lit by the planet's face and by the rocks over against her: from where, how much, and how much from everywhere.
uniform vec3 fill_from = vec3(0.90, -0.30, 0.10); uniform vec3 fill = vec3(0.134, 0.121, 0.103); uniform vec3 around = vec3(0.015, 0.0147, 0.015);
