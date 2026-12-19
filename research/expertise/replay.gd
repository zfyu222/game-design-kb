# 只比较局部取数和重放，不读写游戏进度。
extends SceneTree

const START := 13729

func fresh(value: int) -> RandomNumberGenerator:
	var roller := RandomNumberGenerator.new()
	roller.seed = value
	return roller

func draws(roller: RandomNumberGenerator, count: int) -> Array[int]:
	var series: Array[int] = []
	for i in range(count):
		series.append(roller.randi_range(1, 6))
	return series

func _initialize() -> void:
	var roller := fresh(START)
	var begin := draws(roller, 3)
	var saved := roller.state
	var original := draws(roller, 6)

	var reset := fresh(START)
	var reset_sequence := draws(reset, 6)
	var resume := fresh(START)
	resume.state = saved
	var replay := draws(resume, 6)

	var shared := fresh(START)
	shared.state = saved
	var ornament := draws(shared, 1)
	var shifted := draws(shared, 5)

	var separate := fresh(START)
	separate.state = saved
	var scenery := fresh(9301)
	draws(scenery, 1)
	var isolated := draws(separate, 6)

	print("先用三次 ", begin, " ｜ 中途继续 ", original)
	print("只设初始种子 ", reset_sequence, " ｜ 恢复中途状态 ", replay)
	print("装饰共用 ", ornament, " ｜ 此后五次 ", shifted, " ｜ 装饰另取 ", isolated)
	var ok := replay == original and isolated == original
	ok = ok and reset_sequence == begin + original.slice(0, 3)
	ok = ok and ornament + shifted == original
	if not ok:
		push_error("抽取顺序与预期不符")
		quit(1)
		return
	print("PASS replay of a local sequence")
	quit(0)
