shader_type spatial;
// Coloured window glass lit from inside: the model's vertex colours glow.

void fragment() {
	vec3 colour = pow(COLOR.rgb, vec3(2.2));
	ALBEDO = colour;
	EMISSION = colour * 0.9;
	ROUGHNESS = 0.3;
}
