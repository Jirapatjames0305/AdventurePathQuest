extends Node
## QuestManager — autoload singleton.
## Guild hunting quests: accept at the guild NPC, kills in Blackwood count
## toward them automatically (GameManager.apply_victory_rewards), then come
## back to claim gold + EXP.

## Each: id, title, target enemy display_name, where it lives, count, reward gold, reward EXP.
## `class`: a trial, open from PlayerData.CLASS_LEVELS on, that leads to this class of the job.
const QUESTS := [
	{"id": "wolf_cull", "title": "Wolf Cull", "target": "Forest Wolf", "zone": "Blackwood", "count": 3, "gold": 25, "exp": 60},
	{"id": "boar_trouble", "title": "Boar Trouble", "target": "Wild Boar", "zone": "Blackwood", "count": 2, "gold": 30, "exp": 80},
	{"id": "alpha_hunt", "title": "Hunt the Alpha", "target": "Alpha Wolf", "zone": "Blackwood", "count": 1, "gold": 60, "exp": 150},
	{"id": "trial_2", "title": "The Trial", "target": "Crystal Golem", "zone": "the Crystal Caves", "count": 1, "gold": 0, "exp": 0, "class": 2},
]

enum State { AVAILABLE, ACTIVE, READY, CLAIMED }


## This player's entry for a quest, created on first use.
func _entry(id: String) -> Dictionary:
	var quests := GameManager.player_data.quests
	if not quests.has(id):
		quests[id] = {"state": State.AVAILABLE, "progress": 0}
	return quests[id]


func state(id: String) -> State:
	return _entry(id).state


func progress(id: String) -> int:
	return _entry(id).progress


## Trials wait for the hero's level.
func is_open(id: String) -> bool:
	var quest := _quest(id)
	var data := GameManager.player_data
	return not quest.is_empty() and (not quest.has("class")
		or data.character_id != "beginner" and data.rank == quest.class - 1 and data.level >= PlayerData.CLASS_LEVELS[quest.class])


func accept(id: String) -> void:
	if is_open(id) and state(id) == State.AVAILABLE:
		_entry(id).state = State.ACTIVE


## Called after every won battle.
func record_kill(enemy_name: String) -> void:
	for quest in QUESTS:
		var entry: Dictionary = _entry(quest.id)
		if entry.state == State.ACTIVE and quest.target == enemy_name:
			entry.progress = mini(entry.progress + 1, quest.count)
			if entry.progress >= quest.count:
				entry.state = State.READY


## Pays out a finished quest. Returns the number of level-ups it caused.
func claim(id: String) -> int:
	if _quest(id).is_empty() or state(id) != State.READY:
		return 0
	var quest := _quest(id)
	_entry(id).state = State.CLAIMED
	GameManager.player_data.gold += quest.gold
	if quest.has("class"):
		GameManager.player_data.rank = quest.class
	var level_ups := GameManager.player_data.gain_exp(quest.exp)
	SaveManager.save_game()
	return level_ups


func _quest(id: String) -> Dictionary:
	for quest in QUESTS:
		if quest.id == id:
			return quest
	return {}
