shader_type spatial;
// Water running over the rim of the fountain's bowl: thin streams with gaps
// between them, breaking up as they fall. UV.x goes round, UV.y down.
render_mode cull_disabled, shadows_disabled;

#include "res://shaders/masonry.gdshaderinc"

uniform float streams = 12.0;

void fragment() {
	float u = fract(UV.x * streams) - 0.5;
	float fall = noise(vec2(floor(UV.x * streams) * 7.0 + u * 5.0, UV.y * 4.0 - TIME * 3.2));
	float body = 1.0 - smoothstep(0.10 + 0.06 * fall, 0.20 + 0.10 * fall, abs(u));
	ALBEDO = mix(vec3(0.45, 0.72, 0.88), vec3(0.95), smoothstep(0.45, 0.8, fall));
	ALPHA = body * (0.35 + 0.45 * fall);
	ROUGHNESS = 0.15;
}
