import random


FURNITURE_DIALOGUES = {
    "stinky_socks": [
        [
            ("dudu", "布布！你的袜子怎么这么臭！"),
            ("bubu", "这是俺珍藏的宝贝呀！"),
            ("dudu", "快拿去洗掉！"),
            ("bubu", "呜呜呜，老婆不要嫌弃俺！")
        ],
        [
            ("bubu", "老婆要不要闻闻俺的袜子？"),
            ("dudu", "你敢过来试试！"),
            ("bubu", "嘿嘿嘿，臭臭攻击！"),
            ("dudu", "今天不许亲亲！")
        ]
    ],

    "stinky_slippers": [
        [
            ("dudu", "布布的拖鞋都快长蘑菇啦！"),
            ("bubu", "那是俺的专属香味！"),
            ("dudu", "快去洗脚脚！"),
            ("bubu", "遵命，仙女老婆！")
        ]
    ],

    "luosifen_pot": [
        [
            ("bubu", "老婆，俺煮螺蛳粉啦！"),
            ("dudu", "快把窗户打开！"),
            ("bubu", "明明这么香！"),
            ("dudu", "吃完记得刷牙再来找我！")
        ]
    ],

    "messy_bed": [
        [
            ("dudu", "布布，你怎么又不叠被子！"),
            ("bubu", "反正晚上还要睡嘛！"),
            ("dudu", "不可以这么懒！"),
            ("bubu", "俺现在就叠，老婆别生气！")
        ]
    ],

    "stinky_bin": [
        [
            ("dudu", "这个垃圾桶怎么这么臭呀！"),
            ("bubu", "俺昨天吃了好多好吃的！"),
            ("dudu", "快去倒垃圾！"),
            ("bubu", "好嘛好嘛，俺马上去！")
        ]
    ],

    "lazy_sofa": [
        [
            ("bubu", "躺着真舒服呀！"),
            ("dudu", "布布，你都躺一天啦！"),
            ("bubu", "老婆也来一起躺嘛！"),
            ("dudu", "那就只休息五分钟哦！")
        ]
    ],

    "hotpot_table": [
        [
            ("bubu", "今天吃特辣火锅！"),
            ("dudu", "我要不辣的锅底！"),
            ("bubu", "那俺们吃鸳鸯锅！"),
            ("dudu", "这还差不多！")
        ]
    ],

    "stinky_pillow": [
        [
            ("bubu", "这是俺最喜欢的抱枕！"),
            ("dudu", "闻起来都是布布的臭味！"),
            ("bubu", "抱着它就像抱着俺！"),
            ("dudu", "还是洗干净的布布比较好！")
        ]
    ],

    "princess_bed": [
        [
            ("bubu", "老婆，俺可以上床吗？"),
            ("dudu", "先检查一下有没有臭臭！"),
            ("bubu", "俺今天洗过澡啦！"),
            ("dudu", "那就奖励一个抱抱！")
        ]
    ],

    "vanity": [
        [
            ("dudu", "今天也是漂亮的小仙女！"),
            ("bubu", "俺老婆天下第一漂亮！"),
            ("dudu", "布布今天嘴巴真甜！"),
            ("bubu", "那可以亲亲吗？")
        ]
    ],

    "bow_mirror": [
        [
            ("dudu", "魔镜魔镜，谁最漂亮？"),
            ("bubu", "当然是俺老婆啦！"),
            ("dudu", "回答正确！"),
            ("bubu", "奖励俺一个亲亲！")
        ]
    ],

    "strawberry_pillow": [
        [
            ("dudu", "我的草莓抱枕好可爱！"),
            ("bubu", "俺也想抱抱！"),
            ("dudu", "不许把它弄臭哦！"),
            ("bubu", "俺会小心翼翼的！")
        ]
    ],

    "flower_vase": [
        [
            ("bubu", "老婆，这是送给你的花花！"),
            ("dudu", "哇！好漂亮呀！"),
            ("bubu", "每天都要让老婆开心！"),
            ("dudu", "最喜欢布布啦！")
        ]
    ],

    "fairy_perfume": [
        [
            ("dudu", "布布，过来喷点香香！"),
            ("bubu", "俺不要变成香香熊！"),
            ("dudu", "那就不许抱抱！"),
            ("bubu", "好吧，给俺多喷一点！")
        ]
    ],

    "tea_table": [
        [
            ("dudu", "宝宝学习累了吧？"),
            ("bubu", "来喝点茶，吃点小蛋糕！"),
            ("dudu", "休息一下再继续学习哦！"),
            ("bubu", "俺们陪着宝宝！")
        ],
        [
            ("bubu", "俺可以在这里吃臭豆腐吗？"),
            ("dudu", "这里是小仙女的下午茶桌！"),
            ("bubu", "那俺吃草莓蛋糕！"),
            ("dudu", "这才是乖乖熊！")
        ]
    ],

    "princess_wardrobe": [
        [
            ("dudu", "今天穿哪件漂亮衣服呢？"),
            ("bubu", "老婆穿什么都好看！"),
            ("dudu", "那你也换件干净衣服！"),
            ("bubu", "俺的衣服明明还能穿！")
        ]
    ],

    "heart_bed": [
        [
            ("bubu", "老婆，俺想抱着你睡觉！"),
            ("dudu", "那你不许抢被子！"),
            ("bubu", "俺把被子都给老婆！"),
            ("dudu", "晚安，最喜欢你啦！")
        ]
    ],

    "couple_sofa": [
        [
            ("bubu", "老婆快来贴贴！"),
            ("dudu", "布布今天香不香？"),
            ("bubu", "为了老婆，俺洗过澡啦！"),
            ("dudu", "奖励一个大抱抱！")
        ]
    ],

    "couple_table": [
        [
            ("bubu", "俺吃螺蛳粉！"),
            ("dudu", "我吃锅包肉！"),
            ("bubu", "俺们交换一口好不好？"),
            ("dudu", "你的酸笋不许放进我碗里！")
        ]
    ],

    "photo_wall": [
        [
            ("dudu", "布布，你看我们的照片！"),
            ("bubu", "俺们在一起好幸福呀！"),
            ("dudu", "以后还要拍好多照片！"),
            ("bubu", "永远都和老婆在一起！")
        ]
    ],

    "couple_bath": [
        [
            ("dudu", "臭臭熊该洗澡啦！"),
            ("bubu", "老婆帮俺搓搓背！"),
            ("dudu", "今天必须洗得干干净净！"),
            ("bubu", "俺变成香香熊啦！")
        ]
    ],

    "star_lamp": [
        [
            ("bubu", "宝宝怎么还在学习呀？"),
            ("dudu", "宝宝今天已经很努力啦！"),
            ("bubu", "早点休息好不好？"),
            ("dudu", "我们会陪着宝宝做甜甜的梦！")
        ],
        [
            ("dudu", "小夜灯亮起来啦！"),
            ("bubu", "俺要保护宝宝的美梦！"),
            ("dudu", "明天再继续努力吧！"),
            ("bubu", "晚安，最爱的宝宝！")
        ]
    ]
}


def get_furniture_dialogue(furniture_id):
    dialogues = FURNITURE_DIALOGUES.get(
        furniture_id,
        []
    )

    if not dialogues:
        return []

    return list(
        random.choice(dialogues)
    )


def has_furniture_dialogue(furniture_id):
    return bool(
        FURNITURE_DIALOGUES.get(furniture_id)
    )


def get_dialogue_count():
    return sum(
        len(dialogues)
        for dialogues in FURNITURE_DIALOGUES.values()
    )