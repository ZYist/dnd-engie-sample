"""世界模型单元测试。"""

import pytest

from engine.world_model import WorldModel, Room, RoomObject, RoomEnemy, RoomCheck


def test_room_fields():
    """WRLD-03: Room 拥有所有必需字段。"""
    r = Room(id="test", name="测试房间", description="一个测试房间", exits={})
    assert r.id == "test"
    assert r.name == "测试房间"
    assert r.description == "一个测试房间"
    assert r.exits == {}
    assert r.objects == []
    assert r.enemies == []
    assert r.checks == []


def test_room_defaults():
    """WRLD-03: Room 默认值正确。"""
    r = Room(id="test", name="测试", description="描述")
    assert r.exits == {}
    assert r.objects == []
    assert r.enemies == []
    assert r.checks == []
    assert r.endings == []


def test_world_model_build():
    """WRLD-03: WorldModel 从场景数据构建房间图。"""
    scenario = {
        "rooms": [
            {"id": "a", "name": "A", "description": "", "exits": {"north": "b"}},
            {"id": "b", "name": "B", "description": "", "exits": {"south": "a"}},
        ]
    }
    wm = WorldModel(scenario)
    assert len(wm.rooms) == 2
    assert "a" in wm.rooms
    assert "b" in wm.rooms


def test_get_room():
    """WRLD-03: get_room 返回房间或 None。"""
    scenario = {
        "rooms": [
            {"id": "a", "name": "A", "description": "", "exits": {}},
        ]
    }
    wm = WorldModel(scenario)
    room = wm.get_room("a")
    assert room is not None
    assert room.id == "a"
    assert wm.get_room("nonexistent") is None


def test_get_exit():
    """WRLD-04: get_exit 返回目标房间 ID 或 None。"""
    scenario = {
        "rooms": [
            {"id": "a", "name": "A", "description": "", "exits": {"north": "b"}},
            {"id": "b", "name": "B", "description": "", "exits": {"south": "a"}},
        ]
    }
    wm = WorldModel(scenario)
    assert wm.get_exit("a", "north") == "b"
    assert wm.get_exit("b", "south") == "a"
    assert wm.get_exit("a", "south") is None
    assert wm.get_exit("nonexistent", "north") is None


def test_world_model_objects_enemies():
    """WRLD-03: WorldModel 正确加载物体和敌人。"""
    scenario = {
        "rooms": [
            {
                "id": "a",
                "name": "A",
                "description": "",
                "exits": {},
                "objects": [{"id": "key", "name": "钥匙", "description": "一把钥匙"}],
                "enemies": [{"id": "goblin", "name": "哥布林", "ac": 12, "hp": 5, "attack_bonus": 3, "damage": "1d6"}],
            }
        ]
    }
    wm = WorldModel(scenario)
    room = wm.get_room("a")
    assert len(room.objects) == 1
    assert room.objects[0]["id"] == "key"
    assert len(room.enemies) == 1
    assert room.enemies[0]["id"] == "goblin"


def test_room_object_dataclass():
    """WRLD-03: RoomObject 数据类。"""
    obj = RoomObject(id="key", name="钥匙", description="一把钥匙", hidden=True)
    assert obj.id == "key"
    assert obj.hidden is True


def test_room_enemy_dataclass():
    """WRLD-03: RoomEnemy 数据类。"""
    enemy = RoomEnemy(id="skel", name="骷髅", ac=13, hp=13, attack_bonus=4, damage="1d6+2")
    assert enemy.id == "skel"
    assert enemy.ac == 13


def test_room_check_dataclass():
    """WRLD-06: RoomCheck 数据类。"""
    check = RoomCheck(ability="wisdom", dc=13, description="搜索隐藏通道", reveal_objects=["map"])
    assert check.ability == "wisdom"
    assert check.dc == 13
    assert "map" in check.reveal_objects
