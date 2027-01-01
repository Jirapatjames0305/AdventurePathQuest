shader_type spatial;
// Plants on the forest floor: thin leaves seen from both sides, so the back of
// a leaf is lit like its front instead of turning dark.
render_mode cull_disabled;

vec3 srgb_to_linear(vec3 c) {
	return mix(pow((c + vec3(0.055)) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}

void vertex() {
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.9;
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
}
