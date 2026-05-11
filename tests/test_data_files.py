"""游戏数据文件单元测试。"""

import json
from pathlib import Path

import pytest

DATA_DIR = Path(__file__).parent.parent / "data"


def _load(name: str) -> dict:
    with open(DATA_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


def test_monsters_loads():
    """DATA-01: monsters.json 包含怪物数据。"""
    data = _load("monsters.json")
    assert len(data) >= 5


def test_monsters_fields():
    """DATA-01: 每个怪物包含必需字段。"""
    data = _load("monsters.json")
    for key, monster in data.items():
        assert "name" in monster, f"{key} missing name"
        assert "ac" in monster, f"{key} missing ac"
        assert "hp" in monster, f"{key} missing hp"
        assert "attack_bonus" in monster, f"{key} missing attack_bonus"
        assert "damage" in monster, f"{key} missing damage"
        assert "cr" in monster, f"{key} missing cr"


def test_items_loads():
    """DATA-02: items.json 包含物品数据。"""
    data = _load("items.json")
    assert len(data) >= 10


def test_items_fields():
    """DATA-02: 每个物品包含必需字段。"""
    data = _load("items.json")
    for key, item in data.items():
        assert "name" in item, f"{key} missing name"
        assert "type" in item, f"{key} missing type"


def test_spells_loads():
    """DATA-04: spells.json 包含法术数据。"""
    data = _load("spells.json")
    assert len(data) >= 6


def test_spells_fields():
    """DATA-04: 每个法术包含必需字段。"""
    data = _load("spells.json")
    for key, spell in data.items():
        assert "name" in spell, f"{key} missing name"
        assert "level" in spell, f"{key} missing level"
        assert "school" in spell, f"{key} missing school"


def test_random_tables_loads():
    """DATA-05: random_tables.json 包含随机表。"""
    data = _load("random_tables.json")
    assert "encounter_tables" in data
    assert "loot_tables" in data


def test_random_tables_encounters():
    """DATA-05: 遭遇表包含至少1个场景。"""
    data = _load("random_tables.json")
    assert len(data["encounter_tables"]) >= 1


def test_random_tables_loot():
    """DATA-05: 战利品表包含至少1个CR等级。"""
    data = _load("random_tables.json")
    assert len(data["loot_tables"]) >= 1


def test_classes_mage_spells():
    """DATA-03: 法师职业包含法术列表。"""
    data = _load("classes.json")
    assert "mage" in data
    assert "spells" in data["mage"]
    assert len(data["mage"]["spells"]) >= 6


def test_classes_mage_spells_valid():
    """DATA-03: 法师法术列表中的法术都存在于 spells.json。"""
    classes = _load("classes.json")
    spells = _load("spells.json")
    for spell_key in classes["mage"]["spells"]:
        assert spell_key in spells, f"Mage spell '{spell_key}' not found in spells.json"
