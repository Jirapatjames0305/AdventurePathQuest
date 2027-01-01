shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, shadows_disabled;
// HP bar that always faces the camera; `fill` is the share of HP left.

uniform float fill : hint_range(0.0, 1.0) = 1.0;

void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	bool border = UV.x < 0.02 || UV.x > 0.98 || UV.y < 0.15 || UV.y > 0.85;
	ALBEDO = border ? vec3(0.05, 0.03, 0.02) : (UV.x < fill ? vec3(0.75, 0.06, 0.05) : vec3(0.12, 0.08, 0.06));
	ALPHA = 0.95;
}
