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
