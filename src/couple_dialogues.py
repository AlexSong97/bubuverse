import random
from copy import deepcopy


COUPLE_CATEGORIES = {
    "sweet": "甜蜜日常",
    "stinky": "臭臭熊日常",
    "funny": "搞笑拌嘴",
    "princess": "小仙女日常",
    "reconcile": "吵架与和好",
    "daily": "生活陪伴",
    "romantic": "浪漫时刻"
}


def scene(scene_id, category, title, animation, *lines):
    return {
        "id": scene_id,
        "category": category,
        "title": title,
        "animation": animation,
        "lines": [
            ("bubu" if index % 2 == 0 else "dudu", message)
            for index, message in enumerate(lines)
        ]
    }


COUPLE_SCENES = [

    scene(
        "sweet_01", "sweet", "早安抱抱", "hug",
        "老婆早安！快让俺抱一下！",
        "唔……人家还没睡醒呢。",
        "那就在俺怀里再睡五分钟！",
        "好叭，今天允许你抱久一点。"
    ),

    scene(
        "sweet_02", "sweet", "亲亲申请", "kiss",
        "报告老婆，俺申请一个亲亲！",
        "申请理由是什么？",
        "因为今天比昨天更爱老婆！",
        "申请通过，啵！"
    ),

    scene(
        "sweet_03", "sweet", "充电时间", "hug",
        "俺没电啦，需要老婆充电！",
        "你是充电宝还是小熊呀？",
        "俺是老婆专属的抱抱熊！",
        "过来吧，给你充满。"
    ),

    scene(
        "sweet_04", "sweet", "最可爱的小熊", "happy",
        "老婆，你知道谁最可爱吗？",
        "当然是一二啦！",
        "答对了！奖励一个布布！",
        "怎么奖励还是你自己呀！"
    ),

    scene(
        "sweet_05", "sweet", "贴贴许可证", "hug",
        "俺的贴贴许可证过期了吗？",
        "没有，是终身有效的。",
        "那俺要天天贴贴！",
        "真是一只黏人的小熊。"
    ),

    scene(
        "sweet_06", "sweet", "老婆优先", "happy",
        "最后一颗草莓给老婆！",
        "你不是也很喜欢吃吗？",
        "可是俺更喜欢老婆呀！",
        "那我们一熊一半。"
    ),

    scene(
        "sweet_07", "sweet", "偷偷想念", "hug",
        "俺刚刚偷偷想老婆了。",
        "可是我就在你旁边呀。",
        "在旁边也可以想嘛！",
        "笨蛋，过来抱抱。"
    ),

    scene(
        "sweet_08", "sweet", "专属称呼", "kiss",
        "宝宝老婆小仙女！",
        "怎么突然这么多称呼？",
        "因为一个称呼装不下俺的爱！",
        "嘴巴今天怎么这么甜！"
    ),

    scene(
        "sweet_09", "sweet", "小熊保镖", "hug",
        "俺是老婆的专属保镖！",
        "那你能保护我什么？",
        "保护老婆不被坏心情欺负！",
        "好呀，那你要一直在哦。"
    ),

    scene(
        "sweet_10", "sweet", "每日表白", "kiss",
        "老婆，俺今天也爱你！",
        "昨天不是已经说过了吗？",
        "今天的爱是今天新鲜出炉的！",
        "那我今天也爱你。"
    ),

    scene(
        "stinky_01", "stinky", "消失的臭袜子", "chase",
        "老婆，俺的袜子找不到了！",
        "被我扔掉了，臭死啦！",
        "那可是俺珍藏三年的宝贝！",
        "今晚你自己睡沙发！"
    ),

    scene(
        "stinky_02", "stinky", "螺蛳粉晚餐", "happy",
        "老婆，今晚吃螺蛳粉吧！",
        "不许在我的仙女屋里吃！",
        "可是臭臭的才香嘛！",
        "吃完记得刷牙，不然不许亲亲。"
    ),

    scene(
        "stinky_03", "stinky", "洗澡危机", "bath",
        "俺昨天已经洗过澡了！",
        "昨天是上个星期的昨天吗？",
        "小熊不需要天天洗澡嘛。",
        "臭臭熊，现在立刻去洗！"
    ),

    scene(
        "stinky_04", "stinky", "臭脚袭击", "chase",
        "老婆，闻闻俺的小脚丫！",
        "啊啊啊！拿开！",
        "这是纯天然的小熊香气！",
        "这是纯天然的生化武器！"
    ),

    scene(
        "stinky_05", "stinky", "臭豆腐外交", "eat",
        "俺给老婆买了臭豆腐！",
        "谢谢，但是请你离我远一点。",
        "闻起来臭，吃起来可香啦！",
        "那你自己享受吧，臭臭熊。"
    ),

    scene(
        "stinky_06", "stinky", "香水大战", "happy",
        "老婆为什么往俺身上喷香水？",
        "我要净化你身上的臭臭味。",
        "俺的原味小熊香没啦！",
        "终于变成一只干净的小熊了。"
    ),

    scene(
        "stinky_07", "stinky", "臭枕头", "sleep",
        "俺最喜欢这个旧枕头啦！",
        "它已经臭得有自己的生命了。",
        "那是陪伴俺多年的好朋友！",
        "你的好朋友今天必须洗澡。"
    ),

    scene(
        "stinky_08", "stinky", "变态辣火锅", "eat",
        "老板！给俺来个变态辣！",
        "等一下，你的肚子受得了吗？",
        "俺可是无敌辣椒熊！",
        "一会儿肚子疼可别找我哭。"
    ),

    scene(
        "stinky_09", "stinky", "臭鞋收藏家", "angry",
        "俺的拖鞋怎么被放到门外了？",
        "因为它们污染了我的小家！",
        "可是俺离不开它们呀！",
        "洗干净才能进门！"
    ),

    scene(
        "stinky_10", "stinky", "臭臭熊认证", "hug",
        "老婆，你嫌弃俺臭吗？",
        "非常嫌弃！",
        "那你还爱俺吗？",
        "洗完澡就抱你，臭臭熊。"
    ),

    scene(
        "funny_01", "funny", "零食失踪案", "chase",
        "老婆，俺的饼干不见了！",
        "我帮你检查了一下质量。",
        "检查需要把整包吃完吗？",
        "当然，我可是专业质检员。"
    ),

    scene(
        "funny_02", "funny", "家庭地位", "happy",
        "俺宣布，俺是一家之主！",
        "嗯？你再说一遍？",
        "俺是一家之煮，负责煮饭！",
        "这还差不多。"
    ),

    scene(
        "funny_03", "funny", "小金库", "chase",
        "俺偷偷存了五个金币！",
        "我已经发现你的小金库了。",
        "老婆给俺留一个行不行？",
        "看你今天表现。"
    ),

    scene(
        "funny_04", "funny", "体重秘密", "angry",
        "老婆，俺最近是不是胖了？",
        "你只是越来越圆润了。",
        "那俺是不是更好抱啦？",
        "也越来越沉了！"
    ),

    scene(
        "funny_05", "funny", "赖床比赛", "sleep",
        "俺宣布赖床比赛正式开始！",
        "你已经睡了三个小时了。",
        "俺要打破世界纪录！",
        "起床，不然没饭吃！"
    ),

    scene(
        "funny_06", "funny", "遥控器争夺战", "chase",
        "今天俺要看美食节目！",
        "我要看漂亮的小裙子！",
        "那我们看穿裙子吃饭的节目！",
        "你的脑袋里果然只有吃。"
    ),

    scene(
        "funny_07", "funny", "聪明小熊", "happy",
        "俺觉得自己特别聪明！",
        "那一加一等于几？",
        "等于一二和布布！",
        "数学老师听了要晕倒啦。"
    ),

    scene(
        "funny_08", "funny", "减肥计划", "eat",
        "俺决定从今天开始减肥！",
        "那你手里的蛋糕是什么？",
        "这是减肥前的告别仪式。",
        "你昨天也举行过告别仪式！"
    ),

    scene(
        "funny_09", "funny", "小熊逃跑", "chase",
        "老婆，俺突然想出去散步！",
        "你是不是不想洗碗？",
        "俺这是为了身体健康！",
        "洗完碗再健康！"
    ),

    scene(
        "funny_10", "funny", "熊生理想", "happy",
        "俺的理想是成为一只富豪熊！",
        "然后呢？",
        "买一座山那么大的零食！",
        "你可真有出息呀。"
    ),

    scene(
        "princess_01", "princess", "漂亮饭", "eat",
        "老婆，今天吃什么呀？",
        "当然要吃漂亮饭！",
        "饭长得漂亮就更好吃吗？",
        "小仙女吃饭需要仪式感！"
    ),

    scene(
        "princess_02", "princess", "新裙子", "happy",
        "老婆今天怎么这么漂亮？",
        "因为我换了新裙子呀！",
        "俺觉得老婆穿什么都漂亮！",
        "奖励你一个亲亲！"
    ),

    scene(
        "princess_03", "princess", "仙女梳妆台", "happy",
        "俺可以用老婆的梳妆台吗？",
        "你要打扮成小仙男吗？",
        "俺要成为最帅的小熊！",
        "先把脸洗干净再说。"
    ),

    scene(
        "princess_04", "princess", "东北菜", "eat",
        "老婆想吃什么？俺给你买！",
        "锅包肉！还有地三鲜！",
        "俺能顺便买点辣椒吗？",
        "不许往我的锅包肉里加辣椒！"
    ),

    scene(
        "princess_05", "princess", "购物时间", "happy",
        "老婆，购物车怎么又满了？",
        "这些都是小仙女必需品。",
        "那俺的小零食也是必需品！",
        "好吧，给你留一点预算。"
    ),

    scene(
        "princess_06", "princess", "草莓下午茶", "eat",
        "老婆，俺可以参加下午茶吗？",
        "可以，但是要优雅一点。",
        "俺能一口吃三个小蛋糕吗？",
        "你还是去旁边吃吧！"
    ),

    scene(
        "princess_07", "princess", "蝴蝶结", "happy",
        "老婆头上的蝴蝶结真好看！",
        "你也想戴一个吗？",
        "俺戴上是不是也变可爱啦？",
        "哈哈，变成布布小公主了！"
    ),

    scene(
        "princess_08", "princess", "仙女城堡", "hug",
        "俺要给老婆盖一座大城堡！",
        "里面要有粉色的房间！",
        "还要有俺的零食仓库！",
        "仓库可以有，但不许臭臭的。"
    ),

    scene(
        "reconcile_01", "reconcile", "老婆生气了", "comfort",
        "老婆，你怎么不理俺啦？",
        "哼，自己想！",
        "俺错啦，俺会认真反省的。",
        "那你以后要记住哦。"
    ),

    scene(
        "reconcile_02", "reconcile", "道歉抱抱", "reconcile",
        "对不起，俺刚才说话太凶了。",
        "你刚刚真的让我不开心。",
        "俺下次会好好说话，可以抱抱吗？",
        "嗯，我们和好吧。"
    ),

    scene(
        "reconcile_03", "reconcile", "最后一块蛋糕", "comfort",
        "老婆，俺不小心吃完蛋糕了。",
        "那是我特意留到晚上的！",
        "俺明天给你买一个新的。",
        "下次吃之前先问我哦。"
    ),

    scene(
        "reconcile_04", "reconcile", "认真倾听", "comfort",
        "老婆，俺刚才没有认真听你说话。",
        "我只是希望你能听听我的想法。",
        "你慢慢说，俺现在认真听。",
        "谢谢你愿意听我说。"
    ),

    scene(
        "reconcile_05", "reconcile", "小熊反省", "reconcile",
        "俺已经面壁思过啦。",
        "那你知道哪里做错了吗？",
        "俺应该先考虑老婆的感受。",
        "知道就好，过来吧。"
    ),

    scene(
        "reconcile_06", "reconcile", "迟到的小熊", "comfort",
        "对不起老婆，俺来晚了！",
        "我等了你好久呢。",
        "下次俺会提前告诉你。",
        "好，记得说到做到。"
    ),

    scene(
        "reconcile_07", "reconcile", "给彼此一点时间", "idle",
        "老婆，你想现在聊聊吗？",
        "我想先自己安静一会儿。",
        "好，俺就在旁边等你。",
        "等我准备好了就来找你。"
    ),

    scene(
        "reconcile_08", "reconcile", "重新牵手", "reconcile",
        "老婆，我们不要继续赌气啦。",
        "那我们把刚才的问题说清楚。",
        "好，俺们一起想办法解决。",
        "解决完再一起吃好吃的。"
    ),

    scene(
        "daily_01", "daily", "一起吃饭", "eat",
        "老婆，到吃饭时间啦！",
        "今天想吃点热乎乎的。",
        "俺给你准备一大碗好吃的！",
        "我们一起吃吧。"
    ),

    scene(
        "daily_02", "daily", "散步邀请", "walk",
        "老婆，要不要出去走走？",
        "好呀，今天想吹吹风。",
        "俺会慢慢走，等着老婆！",
        "那我们牵着手走。"
    ),

    scene(
        "daily_03", "daily", "打扫小家", "happy",
        "老婆，俺今天负责打扫卫生！",
        "真的吗？臭袜子也要洗哦。",
        "好吧，为了俺们的小家！",
        "今天的布布值得表扬。"
    ),

    scene(
        "daily_04", "daily", "一起做饭", "eat",
        "老婆，俺来当大厨！",
        "你确定不会把厨房炸掉吗？",
        "俺保证按照菜谱做！",
        "那我负责在旁边监督。"
    ),

    scene(
        "daily_05", "daily", "雨天陪伴", "hug",
        "老婆，外面下雨啦！",
        "那今天就在家里待着吧。",
        "俺们可以窝在沙发上吃零食！",
        "还可以一起看电影。"
    ),

    scene(
        "daily_06", "daily", "午睡时间", "sleep",
        "俺有一点困困的。",
        "那我们一起睡个午觉吧。",
        "老婆要盖好小被子哦。",
        "你也不许偷偷踢被子。"
    ),

    scene(
        "daily_07", "daily", "喝水提醒", "happy",
        "老婆，今天喝水了吗？",
        "好像还没有喝多少。",
        "来，俺给你准备了温水。",
        "你也要记得喝水哦。"
    ),

    scene(
        "daily_08", "daily", "辛苦的一天", "hug",
        "老婆今天是不是很累呀？",
        "嗯，今天做了好多事情。",
        "剩下的时间就好好休息吧。",
        "有你陪着就很开心啦。"
    ),

    scene(
        "romantic_01", "romantic", "晚安亲亲", "kiss",
        "老婆晚安，做个甜甜的梦！",
        "梦里会有布布吗？",
        "俺已经提前预约好啦！",
        "那我们梦里见。"
    ),

    scene(
        "romantic_02", "romantic", "未来的小家", "hug",
        "俺想和老婆拥有一个温暖的小家。",
        "里面要有很多阳光和鲜花。",
        "还要有俺们一起生活的照片！",
        "一定会是很幸福的小家。"
    ),

    scene(
        "romantic_03", "romantic", "纪念日", "kiss",
        "老婆，和你在一起的日子真好。",
        "我们已经有好多回忆啦。",
        "以后还要一起创造更多回忆！",
        "嗯，一起慢慢走下去。"
    ),

    scene(
        "romantic_04", "romantic", "星星许愿", "hug",
        "老婆，俺刚刚对星星许愿啦！",
        "许了什么愿望呀？",
        "希望老婆每天都平安开心。",
        "那我也希望布布每天都开心。"
    ),

    scene(
        "romantic_05", "romantic", "普通的幸福", "hug",
        "老婆，今天好像没发生什么特别的事。",
        "可是我们一起度过了今天呀。",
        "原来普通的一天也可以很幸福。",
        "因为身边有喜欢的小熊。"
    ),

    scene(
        "romantic_06", "romantic", "永远的小熊", "kiss",
        "老婆，俺想陪你走很远很远。",
        "那我们就慢慢走，不着急。",
        "不管晴天还是雨天，俺都愿意陪你。",
        "好呀，我们一起去看未来。"
    )
]


def get_couple_categories():
    return dict(COUPLE_CATEGORIES)


def get_couple_scene_count(category=None):
    if category is None:
        return len(COUPLE_SCENES)

    return sum(
        item["category"] == category
        for item in COUPLE_SCENES
    )


def get_couple_line_count():
    return sum(
        len(item["lines"])
        for item in COUPLE_SCENES
    )


def get_couple_scene(scene_id):
    for item in COUPLE_SCENES:
        if item["id"] == scene_id:
            return deepcopy(item)

    return None


def get_couple_scenes(category=None):
    return [
        deepcopy(item)
        for item in COUPLE_SCENES
        if category is None
        or item["category"] == category
    ]


def get_random_couple_scene(category=None, exclude_ids=None):
    excluded = set(exclude_ids or [])

    candidates = [
        item for item in COUPLE_SCENES
        if (
            category is None
            or item["category"] == category
        )
        and item["id"] not in excluded
    ]

    if not candidates:
        return None

    return deepcopy(random.choice(candidates))
