extends "res://game/areas/camp/camp.gd"

# 只在临时场景里替换原任务。保留原地图、走近判定、角色和 HUD。
var whistle := "ground"
var letter := "held"
var shifts := 0
var mailed := 0
var talking := false
var post := Node2D.new()
var tag := Label.new()
var choices := {}
var notice := ""
var explicit_warning := true
var family := Label.new()
const SLOT := {"D": 14, "R": 14, "H": 168}


func _ready() -> void:
	explicit_warning = not OS.get_cmdline_user_args().has("short")
	$HUD.add_child(family)
	family.position = Vector2(112, 15)
	family.add_theme_font_size_override("font_size", 12)
	family.add_theme_color_override("font_color", Color("ffe7bd"))
	family.text = "今晚是妹妹小满的生日。她盼着你的信，又不想营里的人打听她。"
	$Actors.add_child(post)
	post.position = Vector2(542, 205)
	post.draw.connect(func():
		post.draw_rect(Rect2(-10,-20,20,20),Color("943934"))
		post.draw_rect(Rect2(-8,-16,16,3),Color("ffde96"))
		post.draw_line(Vector2(-12,-22),Vector2(12,-22),Color("fff6cd"),3))
	$HUD.add_child(tag)
	tag.position = Vector2(468, 138)
	tag.text = "东口密箱 · 亲投即寄出"
	tag.add_theme_font_size_override("font_size", 12)
	tag.add_theme_color_override("font_color", Color("ffe49b"))
	tag.add_theme_constant_override("outline_size", 4)
	$HUD/Objective.position = Vector2(18, 34)
	dialogue.position = Vector2(24, 226)
	dialogue.size = Vector2(592, 126)
	$HUD/Dialogue/Continue.position = Vector2(436, 82)
	$HUD/Dialogue/Continue.text = "空白 / E / Esc  关闭"
	for key in SLOT:
		var item := Label.new()
		item.position = Vector2(SLOT[key], 74)
		item.size = Vector2(144 if key != "H" else 248, 32)
		item.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		item.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		item.add_theme_font_size_override("font_size", 12)
		var style := StyleBoxFlat.new()
		style.bg_color = Color("275949" if key != "H" else "744626")
		style.set_corner_radius_all(4)
		item.add_theme_stylebox_override("normal",style)
		item.mouse_filter = Control.MOUSE_FILTER_IGNORE
		dialogue.add_child(item)
		choices[key] = item
	# 由同一入口处理整次点击，避免选项点击又被当作关窗或移动。
	for child in $HUD.find_children("*","Control",true,false):
		child.mouse_filter = Control.MOUSE_FILTER_IGNORE
	super._ready()


func _refresh() -> void:
	var goal: String = {"ground":"西北松树下拾哨", "held":"找林岚交哨换岗", "returned":"已换岗"}[whistle]
	var status: String = {"held":"信在你手里", "stored":"林岚暂存，可取回", "carried":"巡夜人已带信走，收信人的名字传遍了营地", "posted":"信已入密箱，明早出发，营里没人听到名字"}[letter]
	var route := "东口亲投保密，明早到。交哨时寄存的信今晚到，巡夜人会当众喊名字。"
	if whistle == "returned":
		route = "巡夜人走了，还能去东口亲投。" if letter == "held" else "再找林岚聊聊。关窗后按 R 重来。"
	elif letter == "posted":
		route = "换岗不影响已经投进密箱的信。"
	$HUD/Objective.text = goal + "   /   " + status + "     ·     " + route
	$HUD/Objective.add_theme_font_size_override("font_size", 11)
	relic.visible = whistle == "ground"
	post.visible = letter == "held"
	tag.visible = post.visible
	scout.marker = "?" if whistle == "held" else ("!" if whistle == "ground" else "")
	scout.queue_redraw()
	choices.D.visible = talking and letter == "held" and shifts == 0
	choices.R.visible = talking and letter == "stored"
	choices.H.visible = talking and whistle == "held"
	choices.D.text = "1  暂存，交哨前可取"
	choices.R.text = "1  取回家信"
	choices.H.text = "2  交哨换岗 · " + str({"held":"信留在身上，只能亲投","stored":"现在捎走，不能取回","posted":"信已亲投","carried":""}[letter])
	if not explicit_warning and letter == "held":
		choices.H.text = "2  交哨换岗 · 信留在身上"
	if talking:
		var line := "西北松树下有枚铜哨，能帮我带回来吗？" if whistle == "ground" else "把哨子交给我，巡夜人马上就走。"
		if shifts:
			line = "巡夜人已经出发了。"
			if letter == "carried":
				line = "刚才好几个人来问，小满还住在镇上吗？我没说。"
			elif letter == "posted":
				line = "交完班，大伙就散了。你也早点回家吧。"
		$HUD/Dialogue/Line.text = (line if notice == "" else notice) + "\n" + (route if not shifts or letter == "held" else "按 E 关窗，按 R 重来。")


func _nearby() -> Node2D:
	if post.visible and player.position.distance_to(post.position) <= REACH:
		return post
	return super._nearby()


func _physics_process(delta: float) -> void:
	super._physics_process(delta)
	if not dialogue.visible and _nearby() == post:
		hint.text = "E  ·  亲投家信，寄出不可撤"


func _unhandled_input(event: InputEvent) -> void:
	var click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	var key: bool = event is InputEventKey and event.pressed and not event.echo
	if not dialogue.visible:
		if key and event.keycode == KEY_R:
			get_tree().reload_current_scene()
			return
		if click and post.visible and make_input_local(event).position.distance_to(post.position + Vector2.UP * 8) < 24:
			target = post
			destination = post.position
			walking = true
			queue_redraw()
			return
		super._unhandled_input(event)
		return
	for k in choices:
		var button: Label = choices[k]
		if not button.visible:
			continue
		if (click and button.get_global_rect().has_point(make_input_local(event).position)) or (key and event.keycode == (KEY_2 if k == "H" else KEY_1)):
			_select(k)
			return
	super._unhandled_input(event)
	if not dialogue.visible:
		talking = false
		_refresh()


func _interact(actor: Node2D) -> void:
	if actor == null or not actor.visible:
		return
	_stop()
	talking = actor == scout
	notice = ""
	if actor == post:
		letter = "posted"
		mailed += 1
		$HUD/Dialogue/Speaker.text = "东口密箱"
		$HUD/Dialogue/Line.text = "咔哒。信封滑进锁箱。明早邮车出发，今晚没人知道信寄给谁。"
	elif actor == relic:
		whistle = "held"
		$HUD/Dialogue/Speaker.text = "铜哨"
		$HUD/Dialogue/Line.text = "松针下有枚铜哨。先找林岚聊聊，交不交哨由你决定。"
	else:
		$HUD/Dialogue/Speaker.text = "斥候  ·  林岚"
	_refresh()
	hint.hide()
	dialogue.show()


func _select(k: String) -> void:
	match k:
		"D":
			letter = "stored"
			notice = "我先收着。交哨之前，你随时能拿回去。"
		"R":
			letter = "held"
			notice = "给你。信没拆过。"
		"H":
			whistle = "returned"
			shifts += 1
			notice = "两声哨响。巡夜人背起包，走了。"
			if letter == "stored":
				letter = "carried"
				mailed += 1
				notice = "巡夜人接过信，大喊一声「给小满的！」火堆旁的人都抬起了头。"
	_refresh()
