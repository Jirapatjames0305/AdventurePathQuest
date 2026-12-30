shader_type spatial;
// The town's trees and props: like forest_foliage.gdshader, but without its
// see-through hole and with the blotches read from an image, so it is far cheaper.

#include "res://shaders/masonry.gdshaderinc"

uniform vec4 albedo : source_color = vec4(1.0);
uniform bool use_instance_color = false;
uniform float roughness = 0.9;

varying vec3 world_pos;
varying float facing_up;

vec3 srgb_to_linear(vec3 c) {
	return mix(pow((c + vec3(0.055)) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing_up = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
}

void fragment() {
	vec3 base = use_instance_color ? albedo.rgb * COLOR.rgb : albedo.rgb;
	float leaves = fbm(world_pos.xz * 2.6 + world_pos.y * vec2(1.9, 2.3));
	ALBEDO = base * (0.74 + 0.46 * leaves) * mix(0.82, 1.14, facing_up * 0.5 + 0.5);
	ROUGHNESS = roughness;
}
