extends CanvasLayer
## Talk to NPCs, open chests and look at players' stalls: when the hero is within INTERACT_RANGE of an NPC, a prompt
## shows "[F] Name — Role". Pressing F starts a conversation (TalkView); its first
## answer opens that NPC's window — a shop (general store / weapon upgrades /
## magic shop), the guild quest board or the inn.
## Meanwhile the hero can't move; Esc ends it, F or Close shut the window.

const INTERACT_RANGE := 3.0
const HUNTS_SHOWN := 4

## What the hero says to see the NPC's window.
const ASK := {"quests": "Show me the quest board", "store": "Let me see your goods", "magic": "Let me see your potions", "smith": "I need work done on a weapon", "rest": "I'd like a bed for the night"}

@export var player_path: NodePath

var _player: Node3D
var _nearest: Npc
var _chest: WorldChest
var _stall := -1  # place on the plaza, see Stalls
var _open_npc: Npc
## The guild's window shows the jobs to choose from.
var _choosing := false
var _confirm: ConfirmationDialog
var _prompt: PanelContainer
var _prompt_text: Label
var _talk: TalkView
var _dialog: PanelContainer
var _dialog_title: Label
var _dialog_sub: HBoxContainer
var _dialog_list: VBoxContainer


func _ready() -> void:
	layer = 20
	_player = get_node(player_path)
	_build_prompt()
	_talk = TalkView.new()
	_talk.chosen.connect(_answer)
	add_child(_talk)
	_build_dialog()
	_build_confirm()
	GameManager.player_changed.connect(_on_player_changed)


func _process(_delta: float) -> void:
	_nearest = _find_nearest()
	_chest = _find_chest()
	_stall = _find_stall()
	_prompt.visible = (_nearest != null or _chest != null or _stall >= 0) and _open_npc == null
	if _nearest == null and _chest:
		_prompt_text.text = _chest.prompt()
	elif _nearest == null and _stall >= 0:
		_prompt_text.text = "Your stall" if GameManager.player_data.is_selling() else "%s's stall" % Net.stalls[_stall].name
	elif _prompt.visible:
		_prompt_text.text = "%s  —  %s" % [_nearest.display_name, _nearest.role]


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact"):
		if _dialog.visible:
			_close()
		elif _open_npc:
			_talk.go_on()
		elif Player.input_locked:  # another window is open
			return
		elif _nearest:
			_open(_nearest)
		elif _chest:
			GameManager.act("chest", _chest.id)
		elif GameManager.player_data.is_selling():
			get_node("../StallWindow").open_own()
		elif _stall >= 0:
			get_node("../StallWindow").open_stall(_stall)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("ui_cancel") and _open_npc:
		_close()
		get_viewport().set_input_as_handled()
	elif _open_npc and (event.is_action_pressed("move_up") or event.is_action_pressed("move_down")):
		_talk.move_light(-1 if event.is_action_pressed("move_up") else 1)
		get_viewport().set_input_as_handled()


func is_open() -> bool:
	return _open_npc != null


func _find_nearest() -> Npc:
	var best: Npc = null
	var best_distance := INTERACT_RANGE
	for npc: Npc in get_tree().get_nodes_in_group("npc"):
		var flat := npc.global_position - _player.global_position
		flat.y = 0.0
		if flat.length() < best_distance:
			best_distance = flat.length()
			best = npc
	return best


func _find_chest() -> WorldChest:
	for chest: WorldChest in get_tree().get_nodes_in_group("chest"):
		if not chest.is_open and chest.global_position.distance_to(_player.global_position) < INTERACT_RANGE:
			return chest
	return null


## The nearest open stall within reach, or -1.
func _find_stall() -> int:
	var at := Vector3(_player.global_position.x, 0, _player.global_position.z)
	var best := -1
	for place: int in Net.stalls:
		var gap := Stalls.position_of(place).distance_to(at)
		if gap < Stalls.REACH and (best < 0 or gap < Stalls.position_of(best).distance_to(at)):
			best = place
	return best


func _open(npc: Npc) -> void:
	_open_npc = npc
	Player.input_locked = true
	_talk.open(npc)
	_say(npc.greeting)
	Sound.play("ui_open")


func _say(line: String) -> void:
	_talk.say(line, [ASK[_open_npc.service], _open_npc.topic[0], "Goodbye"])


func _answer(index: int) -> void:
	match index:
		0: _open_service()
		1: _say(_open_npc.topic[1])
		2: _close()


func _open_service() -> void:
	_choosing = false
	_dialog_title.text = "%s's %s" % [_open_npc.display_name, _open_npc.role]
	_dialog_title.add_theme_color_override("font_color", _open_npc.marker_color.lightened(0.3))
	_refresh()
	_talk.close()
	_dialog.show()
	Sound.play("ui_open")


func _close() -> void:
	_open_npc = null
	_confirm.hide()
	Player.input_locked = false
	_talk.close()
	_dialog.hide()
	Sound.play("ui_close")


