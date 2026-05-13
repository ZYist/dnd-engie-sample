"""PlayerState 单元测试。"""

from engine.state_manager import PlayerState


def test_player_state_fields():
    """PlayerState 拥有所有必需字段。"""
    p = PlayerState()
    assert hasattr(p, "name")
    assert hasattr(p, "class_name")
    assert hasattr(p, "level")
    assert hasattr(p, "hp")
    assert hasattr(p, "max_hp")
    assert hasattr(p, "abilities")
    assert hasattr(p, "inventory")
    assert hasattr(p, "gold")
    assert hasattr(p, "current_room")
    assert hasattr(p, "flags")


def test_level_3_start():
    """默认等级为 3。"""
    assert PlayerState().level == 3


def test_default_abilities():
    """默认拥有 6 项属性。"""
    p = PlayerState()
    expected = {"strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"}
    assert set(p.abilities.keys()) == expected


def test_calculate_hp_fighter():
    """战士 HP: 10 + 2*6 + 3*2 = 28。"""
    p = PlayerState(abilities={"constitution": 14})
    p.calculate_hp(10)
    assert p.max_hp == 28
    assert p.hp == 28


def test_calculate_hp_mage():
    """法师 HP: 6 + 2*4 + 3*0 = 14。"""
    p = PlayerState(abilities={"constitution": 10})
    p.calculate_hp(6)
    assert p.max_hp == 14
    assert p.hp == 14


def test_to_dict():
    """to_dict 返回包含所有字段的字典。"""
    d = PlayerState().to_dict()
    assert "name" in d
    assert "level" in d
    assert "abilities" in d
    assert "inventory" in d


def test_from_dict_roundtrip():
    """to_dict → from_dict 保持所有字段一致。"""
    original = PlayerState(
        name="测试", class_name="战士", level=3,
        hp=20, max_hp=28, ac=16, attack_bonus=5,
        abilities={"strength": 15, "dexterity": 12, "constitution": 14,
                   "intelligence": 10, "wisdom": 10, "charisma": 8},
        inventory=[{"id": "sword", "name": "剑"}],
        gold=50, current_room="entrance", flags={"key": True}
    )
    d = original.to_dict()
    restored = PlayerState.from_dict(d)
    assert restored.name == original.name
    assert restored.hp == original.hp
    assert restored.abilities == original.abilities
    assert restored.inventory == original.inventory
    assert restored.flags == original.flags


def test_from_dict_missing_fields():
    """缺失字段使用默认值。"""
    p = PlayerState.from_dict({"name": "测试"})
    assert p.name == "测试"
    assert p.level == 3  # default
    assert p.hp == 0     # default
    assert p.abilities["strength"] == 10  # default
