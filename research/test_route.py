"""入口回归。只验证能否定位，不评价方案优劣。"""
import sys
sys.dont_write_bytecode=True
from route import recommend, lookup

examples=[
    ("设计","两条支线回到同一个结局","branch_convergence"),
    ("设计","怎么写出他俩很熟的感觉","character_interaction"),
    ("设计","这段交给玩家自己做主","player_agency"),
    ("设计","没有奖励，还愿意再玩一次吗","rewards_alignment"),
    ("设计","从同伴的举动看出她是怎样的人","relationship_handoff"),
    ("设计","支线无聊，想换个玩法","ideation"),
    ("设计","想反悔","confirm_action"),
    ("评审","最后一格才看清期限","last_chance"),
    ("设计","同伴听不到秘密，为什么对我发火","character_info"),
    ("研究","旧版与新版的成功率","benefit_counts"),
    ("评审","大箭头引导","discovery_checks"),
    ("设计","金币与成长曲线","resource_checks"),
    ("评审","技能检定和构筑","skill_check"),
    ("研究","读档后重复领奖","order_checks"),
]

if __name__=="__main__":
    for task,text,key in examples:
        hits=list(recommend(task,text))
        assert hits and hits[0][0]==key and hits[0][3],text
        assert len(hits)<=3 and len({h[0] for h in hits})==len(hits)
    for word,key in zip(("反悔","期限","大箭头","最后一格","交集","凭据"),
                        ("confirm_action","last_chance","discovery_checks","last_chance","benefit_counts","character_info")):
        assert lookup.lookup([word],expand=True).startswith(key+"　"),word
    for text in ("重命名贴图","给城镇写三句天气描写","给商店画一把椅子","给地上的东西加点文字"):
        assert not list(recommend("设计",text))
    many="；".join(x[1] for x in examples)
    assert len(list(recommend("设计",many)))==3
    assert len(list(recommend("设计",many,1)))==1
    assert "skill_check" in {k for k,*_ in recommend("设计","属性加点")}
    for line in ("玩家先捡东西，后接任务","先捡了哨才找人问是谁丢的","接单前已拿到货"):
        assert next(recommend("设计",line))[0]=="order_checks"
    for line in ("先拿画笔再画圆","先捡树枝再生火","接任务前看看地图"):
        assert not list(recommend("设计",line))
    for line in ("把任务太平镇的地名改掉","创意园区美术","整理任务列表"):
        assert not list(recommend("设计",line))
    assert lookup.lookup(["创意构思"],expand=True).startswith("ideation　")
    for line in ("任务太平，怎么办","怎么让任务更有趣"):
        assert next(recommend("设计",line))[0]=="ideation"
    def keys(s):
        return [k for k,*_ in recommend("设计",s)]
    assert keys("这几十步值得玩第二次，同伴可以改道") == ["rewards_alignment"]
    assert keys("想知道她下回还敢不敢去") == ["relationship_handoff"]
    assert "character_info" in keys("同伴知道秘密，想看出她是怎样的人")
    assert keys("同伴是怎样的人")[:2]==["relationship_handoff","character_info"]
    assert "character_info" in keys("看出她是怎样的人，另一人没来看")
    assert "last_chance" in keys("没有奖励，改道可能赶不上期限")
    assert keys("同伴听不到秘密") == ["character_info"]
    for line in ("选哪边都有戏","两个选项都没区别","值得自己拿主意","两条路都值得选"):
        assert keys(line)==["player_agency"]
    for line in ("我想写个有主见的商人","帮我拿主意选哪个字体","两边都一样宽","自己来画张图"):
        assert not keys(line)
    assert keys("玩家自己拿主意，但同伴不在场，怎么知道秘密")[0]=="character_info"
    assert "order_checks" in keys("跳过第一段也让玩家自己做主")
    assert keys("这段对话，怎么让人记住这个角色")[0]=="character_interaction"
    assert keys("只用对话，想让玩家自己拿主意")[0]=="player_agency"
    assert keys("对话自动提交，玩家想反悔，还是想自己拿主意")[0]=="confirm_action"
    assert keys("写两个人的默契，没在场的人不该知道秘密")[0]=="character_info"
    for line in ("隔几天还记得地图怎么走","记住我的设置","两个人抬箱子","两个人想让玩家记住路线","队友提醒玩家记住口令"):
        assert not keys(line)
    assert keys("想让人路过时自愿停下来") == ["rewards_alignment"]
    assert keys("结局不变，玩家仍然能做什么") == ["branch_convergence"]
    assert "character_info" in keys("同伴不知道秘密，怎么不改结局")
    assert keys("两件事彼此影响，先找谁都行，也能只办一件")==["order_checks"]
    assert keys("两个任务相互牵连，两人互相听不见")==["character_info","order_checks"]
    assert keys("他尤其不想让师姐知道自己怕了")==["character_info"]
    for line in ("两个窗口互相影响","先找谁做界面","林子看不见了"):
        assert not keys(line)
    for line in ("停下来拍张照","修复自愿报名的界面","不改结局字幕颜色"):
        assert not keys(line)
    for s in ("怎样构思任务之间的联系","网状叙事","两条支线怎么串起来","两件事的联系"):
        assert "quest_connections" in keys(s)
    assert keys("镇上有六个人，各有一件事，六件事彼此牵连。玩家可以从任何人开始，也可以不管比武。希望换个顺序、帮不同的人，能发现新办法，改变别人接下来能做的事，也看得见自己留下的麻烦。")==["quest_connections"]
    assert "quest_connections" in keys("让5个委托互相影响")
    assert "quest_connections" not in keys("六个窗口彼此牵连")
    assert "quest_connections" not in keys("联系程序修复战斗界面")
    for s in ("自己想个办法辨认","玩家推理","菜单别说破谜底","线索设计"):
        assert "player_deduction" in keys(s)
    assert not keys("自己选择头像")
    for line in ("玩家在岔路口看得见山顶，却走不到", "仓库抱起电池后回不去", "近路只能回程走"):
        assert "level_routes" in keys(line)
    assert keys("地标该移到哪里")==["route_design"]
    # 制作专题已覆盖排期，这句仍不应误送关卡路线。
    assert keys("项目路线图怎么排期")==["production_schedule"]
    assert not keys("换一下项目路线图的配色")
    assert keys("双方属性相同，为什么先手必胜")[0]=="initiative"
    assert keys("怪物到底要打几下才能击倒")[0]=="number_of_hits"
    assert keys("我按了格挡还是挡不住")[0]=="guard_timing"
    assert "较晚" in next(recommend("评审","重锤有预警，按了格挡还是挡不住"))[3]
    assert keys("敌人一拥而上，玩家没法还手")[0]=="counterplay"
    assert not keys("先手写一份策划案")
    assert lookup.lookup(["先手"],expand=True).startswith("initiative")
    assert keys("跑商稳赚还要送信吗")[0]=="trade_routes"
    assert keys("两个商店之间能无限刷钱")[0]=="trade_routes"
    assert keys("运费改成每箱收会怎样")[0]=="trade_rules"
    assert keys("全服金币总量怎么变")[0]=="currency_flow"
    assert keys("这个背包扩容值多少钱")[0]=="cost_curve"
    assert "一趟" in next(recommend("设计","跑商稳赚还要送信吗"))[3]
    assert not keys("给商店画个写着卖价的招牌")
    assert not keys("装备栏图标怎么换")
    assert lookup.lookup(["Cost Curve"],expand=True).startswith("cost_curve")
    assert keys("经济系统的正反馈回路会失控吗")[0]=="feedback_loop"
    assert not keys("文档里这几个词太重复了")
    assert keys("工期减半，先砍哪个功能")[0]=="project_scope"
    assert keys("开发预算不足先砍哪些功能")==["project_scope"]
    assert "resource_checks" in keys("玩家的金币预算不足")
    assert keys("砍了看台为什么交付日没提前")[0]=="production_dependencies"
    assert keys("程序和美术理解不同怎么办")[0]=="design_handoff"
    assert keys("纸面原型能验证什么")[0]=="game_prototype"
    assert keys("里程碑验收该看什么")[0]=="stage_gating"
    assert keys("雨天赛道怎么排期")[0]=="production_schedule"
    assert lookup.lookup(["Stage Gating"],expand=True).startswith("stage_gating")
    assert lookup.lookup(["决策范围"],expand=True).startswith("decision_scope")
    for line in ("原型是哪个历史人物","美术馆几点开门","游戏里的排班表","砍掉几棵树","第二关工人在等车"):
        assert not keys(line),line
    assert keys("鼠标停在第一行，键盘选了第二行，回车到底用哪个")[0]=="keyboard_focus"
    assert keys("列表刷新后选中的对象变了")[0]=="selection_persistence"
    assert keys("界面可用性测试怎么安排")[0]=="usability"
    assert keys("打开背包人物还在走")[0]=="interface_modes"
    assert keys("点了按钮没反应")[0]=="interface_feedback"
    assert keys("卖东西要不要加二次确认")[0]=="error_recovery"
    assert lookup.lookup(["Keyboard Focus"],expand=True).startswith("keyboard_focus")
    assert lookup.lookup(["映射"],expand=True).startswith("interface_mapping")
    for line in ("按年龄排序","调整鼠标速度","讨论的焦点在哪个部门","主菜单背景换颜色","换回窗口模式"):
        assert not keys(line),line
    assert keys("双人合作总是一个人指挥，另一个人只管照做怎么办")[0]=="cooperative_play"
    assert keys("联机时队友只能干等")[0]=="cooperative_play"
    assert keys("熟手带新手怎么避免代劳")[0]=="skill_differentials"
    assert keys("组队时队友只想刷分")[0]=="divergent_goals"
    assert lookup.lookup(["Skill Differentials"],expand=True).startswith("skill_differentials")
    assert lookup.lookup(["队友代劳"],expand=True).startswith("party_assist")
    for line in ("我们制作组怎么分工","同伴听不到秘密，为什么对我发火","两个人抬箱子","队友代劳检定怎么取最高"):
        assert "cooperative_play" not in keys(line)
    assert keys("怎么画核心循环")[0]=="core_loop"
    assert keys("局内战斗和局外成长怎么连起来")[0]=="nested_loops"
    assert keys("反复刷怪太无聊了")[0]=="repetitive_play"
    assert keys("如何判断玩家真的学会了")[0]=="learning_transfer"
    assert keys("复活等太久了")[0]=="waiting_time"
    assert "下一次决定" in next(recommend("设计","经营游戏的核心循环怎么画"))[3]
    assert lookup.lookup(["Core Loop"],expand=True).startswith("core_loop")
    assert not keys("给主菜单加一段循环音乐")
    assert not keys("等待资源文件加载完毕")
    for line in ("过关的人更多了，主动尝试的人反而少了","新版过关的人更多了，主动尝试的人反而少了","自己试的少了，通关的多了","试玩时提示给早了吗"):
        assert next(recommend("研究",line))[0]=="playtest_evidence"
    assert keys("试玩时什么时候该开口")[0]=="playtest_script"
    assert keys("边玩边说会影响操作吗")[0]=="thinking_aloud"
    assert keys("试玩有个极端记录")[0]=="outliers"
    assert keys("小鸭过河")[0]=="plank_playtest"
    assert lookup.lookup(["Thinking Aloud"],expand=True).startswith("thinking_aloud")
    assert lookup.lookup(["试玩证据"],expand=True).startswith("playtest_evidence")
    for line in ("菜单提前提示保存","试玩版音乐","开口说一句台词","重写战斗脚本"):
        assert not set(keys(line)) & {"playtest_evidence","playtest_script","thinking_aloud","outliers","plank_playtest"}
    for word,key in (("大家都出同一招，要不要削弱它？","strategic_interaction"),
                     ("对手会应变怎么做平衡","strategic_interaction"),
                     ("对手打法固定，怎样还击","best_response"),
                     ("纳什均衡意味着公平吗","nash_equilibrium"),
                     ("出招比例怎么算","mixed_strategy"),
                     ("怎么看收益矩阵","payoff_matrix"),
                     ("一定要做成循环克制吗","intransitive_mechanics"),
                     ("怎么设计骗招","yomi"),("押镖过山","escort_routes")):
        assert next(recommend("研究",word))[0]==key,word
    assert lookup.lookup(["Payoff Matrix"],expand=True).startswith("payoff_matrix")
    assert lookup.lookup(["Yomi"],expand=True).startswith("yomi")
    assert lookup.lookup(["支配关系"],expand=True).startswith("dominance")
    assert keys("战斗里来不及还手")[0]=="counterplay"
    for line in ("升级后的天气变化","同时亮屏","换一套主菜单","角色攻击动画做一个假动作"):
        assert not set(keys(line)) & {"strategic_interaction","mixed_strategy","yomi","payoff_matrix"}
    for phrase,key in (("两把武器平均伤害一样，为什么换了一把却经常多挨一刀？","damage_distribution"),
                       ("为什么会多挨一下","damage_distribution"),
                       ("溢出伤害怎么计算","expected_damage"),
                       ("只看标准差够吗","standard_deviation"),
                       ("多加一点血有什么影响","parameter_sensitivity"),
                       ("武馆试刀","training_dummy"),
                       ("伤害浮动","number_of_hits"),("谁先出手","initiative")):
        assert next(recommend("研究",phrase))[0]==key,phrase
    assert lookup.lookup(["Damage Distribution"],expand=True).startswith("damage_distribution")
    assert lookup.lookup(["标准差"],expand=True).startswith("standard_deviation")
    for phrase in ("木人站在院子里","抽一张签","给玩家加一点血","更换武器外观"):
        assert not set(keys(phrase)) & {"damage_distribution","parameter_sensitivity","training_dummy","expected_damage"}
    for phrase,key in (("既想让玩家自己探索，又怕卡住，要不要自动指路？","experience_priorities"),
                       ("两个体验目标起冲突，应该先保哪个","experience_priorities"),
                       ("要不要自动指路","guidance_timing"),("导航太早会不会剧透","guidance_timing"),
                       ("目标玩家想玩什么","player_preferences"),("游戏乐趣有哪些","game_pleasures"),
                       ("Bartle 怎么分组","psychographics"),("老松树下","pine_crossroads"),
                       ("这里总迷路","route_design"),("路标不明显","discovery_checks")):
        assert keys(phrase)[0]==key,phrase
    assert lookup.lookup(["Psychographics"],expand=True).startswith("psychographics")
    assert lookup.lookup(["核心体验"],expand=True).startswith("essential_experience")
    for phrase in ("窗口导航栏怎么改","玩家背包满了","后山地图大小"):
        assert not set(keys(phrase)) & {"experience_priorities","guidance_timing","pine_crossroads"}
    assert keys("为什么能重复领奖")[0]=="order_checks"
    for phrase,key in (("只有一个下午，新玩法该做什么原型","prototype_priority"),
                       ("原型里哪一步不能省","prototype_fidelity"),("竹林挡箭","arrow_trial"),
                       ("玩家被打断后回来忘了要做什么","play_resumption"),
                       ("通勤时玩游戏","play_venue"),("第二箭已经来了","second_arrow"),
                       ("气氛不对，先改画面还是音效","game_atmosphere"),
                       ("概念图要画到多细","art_prototype"),("竹林里的一声响","bamboo_sound")):
        assert keys(phrase)[0]==key,phrase
    for phrase,key in (("Prototype Fidelity","prototype_fidelity"),("Venue","play_venue"),
                       ("Atmosphere","game_atmosphere")):
        assert lookup.lookup([phrase],expand=True).startswith(key)
    for phrase in ("角色的历史原型","今天下午开会","暂停下载","音效文件夹的位置"):
        assert not set(keys(phrase)) & {"prototype_priority","prototype_fidelity","play_resumption","game_atmosphere"}
    # 第 20–39 课，日常问法与中英文名称分别检查。
    for phrase,expected in [
        ("同一招挡住了怎么这次才松口气","stakes"),
        ("一口气打十局说明很投入吗","flow"),
        ("再来一局想试的到底是什么","insight"),
        ("连打十局第二天却不来了","return_window"),
        ("洗牌总是重复","deck_shuffle"),
        ("策划表怎么让同事接手","design_sheet"),
        ("策划表往下拖数值就错了","absolute_reference"),
        ("两条线一起涨怎么升级更慢了","balance_chart"),
        ("冷却两回合到底哪轮能出招","turn_simulation"),
        ("平均两次还有人没拿到","first_passage"),
        ("程序生成的地图看起来都一样","region_variation"),
        ("随机出的谜题无解","puzzle_solvability"),
        ("镖车过桥卡住了","actor_affordance"),
        ("每波敌人都挤在一起","enemy_waves"),
        ("随机生成的规则怎么开局就输","rule_generation"),
        ("随机生成的街区看起来很乱","generative_art"),
        ("音乐怎么跟着战斗变化","procedural_audio"),
        ("随机台词怎么避免穿帮","generated_speech"),
        ("一键随机能不能让美术再调","content_tools"),
        ("测过一千张图能保证下一张能玩吗","generator_audit"),
        ("回访只为领奖怎么办","return_window"),
        ("过了午夜算次日吗","return_window"),
    ]:
        assert keys(phrase)[:1]==[expected],(phrase,keys(phrase))
    assert set(keys("随机台词怎么知道我的秘密")) >= {"generated_speech","character_info"}
    for title,k,ref,_ in lookup.entries():
        if ref.startswith(("topics/revisit/", "topics/choices/", "topics/practice/")):
            if "#" not in ref:
                question=lookup.section(ref)[1].splitlines()[0].removeprefix("# ")
                assert keys(question)[:1]==[k],(question,keys(question))
            for term in title.split(" · "):
                assert lookup.lookup([term],expand=True).startswith(k+"　"),term
    for phrase in ("给夜市改名","战斗音乐换个文件名","随机挑一张封面","整理上周的会议记录"):
        assert not keys(phrase),(phrase,keys(phrase))
    # 口语里的条件必须成组出现。范围变动和游戏内剩余时间可以同时存在。
    for phrase,key in [
        ("对手老守左路，我还要不要分兵","best_response"),
        ("背包多装五件货值多少钱","cost_curve"),
        ("老玩家全做完了，新人还能干嘛","skill_differentials"),
        ("只剩两天工期，删什么能赶上交付","project_scope"),
    ]:
        assert keys(phrase)[0]==key,(phrase,keys(phrase))
    for phrase in ("只有半天假，这玩法好玩吗","游戏交付提前一周，怎么申请加班","操作按钮改为图标",
                   "加个按钮换装备","朋友来送信，守门人认得他吗","明天给两批玩家发奖",
                   "这辆车明天要装多少箱子","他老爱走左边","这次要不要分兵","把术语表放进背包"):
        assert not set(keys(phrase)) & {"project_scope","option_value","prototype_priority","skill_differentials",
            "level_routes","character_info","best_response","cost_curve","playtest_evidence"},phrase
    # 失败反馈。按错时间、规则提示和推理分别查，保留已有格挡与重试入口。
    for phrase,expected in [
        ("输了以后，下一把改哪里","failure_feedback"),
        ("玩家死了都不知道怎么死的","failure_feedback"),
        ("失败提示该写什么","failure_feedback"),
        ("卡了半天还不知道下次试什么","failure_feedback"),
        ("为什么每次失败都照原样重来","failure_feedback"),
        ("明明按了格挡，怎么还挨打","action_review"),
        ("不知道自己按早了还是按晚了","action_review"),
        ("按键亮了就算出招了吗","action_review"),
        ("总说手慢，其实按早了","action_review"),
        ("解谜失败只说错了够吗","puzzle_hints"),
        ("解谜提示怎么给才不剧透","puzzle_hints"),
        ("提示把答案说出来了怎么办","puzzle_hints"),
        ("玩家能自己验证猜想吗","player_deduction"),
        ("点击按钮没反应","interface_feedback"),
        ("负反馈循环","feedback_loop"),
        ("按键亮了，怎么还挨打","action_review"),
        ("解谜失败只说“错了”够吗","puzzle_hints"),
        ("解谜只告诉玩家错了行吗","puzzle_hints"),
        ("战败提示应该写什么","failure_feedback"),
    ]:
        for task in ("设计","研究","评审"):
            first=next(recommend(task,phrase),None)
            assert first and first[0]==expected and first[3],(phrase,task,first)
    assert "guard_timing" in keys("明明按了格挡，怎么还挨打")
    for term,key in (("试错","retry"),("失败反馈","failure_feedback"),("出手复盘","action_review"),("谜题提示","puzzle_hints")):
        assert lookup.lookup([term],expand=True).startswith(key+"　"),term
    for phrase in ("失败后把奖励加倍","输出格式怎么改","修改下载失败提示","提示音换首曲子","输入框改哪里","怎么给谜题改名"):
        assert not set(keys(phrase)) & {"failure_feedback","action_review","puzzle_hints"},phrase
    # 招式数量、学习负担与删减技能。保留会应变的对手、系统优雅及文字翻译入口。
    for phrase,expected in [
        ("多给几招就更自由吗","option_value"),
        ("选项越多越自由吗","option_value"),
        ("明明有十个技能，大家只按一个键","ability_use"),
        ("玩家只用普攻，要加新技能吗","ability_use"),
        ("技能太多新手记不住","ability_use"),
        ("要不要先少教两招","ability_use"),
        ("学会了翻滚，为什么实战不用","ability_use"),
        ("给了新招却没体力用","ability_use"),
        ("哪种情况下应该加一个新动作","option_value"),
        ("一招通吃怎么办","elegance"),
        ("大家只做一种菜，要加菜谱吗","option_value"),
        ("没人用的技能能删吗","remove_ability"),
        ("技能加到十招怎么还是只用一招","elegance"),
        ("大家都出同一招，要不要削弱它？","strategic_interaction"),
        ("两个选项都没区别","player_agency"),
        ("翻译选项文本","localization"),
        ("提高自由度是不是要增加选项","option_value"),
        ("为什么大家都只按一个键","ability_use"),
        ("新手按不出连招","ability_use"),
        ("能不能删除冷门技能","remove_ability"),
    ]:
        for task in ("设计","研究","评审"):
            first=next(recommend(task,phrase),None)
            assert first and first[0]==expected and first[3],(phrase,task,first)
    for term,key in (("自由度","player_freedom"),("一招通吃","elegance"),("只按一个键","ability_use"),("冷门技能","remove_ability"),("选项数量","option_value")):
        assert lookup.lookup([term],expand=True).startswith(key+"　"),term
    for phrase in ("菜单选项换个字体","给招式图标改名","新增一个键盘选项","截图只按一个键","临时删除技能图标","面馆周末营业时间"):
        assert not set(keys(phrase)) & {"option_value","ability_use","remove_ability"},phrase
    # 动机、停手和回访窗口回答不同的问题。保留相邻入口。
    for phrase,expected in [
        ("玩家为什么第二天又来了","return_reasons"),
        ("每天上线是想玩还是怕断签","return_reasons"),
        ("次日留存涨了，玩法更好玩了吗","return_reasons"),
        ("领完就走，真是为了奖励吗","return_reasons"),
        ("不想玩又怕耽误队友","return_reasons"),
        ("怕朋友白等才上线","return_reasons"),
        ("约了朋友上线算喜欢玩吗","return_reasons"),
        ("等庄稼熟了才回来收菜","return_reasons"),
        ("造好船就下线，明天只是来收船吗","return_reasons"),
        ("奖励让人想再玩，还是舍不得停","stopping_point"),
        ("再打一把就能领奖，要不要给个停手的机会","stopping_point"),
        ("每次都说再来一局，玩完又后悔","stopping_point"),
        ("次日留存怎么算","return_window"),
        ("跨过午夜领奖就走算回来吗","return_window"),
        ("没有奖励还愿意再玩吗","rewards_alignment"),
        ("第二天为什么还来玩","return_reasons"),
        ("怕漏掉签到才上线","return_reasons"),
    ]:
        for task in ("设计","研究","评审"):
            first=next(recommend(task,phrase),None)
            assert first and first[0]==expected and first[3],(phrase,task,first)
    assert "return_window" in keys("次日留存涨了，玩法更好玩了吗")
    for phrase in ("等队友复活时能做什么","今天等快递明天收货吗","打到敌人停手","会议签到表","签名文件中断签名校验","玩家读档后重复领奖"):
        assert not set(keys(phrase)) & {"return_reasons","stopping_point"},phrase
    # 拆开过关原因，同时保留已有的学习迁移、合作与短序列查询。
    for phrase,expected in [
        ("过关率涨了，是玩家练会了还是角色升级了","performance_change"),
        ("这次过了，谁学会了什么？","performance_change"),
        ("跟朋友过了，自己也会了吗","independent_coop"),
        ("连输之后，下一关能撤掉辅助吗","failure_assist"),
        ("打不过几次以后系统会不会偷偷放水","failure_assist"),
        ("连败后给补偿，赢一次就该收回吗","failure_assist"),
        ("每次都跟朋友过关，怎么知道自己会了没有","independent_coop"),
        ("换了把弓就能打过，算我进步了吗","performance_change"),
        ("同时升了级又降低了难度，怎么分清是谁起作用","performance_change"),
        ("合作通关能说明新人会了吗","independent_coop"),
        ("熟手带新手怎么避免代劳","skill_differentials"),
        ("换张地图就不会了","learning_transfer"),
        ("失败少了就是学会了吗","challenge_and_learning"),
        ("新手能过就能撤掉辅助吗","performance_change"),
        ("自动瞄准帮了多少","failure_assist"),
        ("练了十局总算过了，是我厉害了还是装备好","performance_change"),
        ("朋友每次都喊答案，他自己能行吗","independent_coop"),
        ("玩家总是瞄偏，实际却命中了","failure_assist"),
        ("连败截图能说明改概率了吗","hot_hand"),
    ]:
        for task in ("设计","研究","评审"):
            first=next(recommend(task,phrase),None)
            assert first and first[0]==expected and first[3],(phrase,task,first)
    assert keys("过关率涨了，是玩家练会了还是角色升级了")==["performance_change"]
    assert "character_info" in keys("同伴带我过关说明我自己会了吗，他知道秘密吗")
    for phrase in ("给弓换张贴图","把角色升级动画导出来","把队友的头像放大","新手教程换张封面"):
        assert not set(keys(phrase)) & {"performance_change","failure_assist","independent_coop","learning_transfer"}
    # 通读后的定向诊断。首段也要能读，避免只拿到概念 ID。
    for phrase,expected in [
        ("大家都挑新手打，怎么让人愿意找旗鼓相当的对手","rating_incentives"),
        ("新手老手都能过，这就算平衡吗","balance_target"),
        ("两颗骰子押几最容易中","dice_sum"),
        ("八个人打单循环要排几轮","round_robin"),
        ("失败少了就是学会了吗","challenge_and_learning"),
        ("想让人放松，还需要玩家做选择吗","player_experience"),
        ("玩家都看懂了，怎么还是来不及按","attention"),
        ("做饭越来越快，为什么送餐反而更慢","system_boundary"),
        ("为什么同样一句话有人听了笑有人听了生气","line_interpretation"),
        ("刷了两小时就是喜欢吗","rewards_alignment"),
    ]:
        for task in ("设计","研究","评审"):
            first=next(recommend(task, phrase), None)
            assert first and first[0]==expected and not first[3].startswith("`"),(phrase,task,first)
    assert "瞬间" in next(recommend("设计","玩家体验目标"))[3]
    assert "last_chance" in keys("玩家都看懂了，怎么还是来不及按")
    for phrase in ("画两颗骰子","挑新手教程的封面","单循环播放音乐","把放松音乐剪短","更改积分图标"):
        assert not keys(phrase),(phrase,keys(phrase))
    # 第 50–60 课。标题和中英文词条也参加上面的检查。
    for phrase,expected in [
        ("老玩家总赢，是账号强吗","pvp_growth"),
        ("外卖总迟到怪骑手吗","system_boundary"),
        ("说要救人大家只顾抢钱","rules_meaning"),
        ("纸上好玩做出来就不好玩","prototype_sequence"),
        ("下周交付还能改吗","iteration_plan"),
        ("策划作品集放什么","portfolio"),
        ("没反派故事怎么结尾","story_structure"),
        ("城里谁说了算","living_city"),
        ("过场能不能跳","scene_timing"),
        ("随机家书怎么写","story_tools"),
        ("生成内容碰到真人怎么办","generator_responsibility"),
    ]:
        assert keys(phrase)[:1]==[expected],(phrase,keys(phrase))
    for phrase in ("给老玩家换头像","取消外卖订单","把家书换个字体","导出过场动画","录入交付日期"):
        assert not keys(phrase),(phrase,keys(phrase))
    # 第 40–49 课。自然问法、混合意图和易误判的请求。
    for phrase,expected in [
        ("技能加到十招怎么还是只用一招","elegance"),
        ("生成世界先画什么","generation_model"),
        ("随机故事总穿帮","authorship"),
        ("胜率都一样还要调吗","balance_target"),
        ("自动调参出来的结果好玩吗","autotuning"),
        ("有必要换引擎吗","engine_selection"),
        ("怎样给编剧排期","writing_schedule"),
        ("自己做的游戏卖给谁","audience_fit"),
        ("写了好多背景故事用不上","playable_writing"),
        ("翻译完对话太长了","localization"),
        ("发行商只给十分钟怎么讲","pitch"),
        ("改编小说怎么让人自己玩","adaptation"),
    ]:
        assert keys(phrase)[:1]==[expected],(phrase,keys(phrase))
    assert "confirm_action" in keys("翻译完对话太长了")
    for phrase in ("翻译合同","换一张海报","发行商发来发票","晚饭做给谁吃","写一段背景音乐"):
        assert not keys(phrase),(phrase,keys(phrase))
    print("通过规则、制作与故事、玩法、提案、改编、重玩、数值表、生成内容、创意原型、游玩场合、声画氛围、基础主题、体验目标与取舍、数值设计、决策与策略、试玩与证据、制作实践、界面与可用性、多人合作、循环与学习、交易与定价、先手与格挡、关卡与折返、6 个旧漏词、3 个换序问法、4 个选择问法、任务联动与多件事问法、空匹配及混合意图检查。")
