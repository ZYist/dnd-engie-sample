"""Phase 2 集成测试 - 场景、导航、命令。"""

import json
from pathlib import Path

import pytest

from engine.scenario_loader import load_scenario, load_all_scenarios
from engine.world_model import WorldModel
from engine.command_parser import parse_command, DIRECTIONS
from engine.state_manager import PlayerState

SCENARIOS_DIR = Path(__file__).parent.parent / "scenarios"
DATA_DIR = Path(__file__).parent.parent / "data"


def _load_all():
    return load_all_scenarios(SCENARIOS_DIR)


def _load_data(name: str) -> dict:
    with open(DATA_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


# --- Scenario Loading ---

def test_all_scenarios_load():
    """SCEN-01/02/03: 所有场景可加载。"""
    scenarios = _load_all()
    assert len(scenarios) == 3
    ids = {s["id"] for s in scenarios}
    assert ids == {"blackstone_dungeon", "misty_forest", "wizard_tower"}


def test_scenario_metadata():
    """WRLD-02: 每个场景包含必需元数据。"""
    for sc in _load_all():
        assert "id" in sc, f"{sc.get('id', '?')} missing id"
        assert "title" in sc, f"{sc['id']} missing title"
        assert "intro" in sc, f"{sc['id']} missing intro"
        assert "starting_room" in sc, f"{sc['id']} missing starting_room"
        assert "rooms" in sc, f"{sc['id']} missing rooms"
        assert len(sc["rooms"]) >= 5, f"{sc['id']} has < 5 rooms"


def test_scenario_rooms_connected():
    """WRLD-04: 所有场景的房间图连通。"""
    for sc in _load_all():
        wm = WorldModel(sc)
        # Starting room exists
        assert wm.get_room(sc["starting_room"]) is not None, f"{sc['id']}: starting_room missing"
        # All exit targets exist
        for room_data in sc["rooms"]:
            for direction, target_id in room_data.get("exits", {}).items():
                assert wm.get_room(target_id) is not None, \
                    f"{sc['id']}: room {room_data['id']} exit {direction} -> {target_id} not found"


def test_scenario_has_endings():
    """SCEN-04: 每个场景有结局条件。"""
    for sc in _load_all():
        assert "endings" in sc, f"{sc['id']} missing endings"
        assert len(sc["endings"]) >= 1, f"{sc['id']} has no endings"


# --- Walkthrough Tests ---

def test_blackstone_dungeon_walkthrough():
    """SCEN-01: 黑石地牢路线测试。"""
    sc = load_scenario(SCENARIOS_DIR / "blackstone_dungeon.yaml")
    wm = WorldModel(sc)
    path = ["entrance", "torchlit_hall", "guard_room", "exit_hall"]
    current = path[0]
    for next_room in path[1:]:
        direction = None
        for d, target in wm.get_room(current).exits.items():
            if target == next_room:
                direction = d
                break
        assert direction is not None, f"No exit from {current} to {next_room}"
        assert wm.get_exit(current, direction) == next_room
        current = next_room


def test_misty_forest_walkthrough():
    """SCEN-02: 雾林路线测试。"""
    sc = load_scenario(SCENARIOS_DIR / "misty_forest.yaml")
    wm = WorldModel(sc)
    path = ["forest_edge", "deer_path", "stream_crossing", "hunter_camp"]
    current = path[0]
    for next_room in path[1:]:
        direction = None
        for d, target in wm.get_room(current).exits.items():
            if target == next_room:
                direction = d
                break
        assert direction is not None, f"No exit from {current} to {next_room}"
        assert wm.get_exit(current, direction) == next_room
        current = next_room


def test_wizard_tower_walkthrough():
    """SCEN-03: 法师塔路线测试。"""
    sc = load_scenario(SCENARIOS_DIR / "wizard_tower.yaml")
    wm = WorldModel(sc)
    path = ["tower_entrance", "ground_floor", "staircase", "upper_chamber"]
    current = path[0]
    for next_room in path[1:]:
        direction = None
        for d, target in wm.get_room(current).exits.items():
            if target == next_room:
                direction = d
                break
        assert direction is not None, f"No exit from {current} to {next_room}"
        assert wm.get_exit(current, direction) == next_room
        current = next_room


# --- Hidden Content ---

def test_hidden_objects_exist():
    """WRLD-06: 每个场景有隐藏物体。"""
    for sc in _load_all():
        hidden_count = sum(
            1 for room in sc["rooms"]
            for obj in room.get("objects", [])
            if obj.get("hidden", False)
        )
        assert hidden_count >= 1, f"{sc['id']} has no hidden objects"


def test_ability_checks_exist():
    """WRLD-06: 每个场景有属性检定。"""
    for sc in _load_all():
        check_count = sum(
            1 for room in sc["rooms"]
            for _ in room.get("checks", [])
        )
        assert check_count >= 1, f"{sc['id']} has no ability checks"


# --- Command Parser ---

def test_parse_all_command_synonyms():
    """CMD-01: 所有中文命令同义词。"""
    synonyms = {
        "查看": "look", "探索": "explore", "移动": "move",
        "攻击": "attack", "使用": "use", "休息": "rest",
        "状态": "status", "背包": "inventory", "帮助": "help",
        "保存": "save", "退出": "quit",
    }
    for cn, en in synonyms.items():
        verb, _ = parse_command(cn)
        assert verb == en, f"parse_command('{cn}') = {verb}, expected {en}"


def test_parse_directions_all_forms():
    """CMD-03: 所有方向形式。"""
    expected = {
        "北": "north", "南": "south", "东": "east", "西": "west",
        "north": "north", "south": "south", "east": "east", "west": "west",
        "北边": "north", "n": "north", "s": "south", "e": "east", "w": "west",
    }
    for text, direction in expected.items():
        verb, args = parse_command(text)
        assert verb == "move", f"parse_command('{text}') verb = {verb}, expected move"
        assert args == [direction], f"parse_command('{text}') args = {args}, expected [{direction}]"


# --- Data Files ---

def test_game_data_files_load():
    """DATA-01..06: 所有数据文件可加载。"""
    for name in ["monsters.json", "items.json", "spells.json", "random_tables.json", "classes.json"]:
        data = _load_data(name)
        assert data is not None, f"{name} loaded as None"


def test_game_data_cross_references():
    """DATA-03: 法师法术引用有效。"""
    classes = _load_data("classes.json")
    spells = _load_data("spells.json")
    for spell_key in classes["mage"]["spells"]:
        assert spell_key in spells, f"Mage spell '{spell_key}' not in spells.json"


# --- SCEN-04 Compliance ---

def test_scen04_compliance():
    """SCEN-04: 每个场景有多房间、敌人、物体、检定、结局。"""
    for sc in _load_all():
        rooms = sc["rooms"]
        assert len(rooms) >= 5, f"{sc['id']} has < 5 rooms"

        has_enemies = any(len(r.get("enemies", [])) > 0 for r in rooms)
        has_objects = any(len(r.get("objects", [])) > 0 for r in rooms)
        has_checks = any(len(r.get("checks", [])) > 0 for r in rooms)
        has_endings = len(sc.get("endings", [])) >= 1

        assert has_enemies, f"{sc['id']} has no enemies"
        assert has_objects, f"{sc['id']} has no objects"
        assert has_checks, f"{sc['id']} has no checks"
        assert has_endings, f"{sc['id']} has no endings"

        # All rooms have required fields
        for room in rooms:
            assert "id" in room, f"{sc['id']}: room missing id"
            assert "name" in room, f"{sc['id']}: room {room['id']} missing name"
            assert "description" in room, f"{sc['id']}: room {room['id']} missing description"
            assert "exits" in room, f"{sc['id']}: room {room['id']} missing exits"