func _refresh() -> void:
	for child in _dialog_list.get_children():
		child.queue_free()
	var player := GameManager.player_data
	var weapon: ItemData = player.equipped_weapon()
	for child in _dialog_sub.get_children():
		child.queue_free()
	_dialog_sub.add_child(UiKit.gold_chip(UiKit.number(player.gold)))
	_dialog_sub.add_child(UiKit.chip(UiKit.icon("heart"), "%d / %d" % [player.hp, player.max_hp], UiKit.TEXT, UiKit.WORSE))
	_dialog_sub.add_child(UiKit.chip(UiKit.icon("sword"), player.item_name(weapon) if weapon else "No weapon", UiKit.TEXT, UiKit.MUTED))
	_dialog_sub.add_child(UiKit.chip(UiKit.icon("star"), "Lv. %d" % player.level, UiKit.TEXT, UiKit.GOLD))
	if _choosing and player.may_choose_job():
		_fill_jobs()
	elif _open_npc.service == "quests":
		if player.character_id == "beginner":
			_dialog_list.add_child(UiKit.row(UiKit.picture_card(UiKit.icon("star"), UiKit.JOB_COLOURS.beginner, 60), "Choose your job",
				["What do you want to become?" if player.may_choose_job() else "From Lv. %d on   ·   you are Lv. %d" % [PlayerData.JOB_LEVEL, player.level]],
				"Choose", player.may_choose_job(), _show_jobs))
		_fill_quests()
		if Net.online:
			_fill_hunting()
	elif _open_npc.service == "rest":
		var tired := player.hp < player.max_hp
		_dialog_list.add_child(UiKit.row(UiKit.picture_card(UiKit.icon("rest"), UiKit.RARITY_COLOURS.rare, 60), "A bed for the night",
			["Brings back all your HP   ·   free for adventurers" if tired else "You are well rested."], "Rest", tired, GameManager.act.bind("rest")))
	else:
		_fill_shop(TownNpcs.SHOPS[_open_npc.service])
		if _open_npc.service == "store":
			_fill_selling()
		elif _open_npc.service == "smith":
			_dialog_list.add_child(HSeparator.new())
			_dialog_list.add_child(UiKit.upgrade_row())


func _show_jobs() -> void:
	_choosing = true
	_refresh()


func _fill_jobs() -> void:
	for id in CharacterModel.jobs():
		var info := CharacterModel.info(id)
		_dialog_list.add_child(UiKit.row(UiKit.picture_card(UiKit.icon(info.icon), UiKit.JOB_COLOURS[id], 60), info.name, [info.blurb],
			"Become one", true, _ask_job.bind(id)))


func _ask_job(id: String) -> void:
	_confirm.title = "Become %s?" % CharacterModel.a_name(id)
	_confirm.dialog_text = "This is for good: you can't change your job later."
	_confirm.set_meta("job", id)
	_confirm.popup_centered()


func _fill_shop(shop: String) -> void:
	var player := GameManager.player_data
	for item in ShopManager.get_stock(shop):
		var details := UiKit.offer(item)
		var action := "Forge" if item.materials else "Buy"
		var enabled := ShopManager.can_buy(item)
		if item.type == "weapon" and player.has_item(item.id):
			var equipped: bool = player.equipped_weapon() == player.inventory[item.id].item
			action = "Equipped" if equipped else "Equip"
			enabled = not equipped
		_dialog_list.add_child(UiKit.row(UiKit.item_card(item), player.item_name(item), details, action, enabled, _on_item.bind(item)))


## The general store takes all monster materials but the epic ones at once; the bag sells one kind.
func _fill_selling() -> void:
	var gold := 0
	for price in ShopManager.offers().values():
		gold += price
	_dialog_list.add_child(HSeparator.new())
	var details := [UiKit.gold_chip(UiKit.number(gold)), "for all but epic ones   ·   the smith needs them for upgrades"] if gold > 0 else ["You have none. Monsters drop them."]
	_dialog_list.add_child(UiKit.row(UiKit.picture_card(UiKit.icon("bag"), UiKit.RARITY_COLOURS.rare, 60), "Sell all monster materials", details,
		"Sell all", gold > 0, GameManager.act.bind("sell", "")))


func _on_item(item: ItemData) -> void:
	if not (item.type == "weapon" and GameManager.player_data.has_item(item.id)):
		GameManager.act("buy", item.id)
	if item.type == "weapon":
		GameManager.act("equip", item.id)  # weapon upgrades are equipped straight away


func _on_player_changed(result: Dictionary) -> void:
	if result.get("found", "") != "":
		get_tree().call_group("toaster", "show_toast", result.found)
	if _dialog.visible:
		_refresh()


