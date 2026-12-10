import random


def create_food(
    name,
    emoji,
    price,
    hunger,
    mood,
    energy,
    category="common"
):
    return {
        "name": name,
        "emoji": emoji,
        "price": price,
        "hunger": hunger,
        "mood": mood,
        "energy": energy,
        "category": category
    }


FOOD_CATEGORIES = {
    "common": "日常小零食",
    "bubu": "布布的臭臭食堂",
    "dudu": "一二的小仙女餐厅"
}


FOODS = {
    "strawberry": create_food(
        "草莓", "🍓", 10, 12, 8, 3
    ),
    "cake": create_food(
        "草莓蛋糕", "🍰", 25, 30, 20, 5
    ),
    "milk_tea": create_food(
        "珍珠奶茶", "🧋", 18, 15, 15, 10
    ),
    "ice_cream": create_food(
        "冰淇淋", "🍦", 15, 10, 18, 2
    ),
    "rice_ball": create_food(
        "小饭团", "🍙", 12, 25, 5, 8
    ),
    "cookie": create_food(
        "小饼干", "🍪", 8, 8, 6, 2
    ),

    "luosifen": create_food(
        "螺蛳粉", "🍜", 22, 35, 18, 8, "bubu"
    ),
    "stinky_tofu": create_food(
        "臭豆腐", "🧆", 15, 20, 15, 4, "bubu"
    ),
    "spicy_hotpot": create_food(
        "麻辣火锅", "🍲", 48, 65, 28, 15, "bubu"
    ),
    "spicy_chicken": create_food(
        "辣子鸡", "🌶️", 30, 42, 20, 10, "bubu"
    ),
    "intestine_noodles": create_food(
        "肥肠粉", "🍜", 24, 38, 16, 8, "bubu"
    ),
    "chongqing_noodles": create_food(
        "重庆小面", "🍜", 18, 30, 14, 6, "bubu"
    ),
    "spicy_dry_pot": create_food(
        "麻辣香锅", "🥘", 36, 48, 24, 12, "bubu"
    ),
    "durian": create_food(
        "榴莲", "🟡", 32, 28, 26, 8, "bubu"
    ),
    "sour_bamboo_noodles": create_food(
        "酸笋米粉", "🍜", 20, 32, 16, 6, "bubu"
    ),
    "spicy_duck_neck": create_food(
        "麻辣鸭脖", "🌶️", 22, 25, 20, 5, "bubu"
    ),
    "stinky_fish": create_food(
        "臭鳜鱼", "🐟", 42, 52, 26, 14, "bubu"
    ),
    "mapo_tofu": create_food(
        "麻婆豆腐", "🍛", 20, 32, 16, 7, "bubu"
    ),

    "guobaorou": create_food(
        "锅包肉", "🥩", 32, 45, 25, 10, "dudu"
    ),
    "dongbei_noodles": create_food(
        "东北大拉皮", "🥗", 18, 25, 16, 6, "dudu"
    ),
    "disanxian": create_food(
        "地三鲜", "🍆", 22, 35, 18, 8, "dudu"
    ),
    "chicken_mushroom": create_food(
        "小鸡炖蘑菇", "🍗", 36, 50, 24, 14, "dudu"
    ),
    "grilled_cold_noodles": create_food(
        "东北烤冷面", "🥙", 15, 25, 15, 5, "dudu"
    ),
    "iron_pot_goose": create_food(
        "铁锅炖大鹅", "🍲", 48, 65, 28, 15, "dudu"
    ),
    "strawberry_crepe": create_food(
        "草莓千层", "🍰", 28, 28, 30, 5, "dudu"
    ),
    "afternoon_tea": create_food(
        "精致下午茶", "🫖", 35, 32, 35, 12, "dudu"
    ),
    "heart_bento": create_food(
        "爱心便当", "🍱", 26, 42, 22, 10, "dudu"
    ),
    "strawberry_milkshake": create_food(
        "草莓奶昔", "🥤", 18, 18, 22, 8, "dudu"
    ),
    "pretty_sushi": create_food(
        "日式漂亮饭", "🍣", 38, 48, 30, 12, "dudu"
    ),
    "fruit_yogurt": create_food(
        "水果酸奶碗", "🍓", 22, 24, 24, 10, "dudu"
    )
}


