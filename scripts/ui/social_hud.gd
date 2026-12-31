extends CanvasLayer
## Online only: chat (Enter), the party's HP bars, invitations, the list of
## channels and players to invite (F6), and what the hero hunted meanwhile.

const CHAT_LINES := 60
const COLORS := {"all": Color(0.95, 0.93, 0.86), "party": Color(0.55, 0.85, 1.0), "system": Color(1.0, 0.82, 0.45)}

var _typing := false
var _to_party := false
var _log: RichTextLabel
var _log_plate: PanelContainer
var _channel: Button
var _field: LineEdit
var _party_box: VBoxContainer
var _party_plate: PanelContainer
var _invite: PanelContainer
var _invite_text: Label
var _invite_timer: Timer
var _window: PanelContainer
var _window_list: VBoxContainer
var _window_title: Label
var _listed := ""


func _ready() -> void:
	layer = 16
	visible = Net.online
	_build_chat()
	_build_party()
	_build_invite()
	_build_window()
	if Net.hunted:
		_build_hunted(Net.hunted)
		Net.hunted = {}
	Net.chatted.connect(_on_chatted)
	Net.party_changed.connect(_refresh_party)
	Net.party_invited.connect(_on_invited)
	_refresh_party()


func _exit_tree() -> void:
	if _typing:
		Player.input_locked = false


func _process(_delta: float) -> void:
	if _window.visible:
		_refresh_window()


func _unhandled_input(event: InputEvent) -> void:
	if visible and not Player.input_locked and event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_ENTER, KEY_KP_ENTER]:
		_field.grab_focus()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if _typing and event.is_action_pressed("ui_cancel"):
		_field.release_focus()
		get_viewport().set_input_as_handled()


# --- Chat ---

## The hero stands still while typing.
func _on_focus_entered() -> void:
	if Player.input_locked:  # an NPC's window is open
		_field.release_focus.call_deferred()
		return
	_typing = true
	Player.input_locked = true


func _on_focus_exited() -> void:
	if _typing:
		_typing = false
		Player.input_locked = false


func _on_submitted(text: String) -> void:
	if text.strip_edges() != "":
		Net.say(text, _to_party)
	_field.clear()
	_field.release_focus()


func _set_channel(to_party: bool) -> void:
	_to_party = to_party
	_channel.text = "Party" if to_party else "All"
	_channel.add_theme_color_override("font_color", COLORS["party" if to_party else "all"])


func _on_chatted(channel: String, player_name: String, text: String) -> void:
	if _log.get_paragraph_count() > CHAT_LINES:
		_log.remove_paragraph(0)
	_log_plate.show()
	Sound.play("chat")
	# add_text, not BBCode: players must not be able to style their messages.
	_log.push_color(COLORS[channel])
	_log.add_text(text if channel == "system" else "%s%s: %s" % ["[Party] " if channel == "party" else "", player_name, text])
	_log.pop()
	_log.newline()


# --- Party ---

func _refresh_party() -> void:
	_party_plate.visible = not Net.party.is_empty()
	for child in _party_box.get_children():
		child.queue_free()
	if Net.party.is_empty() and _to_party:
		_set_channel(false)
	for member in Net.party:
		var label := Label.new()
		label.text = "%s  Lv.%d" % [member.name, member.level]
		label.add_theme_font_size_override("font_size", 22)
		var line := HBoxContainer.new()
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if member == Net.party[0]:
			line.add_child(UiKit.picture(UiKit.icon("crown"), 24, UiKit.GOLD))
		line.add_child(label)
		_party_box.add_child(line)
		if member.where != "":
			var where := Label.new()
			where.text = member.where
			where.add_theme_color_override("font_color", UiKit.MUTED)
			_party_box.add_child(where)
		var bar := ProgressBar.new()
		bar.custom_minimum_size = Vector2(240, 14)
		bar.show_percentage = false
		bar.max_value = member.max_hp
		bar.value = member.hp
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_party_box.add_child(bar)


func _on_invited(player_name: String) -> void:
	_invite_text.text = "%s invites you to a party" % player_name
	_invite.show()
	Sound.play("invite")
	_invite_timer.start(Net.INVITE_SECONDS)


func _answer(accept: bool) -> void:
	_invite.hide()
	Net.party_do("accept" if accept else "decline")


# --- Player list ---

func toggle_window() -> void:
	_window.visible = not _window.visible
	Sound.play("ui_open" if _window.visible else "ui_close")
	if _window.visible:
		Net.ask_channels()
	_listed = ""


## Rebuilt only when someone comes or goes, so a click is never lost.
func _refresh_window() -> void:
	var me := multiplayer.get_unique_id()
	var member_ids := Net.party.map(func(member: Dictionary) -> int: return member.id)
	var hero: Player = get_tree().get_first_node_in_group("player")
	var in_town := hero.in_town()
	var listed := str([Net.players.keys(), member_ids, Net.channels, in_town])
	if listed == _listed:
		return
	_listed = listed
	for child in _window_list.get_children():
		child.queue_free()
	_window_title.text = "%s, channel %d" % [Zones.ALL[Net.zone].name, Net.channel]
	for entry in Net.channels:
		if entry[0] != Net.channel:
			_add_row("Channel %d  (%d players)" % entry, "Move" if in_town else "", Net.change_channel.bind(entry[0]))
	var leading: bool = member_ids.is_empty() or member_ids[0] == me
	if Net.players.is_empty():
		_add_row("Nobody else is in this channel", "", Callable())
	for id in Net.players:
		if id in member_ids:
			_add_row(Net.players[id].name + "   (party)", "Remove" if leading else "", Net.party_do.bind("remove", id))
		else:
			_add_row(Net.players[id].name, "Invite" if leading and member_ids.size() < Net.PARTY_SIZE else "", Net.party_do.bind("invite", id))
	if not member_ids.is_empty():
		_add_row("", "Leave party", Net.party_do.bind("leave"))


