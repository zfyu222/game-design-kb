extends SceneTree

const SCENE = preload("res://game/areas/camp/camp.tscn")
var camp
var checks := 0


func _initialize() -> void:
	call_deferred("run")


func click(pt: Vector2) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = true
	event.position = pt
	camp._unhandled_input(event)


func press(code: Key) -> void:
	var event := InputEventKey.new()
	event.pressed = true
	event.keycode = code
	camp._unhandled_input(event)


func play(k: String, mouse: bool) -> void:
	if k in "PTX":
		var actor = {"P":camp.relic, "T":camp.scout, "X":camp.post}[k]
		assert(actor.visible)
		if mouse:
			click(actor.position)
			for i in range(360):
				camp._physics_process(1.0/60)
				if camp.dialogue.visible:
					break
		else:
			camp.player.position = actor.position
			press(KEY_E)
		assert(camp.dialogue.visible and not camp.walking)
		if k != "T":
			press(KEY_E)
	elif k in "DRH":
		assert(camp.choices[k].is_visible_in_tree())
		if mouse:
			click(camp.choices[k].get_global_rect().get_center())
		else:
			press(KEY_2 if k == "H" else KEY_1)
	elif k == "C":
		click(Vector2(160,130))
	else:
		press(KEY_E if k == "E" else KEY_ESCAPE)


func verify(want: Array, info: String) -> void:
	var actions := ""
	if camp.dialogue.visible:
		actions = "CEQ"
		for k in "HDR":
			if camp.choices[k].is_visible_in_tree():
				actions += k
	else:
		actions = "T" + ("P" if camp.relic.visible else "") + ("X" if camp.post.visible else "")
	var actual := [camp.whistle, camp.letter, camp.dialogue.visible, camp.shifts, camp.mailed, actions]
	assert(not camp.walking and camp.target == null, info)
	assert(camp.relic.visible == (want[0] == "ground") and camp.tag.visible == (want[1] == "held"), info)
	assert(camp.get_node("HUD/Objective").get_minimum_size().x <= 618, "目标太长 " + info)
	if camp.choices.H.is_visible_in_tree() and camp.letter == "held":
		var short := OS.get_cmdline_user_args().has("short")
		assert(camp.choices.H.text == "2  交哨换岗 · 信留在身上" + ("" if short else "，只能亲投"))
	for i in range(6):
		assert(actual[i] == want[i], "%s %s != %s" % [info, actual, want])
	checks += 1


func run() -> void:
	var rows = JSON.parse_string(FileAccess.get_file_as_string("res://cases.json"))
	for row in rows:
		for mouse in [false,true]:
			camp = SCENE.instantiate()
			root.add_child(camp)
			var info: String = row.tag + " " + row.seq + " " + str(mouse)
			verify(row.frames[0],info)
			for i in row.seq.length():
				play(row.seq[i],mouse)
				verify(row.frames[i+1],info + " " + str(i+1))
			camp.free()
	print("PASS letter ",rows.size()," routes x 2, ",checks," snapshots")
	quit()
