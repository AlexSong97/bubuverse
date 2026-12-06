import math


MAX_LEVEL = 30

DAILY_QUEST_COUNT = 3

EVENT_INTERVAL = 300

MAX_DIARY_ENTRIES = 200


QUESTS = {
    "care": {
        "name": "贴心照顾",
        "description": "照顾宠物3次",
        "target": 3,
        "coins": 20,
        "xp": 30
    },
    "play": {
        "name": "快乐游戏",
        "description": "完成2场小游戏",
        "target": 2,
        "coins": 25,
        "xp": 40
    },
    "interaction": {
        "name": "甜蜜时光",
        "description": "完成3次情侣互动",
        "target": 3,
        "coins": 20,
        "xp": 30
    },
    "harvest": {
        "name": "勤劳园丁",
        "description": "收获1次植物",
        "target": 1,
        "coins": 30,
        "xp": 40
    },
    "checkin": {
        "name": "每日陪伴",
        "description": "完成每日签到",
        "target": 1,
        "coins": 15,
        "xp": 20
    }
}


SKILLS = {
    "explorer": {
        "name": "小小旅行家",
        "level": 3
    },
    "sweetheart": {
        "name": "撒娇大师",
        "level": 5
    },
    "adventurer": {
        "name": "冒险达人",
        "level": 10
    },
    "collector": {
        "name": "收藏专家",
        "level": 15
    },
    "romantic": {
        "name": "浪漫专家",
        "level": 20
    },
    "forever": {
        "name": "永远在一起",
        "level": 30
    }
}


DESTINATIONS = {
    "park": {
        "name": "附近的小公园",
        "level": 3,
        "cost": 15,
        "duration": 300,
        "items": [
            ("四叶草", "Common", 65),
            ("漂亮的小石头", "Common", 30),
            ("幸运花朵", "Rare", 5)
        ]
    },
    "forest": {
        "name": "神秘森林",
        "level": 5,
        "cost": 30,
        "duration": 900,
        "items": [
            ("小松果", "Common", 60),
            ("森林水晶", "Rare", 35),
            ("精灵羽毛", "Epic", 5)
        ]
    },
    "beach": {
        "name": "浪漫海滩",
        "level": 10,
        "cost": 50,
        "duration": 1800,
        "items": [
            ("漂亮贝壳", "Common", 60),
            ("蓝色珍珠", "Rare", 30),
            ("海洋之心", "Epic", 10)
        ]
    },
    "mountain": {
        "name": "星空山顶",
        "level": 15,
        "cost": 80,
        "duration": 3600,
        "items": [
            ("星光石", "Rare", 65),
            ("月亮碎片", "Epic", 30),
            ("永恒之星", "Legendary", 5)
        ]
    }
}


RANDOM_EVENTS = [
    "布布偷偷吃了一块小蛋糕。",
    "嘟嘟发现了一朵漂亮的小花。",
    "两只小家伙一起看了夕阳。",
    "布布给嘟嘟讲了一个冷笑话。",
    "嘟嘟偷偷给布布准备了礼物。",
    "一二布布今天一起睡了午觉。",
    "布布和嘟嘟分享了最后一颗草莓。",
    "两只小家伙决定永远做好朋友。"
]


SEASON_MESSAGES = {
    "Spring": "春天来啦，一起去看花吧！",
    "Summer": "夏天好热，想吃冰淇淋！",
    "Autumn": "秋天啦，一起收集落叶吧！",
    "Winter": "冬天好冷，抱紧一点！"
}


HOLIDAYS = {
    (1, 1): "新年快乐！",
    (2, 14): "情人节快乐！",
    (5, 20): "520，我爱你！",
    (10, 31): "万圣节快乐！",
    (12, 24): "平安夜快乐！",
    (12, 25): "圣诞快乐！"
}


def required_xp(level):
    return level * 100


def get_level(total_xp):
    level = 1

    remaining = max(0, total_xp)

    while level < MAX_LEVEL:
        needed = required_xp(level)

        if remaining < needed:
            break

        remaining -= needed
        level += 1

    if level == MAX_LEVEL:
        remaining = min(
            remaining,
            required_xp(level)
        )

    return level, remaining


def get_title(level):
    if level >= 30:
        return "Forever Together"

    if level >= 20:
        return "Perfect Couple"

    if level >= 15:
        return "Dream Partners"

    if level >= 10:
        return "Happy Family"

    if level >= 5:
        return "Sweet Companions"

    if level >= 3:
        return "Little Explorers"

    return "New Friends"