func _add_row(text: String, action: String, on_press: Callable) -> void:
	var row := HBoxContainer.new()
	var label := Label.new()
	label.text = text
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(label)
	if action != "":
		row.add_child(_button(action, on_press))
	_window_list.add_child(row)


# --- UI building ---

func _build_chat() -> void:
	var box := VBoxContainer.new()
	box.anchor_top = 1.0
	box.anchor_bottom = 1.0
	box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	box.offset_left = 24
	box.offset_right = 504
	box.offset_bottom = -124
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)
	_log_plate = _plate()
	_log_plate.hide()
	box.add_child(_log_plate)
	_log = RichTextLabel.new()
	_log.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_log.custom_minimum_size = Vector2(480, 200)
	_log.scroll_following = true
	_log.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_log.add_theme_font_size_override("normal_font_size", 22)
	_log.add_theme_color_override("font_outline_color", Color.BLACK)
	_log.add_theme_constant_override("outline_size", 6)
	_log_plate.add_child(_log)
	var row := HBoxContainer.new()
	box.add_child(row)
	_channel = _button("All", func() -> void: _set_channel(not _to_party and not Net.party.is_empty()))
	_channel.custom_minimum_size.x = 80
	row.add_child(_channel)
	_field = LineEdit.new()
	_field.placeholder_text = "Press Enter to chat"
	_field.max_length = Net.CHAT_LENGTH
	_field.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_field.text_submitted.connect(_on_submitted)
	_field.focus_entered.connect(_on_focus_entered)
	_field.focus_exited.connect(_on_focus_exited)
	row.add_child(_field)


func _build_party() -> void:
	_party_plate = _plate()
	_party_plate.anchor_left = 1.0
	_party_plate.anchor_right = 1.0
	_party_plate.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_party_plate.offset_right = -24
	_party_plate.offset_top = 150
	add_child(_party_plate)
	_party_box = VBoxContainer.new()
	_party_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_party_plate.add_child(_party_box)


func _build_invite() -> void:
	_invite = PanelContainer.new()
	_invite.anchor_left = 0.5
	_invite.anchor_right = 0.5
	_invite.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_invite.offset_top = 90
	_invite.hide()
	add_child(_invite)
	_invite_timer = Timer.new()
	_invite_timer.one_shot = true
	_invite_timer.timeout.connect(_invite.hide)
	add_child(_invite_timer)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	_invite.add_child(row)
	_invite_text = Label.new()
	row.add_child(_invite_text)
	row.add_child(_button("Accept", _answer.bind(true)))
	row.add_child(_button("Decline", _answer.bind(false)))


func _build_window() -> void:
	_window = PanelContainer.new()
	_window.set_anchors_preset(Control.PRESET_CENTER)
	_window.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_window.grow_vertical = Control.GROW_DIRECTION_BOTH
	_window.hide()
	add_child(_window)
	var box := VBoxContainer.new()
	_window.add_child(box)
	_window_title = Label.new()
	_window_title.add_theme_font_size_override("font_size", 26)
	box.add_child(_window_title)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(460, 320)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	_window_list = VBoxContainer.new()
	_window_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_window_list)
	box.add_child(_button("Close", _window.hide))


## Welcome back: already paid, this only tells.
func _build_hunted(hunt: Dictionary) -> void:
	var panel := PanelContainer.new()
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	panel.add_child(box)
	var minutes: int = hunt.seconds / 60
	var lines := ["Welcome back!", "Your hero had %d h %02d min to hunt." % [minutes / 60, minutes % 60],
		"Hunted: %s" % hunt.enemy, "+%d EXP     +%d Gold" % [hunt.exp, hunt.gold]]
	for id in hunt.items:
		var item := PlayerData.find_item(id)
		lines.append("%s ×%d" % [item.display_name, hunt.items[id]])
	if hunt.level_ups > 0:
		lines.append("LEVEL UP!  Lv.%d" % GameManager.player_data.level)
	for i in lines.size():
		var label := Label.new()
		label.text = lines[i]
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.add_theme_font_size_override("font_size", 32 if i == 0 else 24)
		box.add_child(label)
	var ok := _button("OK", panel.queue_free)
	ok.custom_minimum_size = Vector2(380, 50)
	box.add_child(ok)


## Without focus, so Enter and Space never press it by accident.
func _button(text: String, on_press: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(on_press)
	return button


## A dark see-through backing, so text reads on bright ground.
func _plate() -> PanelContainer:
	var plate := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.05, 0.075, 0.13, 0.62)
	style.set_corner_radius_all(8)
	style.set_content_margin_all(8)
	plate.add_theme_stylebox_override("panel", style)
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return plate
