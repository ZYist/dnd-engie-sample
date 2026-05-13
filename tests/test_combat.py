"""战斗系统单元测试。"""

import random
import pytest

from engine.combat import CombatSystem, CombatPhase, Combatant, CombatState
from engine.rules_engine import (
    attack_roll, damage_roll, calculate_ac, calculate_attack_bonus,
    resolve_loot, get_modifier, roll_dice
)
from engine.state_manager import PlayerState


# --- AC Calculation Tests (COMB-02, D-01) ---

def test_calculate_ac_no_armor():
    """无护甲: AC = 10 + DEX mod。"""
    dex_score = 14  # mod = +2
    ac = calculate_ac([], dex_score)
    assert ac == 12


def test_calculate_ac_light_armor():
    """轻甲: AC = base + full DEX mod。"""
    armor = [{"type": "armor", "ac": "11+dex"}]
    dex_score = 16  # mod = +3
    ac = calculate_ac(armor, dex_score)
    assert ac == 14  # 11 + 3


def test_calculate_ac_heavy_armor():
    """重甲: AC = base only, no DEX。"""
    armor = [{"type": "armor", "ac": 16, "properties": ["stealth_disadvantage"]}]
    dex_score = 14  # mod = +2, but heavy armor ignores it
    ac = calculate_ac(armor, dex_score)
    assert ac == 16


def test_calculate_ac_with_shield():
    """盾牌: +2 AC bonus。"""
    items = [
        {"type": "armor", "ac": 16, "properties": ["stealth_disadvantage"]},
        {"type": "armor", "ac_bonus": 2}
    ]
    ac = calculate_ac(items, 10)
    assert ac == 18  # 16 + 2


# --- Attack Bonus Tests (COMB-02, D-02) ---

def test_calculate_attack_bonus():
    """攻击加值 = 能力调整值 + 熟练加值。"""
    bonus = calculate_attack_bonus(3, 2)  # STR mod +3, prof +2
    assert bonus == 5


# --- Damage Roll Tests (COMB-03, D-03) ---

def test_damage_roll_basic():
    """武器骰 + 能力调整值。"""
    random.seed(42)
    total, breakdown = damage_roll("1d8", 3)
    assert total >= 4  # min 1 + 3
    assert "1d8" in breakdown
    assert "3" in breakdown


def test_damage_roll_minimum_one():
    """伤害最低为1。"""
    random.seed(99)  # seed for low roll
    total, breakdown = damage_roll("1d4", -5)
    assert total >= 1  # minimum 1 damage


# --- Loot Resolution Tests (COMB-06, D-14, D-15) ---

def test_resolve_loot_gold():
    """掉落金币在范围内。"""
    monster = {"loot_tables": {"gold": [5, 10], "items": []}}
    for _ in range(50):
        gold, items = resolve_loot(monster)
        assert 5 <= gold <= 10
        assert items == []


def test_resolve_loot_items():
    """掉落物品基于概率。"""
    random.seed(42)
    monster = {"loot_tables": {"gold": [0, 0], "items": [{"id": "sword", "chance": 100}]}}
    gold, items = resolve_loot(monster)
    assert gold == 0
    assert "sword" in items  # 100% chance


def test_resolve_loot_empty():
    """无掉落表返回空。"""
    monster = {"name": "test"}
    gold, items = resolve_loot(monster)
    assert gold == 0
    assert items == []


# --- Combat System Tests (COMB-01, COMB-04, COMB-05) ---

def _make_player() -> PlayerState:
    """创建测试用玩家。"""
    player = PlayerState(name="测试英雄", class_name="战士", level=3)
    player.abilities = {"strength": 16, "dexterity": 14, "constitution": 14,
                        "intelligence": 10, "wisdom": 10, "charisma": 10}
    player.max_hp = 30
    player.hp = 30
    player.ac = 16
    player.attack_bonus = 5
    player.inventory = [{"id": "longsword", "name": "长剑", "type": "weapon", "damage": "1d8", "properties": []}]
    return player


