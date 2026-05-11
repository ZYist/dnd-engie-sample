"""命令解析器 - 同义词解析、方向提取、模糊匹配。"""

import difflib

SYNONYMS = {
    # 中文
    "查看": "look", "看": "look", "观察": "look",
    "探索": "explore", "搜索": "explore", "调查": "explore",
    "移动": "move", "走": "move", "去": "move",
    "攻击": "attack", "打": "attack",
    "使用": "use", "用": "use",
    "休息": "rest", "休整": "rest",
    "状态": "status", "属性": "status",
    "背包": "inventory", "物品": "inventory",
    "帮助": "help", "指令": "help",
    "保存": "save", "存档": "save",
    "退出": "quit", "结束": "quit",
    "掷骰": "roll", "检定": "check",
    # English
    "look": "look", "l": "look", "examine": "look",
    "explore": "explore", "search": "explore",
    "move": "move", "go": "move", "walk": "move",
    "attack": "attack", "fight": "attack", "hit": "attack",
    "use": "use",
    "rest": "rest", "sleep": "rest",
    "status": "status", "stats": "status",
    "inventory": "inventory", "inv": "inventory", "i": "inventory",
    "help": "help", "?": "help",
    "save": "save",
    "quit": "quit", "exit": "quit", "q": "quit",
    "roll": "roll",
    "check": "check",
}

DIRECTIONS = {
    "北": "north", "north": "north", "北边": "north", "北方": "north",
    "南": "south", "south": "south", "南边": "south", "南方": "south",
    "东": "east", "east": "east", "东边": "east", "东方": "east",
    "西": "west", "west": "west", "西边": "west", "西方": "west",
    "n": "north", "s": "south", "e": "east", "w": "west",
}


def parse_command(raw_input: str) -> tuple[str, list[str]]:
    """解析原始输入为 (规范动词, 参数列表)。

    Args:
        raw_input: 用户原始输入。

    Returns:
        (verb, args) 元组。verb 为规范动词或 "suggest"/"unknown"。
    """
    text = raw_input.strip().lower()
    if not text:
        return "unknown", []
    parts = text.split()
    token = parts[0]

    # 直接查同义词
    verb = SYNONYMS.get(token)
    if verb:
        return verb, parts[1:]

    # go/去/走/移动 + 方向
    if len(parts) >= 2 and token in ("go", "去", "走", "移动"):
        direction = DIRECTIONS.get(parts[1])
        if direction:
            return "move", [direction]

    # 独立方向词
    direction = DIRECTIONS.get(token)
    if direction:
        return "move", [direction]

    # 中文动词+方向拼接 (如 "去北边", "走南")
    for verb_prefix in ("去", "走", "移动"):
        if token.startswith(verb_prefix) and len(token) > len(verb_prefix):
            rest = token[len(verb_prefix):]
            direction = DIRECTIONS.get(rest)
            if direction:
                return "move", [direction]

    # 模糊匹配
    all_keys = set(SYNONYMS.keys())
    suggestions = difflib.get_close_matches(token, all_keys, n=1, cutoff=0.6)
    if suggestions:
        return "suggest", [parts[0], suggestions[0]]

    return "unknown", parts
