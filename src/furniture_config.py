def create_furniture(
    name,
    emoji,
    price,
    width,
    height,
    category,
    description,
    style
):
    return {
        "name": name,
        "emoji": emoji,
        "price": price,
        "width": width,
        "height": height,
        "category": category,
        "description": description,
        "style": style
    }


FURNITURE_CATEGORIES = {
    "common": "基础家具",
    "bubu": "布布的臭臭窝",
    "dudu": "一二的仙女屋",
    "couple": "情侣共同小家"
}


FURNITURE = {
    "bed": create_furniture(
        "情侣小床",
        "🛏️",
        80,
        380,
        110,
        "common",
        "一二布布最初的小床。",
        "bed"
    ),

    "sofa": create_furniture(
        "爱心沙发",
        "🛋️",
        60,
        240,
        130,
        "common",
        "适合两只小熊一起休息。",
        "sofa"
    ),

    "teddy": create_furniture(
        "玩具小熊",
        "🧸",
        30,
        90,
        100,
        "common",
        "陪伴一二布布的小玩偶。",
        "teddy"
    ),

    "plant": create_furniture(
        "小花盆",
        "🪴",
        25,
        80,
        110,
        "common",
        "给小家增添一点绿色。",
        "plant"
    ),

    "rug": create_furniture(
        "奶油地毯",
        "🟫",
        35,
        280,
        65,
        "common",
        "软乎乎的小地毯。",
        "rug"
    ),

    "table": create_furniture(
        "迷你桌子",
        "🪑",
        40,
        150,
        110,
        "common",
        "摆放零食的小桌子。",
        "table"
    ),

    "stinky_socks": create_furniture(
        "布布的臭袜子",
        "🧦",
        10,
        90,
        85,
        "bubu",
        "布布珍藏了一个星期的臭臭袜子。",
        "socks"
    ),

    "stinky_slippers": create_furniture(
        "臭臭拖鞋",
        "🩴",
        15,
        110,
        75,
        "bubu",
        "散发着布布独有的臭臭气息。",
        "slippers"
    ),

    "luosifen_pot": create_furniture(
        "螺蛳粉锅",
        "🍜",
        35,
        120,
        100,
        "bubu",
        "酸笋加倍，臭臭加倍！",
        "noodle_pot"
    ),

    "messy_bed": create_furniture(
        "布布的凌乱被窝",
        "🛏️",
        60,
        220,
        120,
        "bubu",
        "从来不叠被子的懒熊专属床铺。",
        "messy_bed"
    ),

    "stinky_bin": create_furniture(
        "臭臭垃圾桶",
        "🗑️",
        20,
        85,
        100,
        "bubu",
        "里面藏着布布吃剩的零食包装。",
        "trash_bin"
    ),

    "lazy_sofa": create_furniture(
        "懒熊沙发",
        "🛋️",
        65,
        190,
        120,
        "bubu",
        "布布躺上去就不想起来啦。",
        "lazy_sofa"
    ),

    "hotpot_table": create_furniture(
        "麻辣火锅桌",
        "🍲",
        80,
        200,
        130,
        "bubu",
        "布布坚持要特辣锅底。",
        "hotpot"
    ),

    "stinky_pillow": create_furniture(
        "布布的臭臭抱枕",
        "🧸",
        25,
        100,
        85,
        "bubu",
        "闻起来很臭，抱起来很舒服。",
        "stinky_pillow"
    ),

    "princess_bed": create_furniture(
        "粉色公主床",
        "🛏️",
        120,
        240,
        145,
        "dudu",
        "只有香喷喷的小熊才可以上床。",
        "princess_bed"
    ),

    "vanity": create_furniture(
        "仙女梳妆台",
        "🪞",
        90,
        180,
        160,
        "dudu",
        "一二每天变漂亮的秘密基地。",
        "vanity"
    ),

    "bow_mirror": create_furniture(
        "蝴蝶结镜子",
        "🎀",
        35,
        110,
        140,
        "dudu",
        "镜子里面住着最漂亮的小仙女。",
        "bow_mirror"
    ),

    "strawberry_pillow": create_furniture(
        "草莓抱枕",
        "🍓",
        25,
        95,
        100,
        "dudu",
        "甜甜软软的草莓味抱枕。",
        "strawberry_pillow"
    ),

    "flower_vase": create_furniture(
        "鲜花花瓶",
        "💐",
        30,
        100,
        135,
        "dudu",
        "每天都要拥有漂亮的鲜花。",
        "flower_vase"
    ),

    "fairy_perfume": create_furniture(
        "仙女香水",
        "🌸",
        40,
        75,
        100,
        "dudu",
        "专门用来对抗布布的臭臭味。",
        "perfume"
    ),

    "tea_table": create_furniture(
        "精致下午茶桌",
        "🫖",
        75,
        180,
        120,
        "dudu",
        "学习累了就来喝杯下午茶。",
        "tea_table"
    ),

    "princess_wardrobe": create_furniture(
        "公主衣柜",
        "👗",
        100,
        140,
        180,
        "dudu",
        "装满了小仙女漂亮的衣服。",
        "wardrobe"
    ),

    "heart_bed": create_furniture(
        "爱心双人床",
        "🛏️",
        150,
        420,
        140,
        "couple",
        "一二布布每天一起做甜甜的梦。",
        "heart_bed"
    ),

    "couple_sofa": create_furniture(
        "情侣沙发",
        "🛋️",
        100,
        300,
        140,
        "couple",
        "两只小熊贴贴的专属位置。",
        "couple_sofa"
    ),

    "couple_table": create_furniture(
        "双人餐桌",
        "🍽️",
        80,
        230,
        125,
        "couple",
        "一边放螺蛳粉，一边放漂亮饭。",
        "couple_table"
    ),

    "photo_wall": create_furniture(
        "情侣照片墙",
        "🖼️",
        60,
        180,
        145,
        "couple",
        "收藏一二布布的幸福回忆。",
        "photo_wall"
    ),

    "couple_bath": create_furniture(
        "情侣浴缸",
        "🛁",
        120,
        260,
        125,
        "couple",
        "把臭臭熊洗成香喷喷的小熊。",
        "bathtub"
    ),

    "star_lamp": create_furniture(
        "星星小夜灯",
        "🌙",
        35,
        90,
        110,
        "couple",
        "陪伴宝宝学习和睡觉的小夜灯。",
        "star_lamp"
    )
}


ORIGINAL_FURNITURE_IDS = (
    "bed",
    "sofa",
    "teddy",
    "plant",
    "rug",
    "table"
)


BED_IDS = (
    "bed",
    "messy_bed",
    "princess_bed",
    "heart_bed"
)


COUPLE_BED_IDS = (
    "bed",
    "heart_bed"
)


def get_furniture_by_category(category):
    return {
        furniture_id: item
        for furniture_id, item in FURNITURE.items()
        if item["category"] == category
    }


def get_furniture_name(furniture_id):
    item = FURNITURE.get(furniture_id)

    if item is None:
        return "未知家具"

    return item["name"]


def get_furniture_count(category=None):
    if category is None:
        return len(FURNITURE)

    return len(
        get_furniture_by_category(category)
    )