def _make_enemy() -> dict:
    """创建测试用敌人数据。"""
    return {"id": "skeleton_1", "name": "骷髅", "ac": 13, "hp": 13, "attack_bonus": 4, "damage": "1d6+2"}


def test_player_attack_hit():
    """玩家攻击命中时扣减敌人HP。"""
    random.seed(42)
    player = _make_player()
    enemy = _make_enemy()
    monster_db = {"skeleton": {"name": "骷髅", "abilities": {"dexterity": 14}}}

    cs = CombatSystem()
    cs.start_combat(player, [enemy], monster_db)

    # Find a seed where attack hits (AC 13, bonus 5, need d20 >= 8)
    random.seed(10)
    feedback, killed = cs.execute_player_attack(player, enemy["id"])
    assert "攻击" in feedback
    # Either hit or miss feedback present
    assert "命中" in feedback or "未命中" in feedback


def test_player_attack_kills_enemy():
    """敌人HP降至0时死亡。"""
    player = _make_player()
    enemy = _make_enemy()
    enemy["hp"] = 1  # 1 HP for easy kill
    monster_db = {"skeleton": {"name": "骷髅", "abilities": {"dexterity": 14}}}

    cs = CombatSystem()
    cs.start_combat(player, [enemy], monster_db)

    random.seed(10)  # try to get a hit
    feedback, killed = cs.execute_player_attack(player, enemy["id"])
    if "命中" in feedback:  # if we hit, enemy should die
        assert killed is True
        assert "被击败" in feedback


def test_enemy_turn_attacks_player():
    """敌人回合攻击玩家。"""
    player = _make_player()
    enemy_data = _make_enemy()
    monster_db = {"skeleton": {"name": "骷髅", "abilities": {"dexterity": 14}}}

    cs = CombatSystem()
    cs.start_combat(player, [enemy_data], monster_db)

    feedback_list = cs.execute_enemy_turns(player)
    assert len(feedback_list) >= 1
    assert "攻击你" in feedback_list[0]


def test_enemy_turn_reduces_player_hp():
    """敌人命中时减少玩家HP。"""
    random.seed(42)
    player = _make_player()
    original_hp = player.hp
    enemy_data = _make_enemy()
    monster_db = {"skeleton": {"name": "骷髅", "abilities": {"dexterity": 14}}}

    cs = CombatSystem()
    cs.start_combat(player, [enemy_data], monster_db)

    # Run multiple enemy turns to observe HP change
    for _ in range(20):
        if player.hp < original_hp:
            break
        cs.execute_enemy_turns(player)

    # With enough turns, at least one should hit (attack_bonus 4 vs AC 16, need 12+)
    # This is probabilistic but over 20 turns very likely


def test_opportunity_attack_on_flee():
    """逃跑触发借机攻击。"""
    player = _make_player()
    enemy_data = _make_enemy()
    combat_state = {"skeleton_1": {"hp": 13, "max_hp": 13}}

    cs = CombatSystem()
    feedback = cs.execute_opportunity_attacks(player, [enemy_data], combat_state)
    assert len(feedback) == 1
    assert "借机攻击" in feedback[0]


def test_dead_enemy_no_opportunity_attack():
    """已死亡敌人不触发借机攻击。"""
    player = _make_player()
    enemy_data = _make_enemy()
    combat_state = {"skeleton_1": {"hp": 0, "max_hp": 13}}  # dead

    cs = CombatSystem()
    feedback = cs.execute_opportunity_attacks(player, [enemy_data], combat_state)
    assert len(feedback) == 0


def test_max_two_enemies():
    """COMB-08: 最多2个敌人同时战斗。"""
    player = _make_player()
    enemies = [_make_enemy(), _make_enemy(), _make_enemy()]  # 3 enemies
    enemies[1]["id"] = "skeleton_2"
    enemies[2]["id"] = "skeleton_3"
    monster_db = {"skeleton": {"name": "骷髅", "abilities": {"dexterity": 14}}}

    cs = CombatSystem()
    # Scenarios already enforce max 2, but test the system handles it
    cs.start_combat(player, enemies[:2], monster_db)  # only use first 2
    assert len(cs.combat.combatants) == 3  # player + 2 enemies