extends SceneTree
## Builds the project-wide UI theme (roadmap V6, chosen 2026-10-20):
## "Dark glass, gold rim"; since 2026-12-31 navy glass, thin cream lines and
## cream pills; since 2027-01-01 the font Itim, which has Thai letters.
## Run: Godot --headless --path . --script res://scripts/tools/build_theme.gd
## Writes res://themes/frontier_theme.tres (set as gui/theme/custom).

const OUT := "res://themes/frontier_theme.tres"
const FONT := "res://assets/fonts/Itim-Regular.ttf"

const GLASS := Color(0.07, 0.098, 0.165, 0.93)
const CREAM := Color(0.945, 0.918, 0.843)
const INK := Color(0.11, 0.13, 0.2)
const LINE := Color(0.86, 0.82, 0.71, 0.45)
const GOLD := Color(0.89, 0.72, 0.4)
const BUTTON := Color(0.145, 0.185, 0.285, 0.95)
const BUTTON_HOVER := Color(0.22, 0.27, 0.4)
const BUTTON_OFF := Color(1, 1, 1, 0.06)
const TEXT := Color(0.955, 0.945, 0.91)
const MUTED := Color(0.66, 0.7, 0.79)
const HP_FILL := Color(0.8, 0.29, 0.27)


func _initialize() -> void:
	var theme := Theme.new()
	_panels(theme)
	_buttons(theme)
	_text(theme)
	_bars(theme)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://themes"))
	var err := ResourceSaver.save(theme, OUT)
	print("[THEME] saved %s (%s)" % [OUT, error_string(err)])
	quit(0 if err == OK else 1)


func _box(bg: Color, border: Color, width: int, radius: int, margin_h := 14, margin_v := 10) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = bg
	box.border_color = border
	box.set_border_width_all(width)
	box.set_corner_radius_all(radius)
	box.content_margin_left = margin_h
	box.content_margin_right = margin_h
	box.content_margin_top = margin_v
	box.content_margin_bottom = margin_v
	box.anti_aliasing = true
	return box


func _panels(theme: Theme) -> void:
	var glass := _box(GLASS, LINE, 1, 14, 18, 14)
	glass.shadow_color = Color(0, 0, 0, 0.4)
	glass.shadow_size = 10
	glass.shadow_offset = Vector2(0, 4)
	theme.set_stylebox("panel", "PanelContainer", glass)
	theme.set_stylebox("panel", "Panel", glass)
	var line := StyleBoxLine.new()
	line.color = Color(LINE, 0.22)
	line.thickness = 1
	theme.set_stylebox("separator", "HSeparator", line)
	theme.set_constant("separation", "HSeparator", 10)


func _buttons(theme: Theme) -> void:
	_button_kind(theme, "Button", BUTTON, BUTTON_HOVER, LINE, TEXT)
	# The one thing to do in a window.
	theme.set_type_variation("PrimaryButton", "Button")
	_button_kind(theme, "PrimaryButton", CREAM, Color.WHITE, GOLD, INK)


func _button_kind(theme: Theme, kind: String, normal: Color, hover: Color, line: Color, text: Color) -> void:
	theme.set_stylebox("normal", kind, _box(normal, line, 1, 24))
	theme.set_stylebox("hover", kind, _box(hover, GOLD, 1, 24))
	theme.set_stylebox("pressed", kind, _box(CREAM, GOLD, 1, 24))
	theme.set_stylebox("hover_pressed", kind, _box(Color.WHITE, GOLD, 1, 24))
	theme.set_stylebox("disabled", kind, _box(BUTTON_OFF, Color(LINE, 0.12), 1, 24))
	theme.set_stylebox("focus", kind, StyleBoxEmpty.new())
	theme.set_color("font_color", kind, text)
	theme.set_color("font_hover_color", kind, text)
	theme.set_color("font_focus_color", kind, text)
	theme.set_color("font_pressed_color", kind, INK)
	theme.set_color("font_hover_pressed_color", kind, INK)
	theme.set_color("font_disabled_color", kind, Color(MUTED, 0.75))
	theme.set_color("icon_normal_color", kind, text)
	theme.set_color("icon_hover_color", kind, text)
	theme.set_color("icon_pressed_color", kind, INK)
	theme.set_color("icon_hover_pressed_color", kind, INK)
	theme.set_color("icon_disabled_color", kind, Color(MUTED, 0.75))


func _text(theme: Theme) -> void:
	var font := FontVariation.new()
	font.base_font = load(FONT)
	font.variation_embolden = 0.35  # Itim alone is thin at the sizes of the HUD
	theme.default_font = font
	theme.set_color("font_color", "Label", TEXT)
	theme.set_color("font_outline_color", "Label", Color(0, 0, 0, 0.75))
	# Thin dark outline keeps cream text readable over bright 3D scenes too.
	theme.set_constant("outline_size", "Label", 5)
	theme.set_color("default_color", "RichTextLabel", TEXT)
	theme.set_color("font_color", "LineEdit", TEXT)
	theme.set_color("font_placeholder_color", "LineEdit", MUTED)
	theme.set_stylebox("normal", "LineEdit", _box(Color(0, 0, 0, 0.3), LINE, 1, 24))
	theme.set_stylebox("focus", "LineEdit", _box(Color(0, 0, 0, 0), GOLD, 1, 24))
	theme.set_stylebox("panel", "PopupMenu", _box(Color(GLASS, 1.0), LINE, 1, 10))
	theme.set_stylebox("hover", "PopupMenu", _box(BUTTON_HOVER, BUTTON_HOVER, 0, 6))
	theme.set_color("font_color", "PopupMenu", TEXT)


func _bars(theme: Theme) -> void:
	theme.set_stylebox("background", "ProgressBar", _box(Color(0, 0, 0, 0.45), Color(LINE, 0.3), 1, 8, 0, 0))
	theme.set_stylebox("fill", "ProgressBar", _box(HP_FILL, Color(0, 0, 0, 0), 0, 8, 0, 0))
	theme.set_color("font_color", "ProgressBar", TEXT)
	theme.set_color("font_outline_color", "ProgressBar", Color(0, 0, 0, 0.8))
	theme.set_constant("outline_size", "ProgressBar", 4)
	theme.set_stylebox("scroll", "VScrollBar", _box(Color(0, 0, 0, 0.25), Color(0, 0, 0, 0), 0, 4, 4, 4))
	theme.set_stylebox("slider", "HSlider", _box(Color(0, 0, 0, 0.45), Color(LINE, 0.3), 1, 4, 4, 4))
	for state in ["", "_highlight", "_pressed"]:
		theme.set_stylebox("grabber" + state, "VScrollBar", _box(Color(CREAM, 0.55 if state == "" else 0.85), Color(0, 0, 0, 0), 0, 4, 4, 4))
	for state in ["", "_highlight"]:
		theme.set_stylebox("grabber_area" + state, "HSlider", _box(GOLD, Color(0, 0, 0, 0), 0, 4, 4, 4))
