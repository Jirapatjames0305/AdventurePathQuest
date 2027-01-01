shader_type spatial;
// Stone blocks in running bond, laid in world space on whichever plane the
// surface faces (walls along X or Z, tops, and roughly on round towers).

uniform vec3 stone_a : source_color = vec3(0.66, 0.63, 0.58);
uniform vec3 stone_b : source_color = vec3(0.74, 0.71, 0.65);
uniform vec3 stone_c : source_color = vec3(0.58, 0.56, 0.52);
uniform vec3 mortar_color : source_color = vec3(0.46, 0.44, 0.41);
uniform float block_width = 1.3;
uniform float block_height = 0.6;
uniform float mortar = 0.05;

varying vec3 world_pos;
varying vec3 world_normal;

#include "res://shaders/masonry.gdshaderinc"

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 p;
	vec3 across = vec3(1.0, 0.0, 0.0);
	vec3 up = vec3(0.0, 1.0, 0.0);
	if (abs(world_normal.y) > 0.7) {
		p = world_pos.xz;
		up = vec3(0.0, 0.0, 1.0);
	} else if (abs(world_normal.x) > abs(world_normal.z)) {
		p = vec2(world_pos.z, world_pos.y);
		across = vec3(0.0, 0.0, 1.0);
	} else {
		p = vec2(world_pos.x, world_pos.y);
	}
	float row = floor(p.y / block_height);
	float v = fract(p.y / block_height);
	float u_raw = p.x / block_width + mod(row, 2.0) * 0.5;
	float block = floor(u_raw);
	float u = fract(u_raw);
	vec2 size = vec2(block_width, block_height);
	float seam = joint(vec2(u, v), size, mortar);
	vec2 lean = rounded(vec2(u, v), size, 0.12) * 0.5 + (vec2(hash(vec2(block, row + 3.0)), hash(vec2(row, block + 9.0))) - 0.5) * 0.2;
	float pick = hash(vec2(row, block));
	vec3 col = pick < 0.33 ? stone_a : (pick < 0.66 ? stone_b : stone_c);
	col *= 0.8 + 0.32 * hash(vec2(block + 7.0, row));
	col = mix(col, mortar_color, seam) * (0.9 + 0.2 * fbm(p * 2.5));
	// Damp and moss climb up from the ground; rain leaves streaks.
	float damp = (1.0 - smoothstep(0.2, 2.6, world_pos.y)) * fbm(p * 0.9 + 7.0) * 1.7;
	col *= 1.0 - 0.18 * smoothstep(0.55, 0.8, noise(vec2(p.x * 1.6, p.y * 0.15)));
	ALBEDO = mix(col, vec3(0.13, 0.19, 0.06), clamp(damp, 0.0, 1.0) * (0.35 + 0.35 * seam));
	NORMAL = normalize((VIEW_MATRIX * vec4(world_normal + across * lean.x + up * lean.y, 0.0)).xyz);
	ROUGHNESS = 0.9;
}
