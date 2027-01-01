extends Node
## One step of tools/test_launcher.py: checks for a release, updates if asked
## to, and prints what happened as JSON.


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var patcher := Patcher.new()
	patcher.url = args[0]
	patcher.home = args[1]
	patcher.system = "test"
	add_child(patcher)
	var size := [0]
	patcher.progressed.connect(func(_done: int, total: int) -> void: size[0] = total)
	var answer := {"reached": await patcher.check()}
	answer.newest = patcher.is_newest()
	if answer.reached and not answer.newest:
		answer.updated = await patcher.update()
	answer.version = patcher.installed().get("version", "")
	answer.problem = patcher.problem
	answer.downloaded = size[0]
	print("RESULT ", JSON.stringify(answer))
	get_tree().quit()
