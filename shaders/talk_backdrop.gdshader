shader_type canvas_item;
// Behind a conversation: the world out of focus and in the dark, darkest at
// the bottom, where the words are.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform float strength = 1.0;  // 0 to 1, for fading in

void fragment() {
	vec3 blurred = vec3(0.0);
	for (int i = 0; i < 12; i++) {
		float turn = float(i) * 2.39996;
		vec2 step = vec2(cos(turn), sin(turn)) * sqrt((float(i) + 0.5) / 12.0) * 14.0 * strength;
		blurred += textureLod(screen, SCREEN_UV + step * SCREEN_PIXEL_SIZE, 3.2 * strength).rgb;
	}
	float dark = mix(0.42, 0.16, smoothstep(0.35, 1.0, SCREEN_UV.y));
	COLOR = vec4(blurred / 12.0 * mix(1.0, dark, strength), 1.0);
}