func _fill_quests() -> void:
	var data := GameManager.player_data
	for quest in QuestManager.QUESTS:
		var title: String = quest.title
		var reward := "%d gold, %d EXP" % [quest.gold, quest.exp]
		if quest.has("class"):
			if data.character_id == "beginner" or data.rank >= quest.class:
				continue
			reward = "you become a %s" % CharacterModel.title(data.character_id, quest.class)
			title = "Trial of the %s" % CharacterModel.title(data.character_id, quest.class)
		var state := QuestManager.state(quest.id)
		var details := "Defeat %d × %s   ·   %s" % [quest.count, quest.target, reward]
		var action := "Accept"
		var enabled := QuestManager.is_open(quest.id)
		if not enabled:
			details = "From Lv. %d on   ·   you are Lv. %d" % [PlayerData.CLASS_LEVELS[quest.class], data.level]
		match state:
			QuestManager.State.ACTIVE:
				details = "In %s: %d / %d %s defeated" % [quest.zone, QuestManager.progress(quest.id), quest.count, quest.target]
				action = "In progress"
				enabled = false
			QuestManager.State.READY:
				details = "Complete! Reward: %s" % reward
				action = "Claim"
			QuestManager.State.CLAIMED:
				details = "Done — thank you, adventurer."
				action = "Claimed"
				enabled = false
		_dialog_list.add_child(UiKit.row(UiKit.picture_card(UiKit.icon("quest"), UiKit.RARITY_COLOURS.legendary, 60), title, [details], action, enabled, _on_quest.bind(quest.id)))


## Where the hero hunts while the player is logged out: the monsters they have
## met that suit their level best, and the current choice.
func _fill_hunting() -> void:
	var data := GameManager.player_data
	var known := OfflineHunt.targets().filter(func(enemy: EnemyData) -> bool: return data.kills.has(enemy.display_name))
	known.sort_custom(func(a: EnemyData, b: EnemyData) -> bool:
		if (a.display_name == data.hunting) != (b.display_name == data.hunting):
			return a.display_name == data.hunting
		return absi(a.level - data.level) < absi(b.level - data.level))
	_dialog_list.add_child(HSeparator.new())
	_dialog_list.add_child(UiKit.label("While you are logged out, your hero hunts:", 22))
	if known.is_empty():
		_dialog_list.add_child(UiKit.label("Defeat some monsters first.", 18, UiKit.MUTED))
	for enemy: EnemyData in known.slice(0, HUNTS_SHOWN):
		var details := "Defeat %d by hand to unlock   ·   %d so far" % [OfflineHunt.KILLS_NEEDED, data.kills[enemy.display_name]]
		var free := OfflineHunt.unlocked(data, enemy)
		if free:
			var each := enemy.exp_reward * enemy.exp_factor(data.level)
			details = "%d EXP and %d gold each   ·   up to one level in 8 hours" % [roundi(each), enemy.gold_reward]
		var chosen := enemy.display_name == data.hunting
		_dialog_list.add_child(UiKit.row(null, "%s  Lv.%d" % [enemy.display_name, enemy.level], [details],
			"Chosen" if chosen else "Choose", free and not chosen, GameManager.act.bind("hunt", enemy.display_name)))


func _on_quest(id: String) -> void:
	GameManager.act("accept" if QuestManager.state(id) == QuestManager.State.AVAILABLE else "claim", id)


# --- UI building ---

## Bottom-centre "[F] Name — Role" prompt.
func _build_prompt() -> void:
	_prompt = PanelContainer.new()
	_prompt.anchor_left = 0.5
	_prompt.anchor_right = 0.5
	_prompt.anchor_top = 1.0
	_prompt.anchor_bottom = 1.0
	_prompt.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_prompt.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_prompt.offset_bottom = -120
	_prompt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_prompt)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	_prompt.add_child(row)
	row.add_child(UiKit.key_cap("F", 28))
	_prompt_text = UiKit.label("", 28)
	_prompt_text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(_prompt_text)
	_prompt.hide()


func _build_confirm() -> void:
	_confirm = ConfirmationDialog.new()
	_confirm.ok_button_text = "Yes, for good"
	_confirm.confirmed.connect(func() -> void: GameManager.act("job", _confirm.get_meta("job")))
	add_child(_confirm)


## Centred window: title, player status line, list of rows, close button.
func _build_dialog() -> void:
	_dialog = PanelContainer.new()
	_dialog.anchor_left = 0.5
	_dialog.anchor_right = 0.5
	_dialog.anchor_top = 0.5
	_dialog.anchor_bottom = 0.5
	_dialog.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_dialog.grow_vertical = Control.GROW_DIRECTION_BOTH
	_dialog.custom_minimum_size = Vector2(820, 0)
	add_child(_dialog)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 14)
	_dialog.add_child(box)
	_dialog_title = UiKit.label("", 34)
	_dialog_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(_dialog_title)
	_dialog_sub = HBoxContainer.new()
	_dialog_sub.alignment = BoxContainer.ALIGNMENT_CENTER
	_dialog_sub.add_theme_constant_override("separation", 28)
	box.add_child(_dialog_sub)
	box.add_child(HSeparator.new())
	_dialog_list = VBoxContainer.new()
	_dialog_list.add_theme_constant_override("separation", 10)
	box.add_child(_dialog_list)
	box.add_child(HSeparator.new())
	var close := Button.new()
	close.text = "Close  [F / Esc]"
	close.custom_minimum_size = Vector2(0, 50)
	close.add_theme_font_size_override("font_size", 22)
	close.focus_mode = Control.FOCUS_NONE
	close.pressed.connect(_close)
	box.add_child(close)
	_dialog.hide()
