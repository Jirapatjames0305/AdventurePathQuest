shader_type spatial;
// Detailed surfaces for town buildings, laid in world space so any mesh shape
// (box, prism roof, cone) gets consistent detail without UVs.
// mode 0 = plaster (mottled, grime near the ground)
// mode 1 = stone blocks (running bond)
// mode 2 = roof tiles (overlapping rows with rounded lower edges)
// mode 3 = timber (wood grain)
// mode 4 = planks (boards side by side)
// mode 5 = cloth (weave and soft folds)

uniform int mode = 0;
uniform vec3 base_color : source_color = vec3(0.9, 0.85, 0.75);

// For cones: tiles in each row round the object's axis (0 = not round).
uniform float round_tiles = 0.0;

varying vec3 world_pos;
varying vec3 from_axis;
varying vec3 world_normal;

#include "res://shaders/masonry.gdshaderinc"

// Coordinates on the face: x along the surface, y up (or z for flat tops).
vec2 face_coords() {
	if (abs(world_normal.y) > 0.85) {
		return world_pos.xz;
	}
	vec2 n = normalize(world_normal.xz);
	float along = dot(world_pos.xz, vec2(-n.y, n.x));
	return vec2(along, world_pos.y);
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	from_axis = world_pos - MODEL_MATRIX[3].xyz;
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 p = face_coords();
	vec3 col = base_color;
	float rough = 0.9;
	vec2 lean = vec2(0.0);
	vec3 n = normalize(world_normal);
	bool flat_top = abs(n.y) > 0.85;
	vec3 across = flat_top ? vec3(1.0, 0.0, 0.0) : normalize(vec3(-n.z, 0.0, n.x));
	vec3 up = flat_top ? vec3(0.0, 0.0, 1.0) : normalize(vec3(0.0, 1.0, 0.0) - n * n.y);
	if (mode == 0) {
		// Plaster: soft mottling, faint vertical streaks, grime at the base.
		float mottle = fbm(p * 1.3);
		float streak = noise(vec2(p.x * 6.0, p.y * 0.4));
		col *= 0.93 + 0.1 * mottle - 0.03 * streak;
		col *= mix(0.78, 1.0, smoothstep(0.0, 1.1, world_pos.y));
		// Trowel marks, and a few places where the plaster has worn thin.
		lean = (vec2(noise(p * 3.0), noise(p * 3.0 + 31.0)) - 0.5) * 0.3;
		col = mix(col, base_color * vec3(0.74, 0.66, 0.56), 0.55 * smoothstep(0.66, 0.74, fbm(p * 0.8 + 11.0)));
	} else if (mode == 1) {
		// Stone blocks in running bond with mortar joints.
		vec2 size = vec2(0.9, 0.45);
		float row = floor(p.y / size.y);
		float u_raw = p.x / size.x + mod(row, 2.0) * 0.5;
		float block = floor(u_raw);
		float u = fract(u_raw);
		float v = fract(p.y / size.y);
		float seam = joint(vec2(u, v), size, 0.05);
		lean = rounded(vec2(u, v), size, 0.1) * 0.5 + (vec2(hash(vec2(block, row + 3.0)), hash(vec2(row, block + 9.0))) - 0.5) * 0.2;
		col *= 0.8 + 0.34 * hash(vec2(block, row));
		col *= 0.95 + 0.1 * fbm(p * 3.0);
		col = mix(col, base_color * 0.62, seam);
		col = mix(col, vec3(0.13, 0.19, 0.06), (1.0 - smoothstep(0.1, 1.6, world_pos.y)) * fbm(p * 0.9) * (0.5 + 0.4 * seam));
	} else if (mode == 2) {
		// Roof tiles: rows stepping up the slope; each tile's lower edge is
		// rounded and shadowed, giving overlapping scallops.
		vec2 size = vec2(0.42, 0.3);
		if (round_tiles > 0.0) {
			p.x = atan(from_axis.z, from_axis.x) / TAU * round_tiles * size.x;
		}
		float row = floor(p.y / size.y);
		float u_raw = p.x / size.x + mod(row, 2.0) * 0.5;
		float tile = floor(u_raw);
		float u = fract(u_raw) - 0.5;
		float v = fract(p.y / size.y);
		float edge = 0.18 * (1.0 - 4.0 * u * u);
		float shadow = 1.0 - smoothstep(edge - 0.02, edge + 0.12, v);
		// Each tile is arched and its lower edge stands off the row below.
		lean = vec2(u * 0.7, -0.35 * (1.0 - smoothstep(edge, edge + 0.3, v))) + (vec2(hash(vec2(tile, row + 3.0)), hash(vec2(row, tile + 9.0))) - 0.5) * 0.16;
		col *= 0.74 + 0.42 * hash(vec2(tile, row));
		col *= 0.88 + 0.24 * fbm(p * 0.7);
		col *= 1.0 - 0.38 * shadow;
		col *= 1.0 - 0.25 * step(0.46, abs(u));
		rough = 0.7;
	} else if (mode == 4) {
		// Planks standing upright (or running along X on flat tops).
		vec2 q = flat_top ? p.yx : p;
		float board = floor(q.x / 0.24);
		float u = fract(q.x / 0.24);
		float seam = 1.0 - smoothstep(0.02, 0.09, min(u, 1.0 - u));
		float grain = noise(vec2(q.x * 26.0, q.y * 1.4 + hash(vec2(board, 1.0)) * 9.0) + fbm(q * 1.7) * 2.0);
		col *= 0.76 + 0.3 * hash(vec2(board, 4.0));
		col *= (0.82 + 0.3 * grain) * (1.0 - 0.55 * seam);
		lean = rounded(vec2(u, 0.5), vec2(0.24, 9.0), 0.05) * 0.5;
		lean = flat_top ? lean.yx : lean;
	} else if (mode == 5) {
		float weave = sin(p.x * 160.0) * sin(p.y * 160.0);
		col *= 0.97 + 0.04 * weave;
		col *= 0.88 + 0.22 * fbm(p * 1.6);
		lean = vec2(sin(p.x * 7.0 + noise(p * 1.5) * 4.0) * 0.22, 0.0);
		rough = 1.0;
	} else {
		// Timber: long grain streaks with darker knots.
		float grain = noise(vec2(p.x * 1.5, p.y * 18.0) + vec2(fbm(p * 2.0) * 3.0, 0.0));
		col *= 0.82 + 0.3 * grain;
		col *= 1.0 - 0.25 * smoothstep(0.82, 0.95, noise(p * 4.0));
		lean = vec2(0.0, (grain - 0.5) * 0.5);
	}
	ALBEDO = col * COLOR.rgb;  // soft shadow modelled into the building
	ROUGHNESS = rough;
	NORMAL = normalize((VIEW_MATRIX * vec4(n + across * lean.x + up * lean.y, 0.0)).xyz);
}
