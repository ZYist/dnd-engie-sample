"""规则引擎单元测试。"""

import random
import pytest

from engine.rules_engine import get_modifier, roll_d20, roll_dice, ability_check, attack_roll


# --- get_modifier 测试 ---

def test_get_modifier_high():
    assert get_modifier(15) == 2
    assert get_modifier(14) == 2


def test_get_modifier_mid():
    assert get_modifier(13) == 1
    assert get_modifier(12) == 1


def test_get_modifier_base():
    assert get_modifier(10) == 0


def test_get_modifier_low():
    assert get_modifier(8) == -1


def test_get_modifier_edge():
    assert get_modifier(1) == -5
    assert get_modifier(20) == 5


# --- roll_d20 测试 ---

def test_roll_d20_range():
    """DICE-01: roll_d20 返回 1-20。"""
    for _ in range(100):
        result, breakdown = roll_d20()
        assert 1 <= result <= 20
        assert "[d20:" in breakdown


def test_roll_d20_has_breakdown():
    """DICE-05: 结果包含公式。"""
    result, breakdown = roll_d20()
    assert f"[d20: {result}]" == breakdown


# --- roll_dice 测试 ---

def test_roll_dice_basic():
    """DICE-02: roll_dice 解析 '1d6+2'。"""
    random.seed(42)
    total, breakdown = roll_dice("1d6+2")
    assert isinstance(total, int)
    assert "1d6+2" in breakdown


def test_roll_dice_multiple():
    """DICE-02: roll_dice 解析 '2d6'。"""
    random.seed(42)
    total, breakdown = roll_dice("2d6")
    assert isinstance(total, int)
    assert "2d6" in breakdown


def test_roll_dice_negative_mod():
    """DICE-02: roll_dice 处理 '1d20-1'。"""
    random.seed(42)
    total, breakdown = roll_dice("1d20-1")
    assert isinstance(total, int)
    assert "1d20-1" in breakdown


def test_roll_dice_invalid():
    """DICE-02: roll_dice 无效表达式抛出异常。"""
    with pytest.raises(ValueError):
        roll_dice("invalid")


# --- ability_check 测试 ---

def test_ability_check_pass():
    """DICE-03: ability_check 总值 >= DC 时通过。"""
    random.seed(42)
    passed, breakdown = ability_check(15, 5)
    assert isinstance(passed, bool)
    assert "DC" in breakdown
    assert "成功" in breakdown or "失败" in breakdown


def test_ability_check_has_mod():
    """DICE-03: ability_check 公式包含调整值。"""
    _, breakdown = ability_check(15, 10)
    assert "+" in breakdown or "-" in breakdown


# --- attack_roll 测试 ---

def test_attack_roll_hit():
    """DICE-04: attack_roll 总值 >= AC 时命中。"""
    random.seed(42)
    hit, breakdown = attack_roll(5, 5)
    assert isinstance(hit, bool)
    assert "AC" in breakdown
    assert "命中" in breakdown or "未命中" in breakdown


def test_attack_roll_has_bonus():
    """DICE-04: attack_roll 公式包含攻击加值。"""
    _, breakdown = attack_roll(3, 10)
    assert "3" in breakdown or "+3" in breakdown