FAVORITE_FOODS = {
    "bubu": "cake",
    "dudu": "milk_tea"
}


STARTING_COINS = 200

DAILY_REWARD = 100


STARTING_INVENTORY = {
    food_id: 0
    for food_id in FOODS
}


STARTING_INVENTORY.update({
    "strawberry": 3,
    "cake": 1,
    "milk_tea": 1,
    "ice_cream": 0,
    "rice_ball": 2,
    "cookie": 3
})


FOOD_DIALOGUES = {
    "luosifen": {
        "bubu": [
            "好臭好臭！好香好香！",
            "酸笋多放点！俺最爱这个味儿！",
            "吃完螺蛳粉，俺要去亲一二！"
        ],
        "dudu": [
            "布布！吃完不许亲我！",
            "这个味道也太臭臭了吧！"
        ]
    },

    "stinky_tofu": {
        "bubu": [
            "闻着臭，吃着香！",
            "越臭俺越喜欢！",
            "这是臭臭熊的快乐！"
        ],
        "dudu": [
            "我的小仙女形象要没啦！",
            "布布，你离我远一点！"
        ]
    },

    "spicy_hotpot": {
        "bubu": [
            "老板！来个特辣锅底！",
            "辣得俺的小熊屁股冒火啦！",
            "火锅就是臭臭熊的快乐源泉！"
        ],
        "dudu": [
            "好辣呀！快给我拿奶茶！",
            "下次我们吃鸳鸯锅好不好？"
        ]
    },

    "spicy_chicken": {
        "bubu": [
            "辣椒比鸡肉还多才好吃！",
            "俺还能再吃三碗饭！"
        ],
        "dudu": [
            "布布怎么这么能吃辣呀！",
            "小仙女需要喝口水！"
        ]
    },

    "intestine_noodles": {
        "bubu": [
            "肥肠肥肠！香喷喷！",
            "这个味道太适合俺啦！"
        ],
        "dudu": [
            "布布的口味真是与众不同！",
            "吃完记得刷牙哦！"
        ]
    },

    "chongqing_noodles": {
        "bubu": [
            "再来两勺辣椒油！",
            "吸溜吸溜，太香啦！"
        ],
        "dudu": [
            "慢点吃嘛，别弄到衣服上！",
            "我的嘴巴要变红啦！"
        ]
    },

    "spicy_dry_pot": {
        "bubu": [
            "麻麻辣辣，熊生圆满！",
            "俺要把整锅都吃光！"
        ],
        "dudu": [
            "布布记得给我留一点哦！",
            "辣归辣，还是挺香的！"
        ]
    },

    "durian": {
        "bubu": [
            "臭臭水果之王！",
            "俺和榴莲简直绝配！",
            "吃完榴莲去找一二贴贴！"
        ],
        "dudu": [
            "布布！你怎么又吃榴莲啦！",
            "今天禁止臭臭亲亲！"
        ]
    },

    "sour_bamboo_noodles": {
        "bubu": [
            "酸笋才是灵魂！",
            "臭臭的味道让俺好幸福！"
        ],
        "dudu": [
            "我的鼻子需要休息一下！",
            "布布的食堂太臭啦！"
        ]
    },

    "spicy_duck_neck": {
        "bubu": [
            "啃啃啃！越啃越香！",
            "俺要留一根当夜宵！"
        ],
        "dudu": [
            "不许把骨头乱扔哦！",
            "吃完记得擦嘴巴！"
        ]
    },

    "stinky_fish": {
        "bubu": [
            "臭鳜鱼！臭臭熊的高级料理！",
            "这个味道简直太美妙啦！"
        ],
        "dudu": [
            "布布！快把窗户打开！",
            "我的香水都盖不住这个味儿！"
        ]
    },

    "mapo_tofu": {
        "bubu": [
            "麻婆豆腐配米饭，绝配！",
            "俺的小舌头麻麻的！"
        ],
        "dudu": [
            "好吃是好吃，就是有点辣！",
            "布布给我倒杯水嘛！"
        ]
    },

    "guobaorou": {
        "bubu": [
            "老婆喜欢吃的，俺也喜欢！",
            "酸酸甜甜，真不错！"
        ],
        "dudu": [
            "就是这个味儿！老好吃了！",
            "东北小仙女的快乐！",
            "外酥里嫩，太幸福啦！"
        ]
    },

    "dongbei_noodles": {
        "bubu": [
            "能不能给俺加点辣椒油？",
            "吸溜吸溜，真爽口！"
        ],
        "dudu": [
            "东北大拉皮必须安排！",
            "清清爽爽，好满足呀！"
        ]
    },

    "disanxian": {
        "bubu": [
            "俺今天也是爱吃蔬菜的小熊！",
            "这个太下饭啦！"
        ],
        "dudu": [
            "地三鲜配米饭，绝绝子！",
            "熟悉的东北味道！"
        ]
    },

    "chicken_mushroom": {
        "bubu": [
            "给俺盛一大碗！",
            "老婆的美食果然好吃！"
        ],
        "dudu": [
            "暖乎乎的，好有家的感觉！",
            "东北菜就是香！"
        ]
    },

    "grilled_cold_noodles": {
        "bubu": [
            "老板，加辣加辣！",
            "俺也想在东北摆个小摊！"
        ],
        "dudu": [
            "酸甜口的烤冷面最好吃！",
            "这才是东北小仙女的零食！"
        ]
    },

    "iron_pot_goose": {
        "bubu": [
            "这么大一锅，俺能吃完！",
            "吃饱了就去睡大觉！"
        ],
        "dudu": [
            "铁锅炖大鹅，安排上啦！",
            "布布，快过来一起吃！"
        ]
    },

    "strawberry_crepe": {
        "bubu": [
            "俺一口能吃掉三层！",
            "给老婆留最大的一块！"
        ],
        "dudu": [
            "今天也是草莓味的小仙女！",
            "这么漂亮的蛋糕舍不得吃啦！",
            "甜甜的，像宝宝一样！"
        ]
    },

    "afternoon_tea": {
        "bubu": [
            "俺是不是应该坐得优雅一点？",
            "臭臭熊也能喝下午茶！"
        ],
        "dudu": [
            "小仙女的精致下午茶时间！",
            "学习再忙也要享受生活呀！",
            "宝宝也来喝杯茶休息一下吧！"
        ]
    },

    "heart_bento": {
        "bubu": [
            "爱心便当！是老婆做的吗？",
            "这么漂亮的饭，俺两口就吃完啦！"
        ],
        "dudu": [
            "好可爱的爱心便当！",
            "宝宝也要记得按时吃饭哦！"
        ]
    },

    "strawberry_milkshake": {
        "bubu": [
            "吸溜吸溜，甜滋滋！",
            "喝完就变成草莓熊啦！"
        ],
        "dudu": [
            "粉粉嫩嫩的草莓奶昔！",
            "今天是香香甜甜的小仙女！"
        ]
    },

    "pretty_sushi": {
        "bubu": [
            "这么小一口，俺得吃十个！",
            "漂亮饭也可以加辣吗？"
        ],
        "dudu": [
            "哇！好精致的漂亮饭！",
            "先拍照，再开吃！",
            "小仙女当然要吃漂亮饭啦！"
        ]
    },

    "fruit_yogurt": {
        "bubu": [
            "今天吃点健康的！",
            "臭臭熊偶尔也要精致一下！"
        ],
        "dudu": [
            "健康又漂亮，完美！",
            "小仙女要好好照顾自己！",
            "宝宝学习累了也要补充营养哦！"
        ]
    }
}


def is_favorite_food(character, food_id):
    food = FOODS.get(food_id)

    if food is None:
        return False

    return (
        food["category"] == character
        or FAVORITE_FOODS.get(character) == food_id
    )


def get_food_dialogue(character, food_id):
    food = FOODS.get(food_id)

    if food is None:
        return "谢谢宝宝！"

    dialogues = FOOD_DIALOGUES.get(
        food_id, {}
    ).get(character, [])

    if dialogues:
        return random.choice(dialogues)

    if is_favorite_food(character, food_id):
        return random.choice([
            f"哇！是俺最喜欢的{food['name']}！",
            f"最爱吃{food['name']}啦！",
            "谢谢宝宝，太幸福啦！"
        ])

    return random.choice([
        f"{food['name']}真好吃！",
        "啊呜啊呜，吃饱啦！",
        "谢谢宝宝投喂！"
    ])