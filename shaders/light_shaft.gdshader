shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
// A beam of light on an open cone: brightest along its middle, gone at its
// sides, at the top and where it meets the ground, with dust drifting through.

uniform vec3 color : source_color = vec3(1.0);
uniform float strength = 0.22;

varying float down; // 0 at the top, 1 at the ground

void vertex() {
	down = UV.y * 2.0;
}

void fragment() {
	float middle = pow(clamp(dot(normalize(NORMAL), normalize(VIEW)) / 0.866, 0.0, 1.0), 2.5);
	float along = smoothstep(0.0, 0.35, down) * (1.0 - smoothstep(0.7, 1.0, down));
	float dust = 0.85 + 0.15 * sin(down * 9.0 - TIME * 0.5 + UV.x * 40.0);
	ALBEDO = color;
	ALPHA = middle * along * dust * strength;
}
