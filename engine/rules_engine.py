"""规则引擎 - 纯函数，无副作用。"""

import random
import re


def get_modifier(score: int) -> int:
    """D&D 5e 属性调整值: (score - 10) // 2。"""
    return (score - 10) // 2


def roll_d20() -> tuple[int, str]:
    """掷 d20。返回 (结果, 公式字符串)。Per DICE-01。"""
    result = random.randint(1, 20)
    breakdown = f"[d20: {result}]"
    return result, breakdown


def roll_dice(expression: str) -> tuple[int, str]:
    """解析 '2d6+4' 格式并掷骰。返回 (总和, 公式)。Per DICE-02。

    支持: NdS, NdS+M, NdS-M
    """
    match = re.match(r'(\d+)d(\d+)([+-]\d+)?', expression.strip())
    if not match:
        raise ValueError(f"Invalid dice expression: {expression}")
    count = int(match.group(1))
    sides = int(match.group(2))
    modifier = int(match.group(3)) if match.group(3) else 0

    rolls = [random.randint(1, sides) for _ in range(count)]
    total = sum(rolls) + modifier

    roll_str = "+".join(map(str, rolls))
    if modifier > 0:
        breakdown = f"{expression} = [{roll_str}]+{modifier} = {total}"
    elif modifier < 0:
        breakdown = f"{expression} = [{roll_str}]{modifier} = {total}"
    else:
        breakdown = f"{expression} = [{roll_str}] = {total}"

    return total, breakdown


def ability_check(ability_score: int, dc: int) -> tuple[bool, str]:
    """属性检定: d20 + 调整值 vs DC。返回 (通过, 公式)。Per DICE-03。"""
    modifier = get_modifier(ability_score)
    d20_result, d20_breakdown = roll_d20()
    total = d20_result + modifier
    passed = total >= dc

    mod_str = f"+{modifier}" if modifier >= 0 else str(modifier)
    result_str = "成功" if passed else "失败"
    breakdown = f"{d20_breakdown} {mod_str} = {total} vs DC {dc} -> {result_str}"

    return passed, breakdown


def attack_roll(attack_bonus: int, target_ac: int) -> tuple[bool, str]:
    """攻击检定: d20 + 攻击加值 vs AC。返回 (命中, 公式)。Per DICE-04。"""
    d20_result, d20_breakdown = roll_d20()
    total = d20_result + attack_bonus
    hit = total >= target_ac

    bonus_str = f"+{attack_bonus}" if attack_bonus >= 0 else str(attack_bonus)
    result_str = "命中" if hit else "未命中"
    breakdown = f"{d20_breakdown} {bonus_str} = {total} vs AC {target_ac} -> {result_str}"

    return hit, breakdown


def calculate_ac(armor_items: list[dict], dex_score: int) -> int:
    """计算护甲等级。Per D-01。"""
    ac = 10  # 基础AC
    dex_mod = (dex_score - 10) // 2

    # 处理每个物品
    shield_ac = 0
    worn_armor = None

    for item in armor_items:
        # 盾牌：+2 AC加值（单独处理）
        if item.get("type") == "shield" or item.get("ac_bonus"):
            shield_ac = item.get("ac_bonus", 2)
            continue

        # 只处理第一个护甲（不能同时穿多件护甲）
        if worn_armor is None and item.get("type") == "armor":
            worn_armor = item

    # 根据护甲类型计算AC
    if worn_armor:
        ac_str = worn_armor.get("ac", "")

        # 轻甲：基础 + 完整DEX调整值
        if "dex" in str(ac_str):
            match = re.match(r"(\d+)[+-]dex", str(ac_str))
            if match:
                base = int(match.group(1))
                ac = base + dex_mod
        # 重甲：仅基础值（先于中甲判断，因为重甲AC也>=14）
        elif isinstance(ac_str, int) and "stealth_disadvantage" in worn_armor.get("properties", []):
            ac = ac_str
        # 中甲：基础 + 最小(DEX调整值, 2)
        elif isinstance(ac_str, int) and ac_str >= 14:
            ac = ac_str + min(dex_mod, 2)
        # 无护甲：10 + DEX
        else:
            ac = 10 + dex_mod
    else:
        # 没有护甲：10 + DEX
        ac = 10 + dex_mod

    # 加上盾牌加值
    ac += shield_ac

    return ac


def calculate_attack_bonus(ability_mod: int, proficiency_bonus: int) -> int:
    """计算攻击加值。Per COMB-02。"""
    return ability_mod + proficiency_bonus


def damage_roll(damage_expr: str, ability_mod: int) -> tuple[int, str]:
    """伤害计算：武器骰 + 能力调整值。Per COMB-03, D-03。"""
    base_total, base_breakdown = roll_dice(damage_expr)
    total = max(base_total + ability_mod, 1)  # 最低伤害为1

    # 构建伤害描述
    if ability_mod >= 0:
        breakdown = f"{base_breakdown} + {ability_mod} = {total}"
    else:
        breakdown = f"{base_breakdown} - {-ability_mod} = {total}"

    return total, breakdown


def resolve_loot(monster_data: dict) -> tuple[int, list[str]]:
    """从怪物掉落表中随机抽取战利品。返回 (金币, 物品ID列表)。Per COMB-06, D-14, D-15。"""
    loot_table = monster_data.get("loot_tables", {})
    if not loot_table:
        return 0, []

    gold_range = loot_table.get("gold", [0, 0])
    gold = random.randint(gold_range[0], gold_range[1])

    items = []
    for item_entry in loot_table.get("items", []):
        chance = item_entry.get("chance", 100)
        if random.randint(1, 100) <= chance:
            items.append(item_entry["id"])

    return gold, items
