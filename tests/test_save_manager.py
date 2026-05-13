"""save_manager 单元测试。"""

import json
import os
from pathlib import Path

import pytest

from engine.state_manager import PlayerState


SCENARIO = {
    "id": "test_scenario",
    "title": "测试场景",
    "rooms": [
        {"id": "room1", "name": "房间一", "description": "测试房间"},
        {"id": "room2", "name": "房间二", "description": "另一个房间"},
    ],
    "starting_room": "room1",
}


def make_test_player(**overrides) -> PlayerState:
    """创建测试用 PlayerState。"""
    defaults = dict(
        name="测试英雄", class_name="战士", level=3,
        hp=28, max_hp=28, ac=16, attack_bonus=5,
        abilities={"strength": 15, "dexterity": 12, "constitution": 14,
                   "intelligence": 10, "wisdom": 10, "charisma": 8},
        inventory=[{"id": "longsword", "name": "长剑", "type": "weapon"}],
        gold=10, current_room="room1", flags={"revealed_objects": []}
    )
    defaults.update(overrides)
    return PlayerState(**defaults)


@pytest.fixture(autouse=True)
def patch_saves_dir(tmp_path, monkeypatch):
    """将 SAVES_DIR 重定向到临时目录。"""
    saves_dir = tmp_path / "saves"
    saves_dir.mkdir()
    import engine.save_manager as sm
    monkeypatch.setattr(sm, "SAVES_DIR", saves_dir)
    return saves_dir


class TestWriteJsonAtomic:
    """write_json_atomic 测试。"""

    def test_writes_valid_json(self, tmp_path):
        """写入的文件包含有效 JSON。"""
        from engine.save_manager import write_json_atomic
        filepath = tmp_path / "test.json"
        data = {"key": "值"}
        write_json_atomic(filepath, data)
        with open(filepath, "r", encoding="utf-8-sig") as f:
            loaded = json.load(f)
        assert loaded == data

    def test_encoding_is_utf8_sig(self, tmp_path):
        """文件使用 utf-8-sig 编码（含 BOM）。"""
        from engine.save_manager import write_json_atomic
        filepath = tmp_path / "test.json"
        write_json_atomic(filepath, {"a": 1})
        with open(filepath, "rb") as f:
            raw = f.read(3)
        assert raw == b"\xef\xbb\xbf"  # UTF-8 BOM

    def test_cleanup_on_error(self, tmp_path, monkeypatch):
        """写入失败时清理 .tmp 文件。"""
        from engine.save_manager import write_json_atomic
        import os as _os
        filepath = tmp_path / "test.json"
        # Mock os.replace to raise, simulating a write failure
        original_replace = _os.replace
        def failing_replace(src, dst):
            raise OSError("simulated failure")
        monkeypatch.setattr(_os, "replace", failing_replace)
        with pytest.raises(OSError):
            write_json_atomic(filepath, {"a": 1})
        tmp_file = filepath.with_suffix(".json.tmp")
        assert not tmp_file.exists()


class TestSaveGame:
    """save_game 测试。"""

    def test_creates_save_file(self):
        """save_game 创建存档文件。"""
        from engine.save_manager import save_game
        player = make_test_player()
        save_game(player, SCENARIO, 1)
        from engine.save_manager import SAVES_DIR
        assert (SAVES_DIR / "save_1.json").exists()

    def test_save_schema(self):
        """存档文件包含正确的 schema。"""
        from engine.save_manager import save_game, SAVES_DIR
        player = make_test_player()
        save_game(player, SCENARIO, 1)
        with open(SAVES_DIR / "save_1.json", "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        assert data["schema_version"] == 1
        assert "metadata" in data
        assert "player" in data
        assert data["scenario_id"] == "test_scenario"

    def test_save_metadata(self):
        """metadata 包含所有必需字段。"""
        from engine.save_manager import save_game, SAVES_DIR
        player = make_test_player()
        save_game(player, SCENARIO, 1)
        with open(SAVES_DIR / "save_1.json", "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        meta = data["metadata"]
        assert "timestamp" in meta
        assert meta["player_name"] == "测试英雄"
        assert meta["class_name"] == "战士"
        assert meta["level"] == 3
        assert meta["scenario_title"] == "测试场景"
        assert meta["current_room_name"] == "房间一"

    def test_save_no_tmp_leftover(self):
        """save 完成后不留 .tmp 文件。"""
        from engine.save_manager import save_game, SAVES_DIR
        player = make_test_player()
        save_game(player, SCENARIO, 1)
        assert not (SAVES_DIR / "save_1.json.tmp").exists()

    def test_save_auto_creates_dir(self, tmp_path, monkeypatch):
        """saves/ 目录不存在时自动创建。"""
        import engine.save_manager as sm
        new_dir = tmp_path / "new_saves"
        monkeypatch.setattr(sm, "SAVES_DIR", new_dir)
        assert not new_dir.exists()
        player = make_test_player()
        sm.save_game(player, SCENARIO, 1)
        assert new_dir.exists()
        assert (new_dir / "save_1.json").exists()

    def test_save_room_name(self):
        """metadata 中 current_room_name 是房间显示名（非 ID）。"""
        from engine.save_manager import save_game, SAVES_DIR
        player = make_test_player(current_room="room2")
        save_game(player, SCENARIO, 2)
        with open(SAVES_DIR / "save_2.json", "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        assert data["metadata"]["current_room_name"] == "房间二"


class TestListSaves:
    """list_saves 测试。"""

    def test_empty_saves(self):
        """无存档时返回 5 个 None。"""
        from engine.save_manager import list_saves
        result = list_saves()
        assert len(result) == 5
        assert all(s is None for s in result)

    def test_with_data(self):
        """已保存的槽位返回 metadata，空槽位返回 None。"""
        from engine.save_manager import save_game, list_saves
        player = make_test_player()
        save_game(player, SCENARIO, 2)
        result = list_saves()
        assert result[0] is None
        assert result[1] is not None
        assert result[1]["slot"] == 2
        assert result[1]["player_name"] == "测试英雄"
        assert result[2] is None
        assert result[3] is None
        assert result[4] is None


class TestLoadFromFile:
    """load_from_file 测试。"""

    def test_load_existing_file(self, tmp_path):
        """加载已存在的文件。"""
        from engine.save_manager import write_json_atomic, load_from_file
        filepath = tmp_path / "test.json"
        data = {"key": "value"}
        write_json_atomic(filepath, data)
        result = load_from_file(filepath, 1)
        assert result == data

    def test_load_nonexistent(self, tmp_path):
        """加载不存在的文件返回 None。"""
        from engine.save_manager import load_from_file
        result = load_from_file(tmp_path / "nope.json", 1)
        assert result is None

    def test_load_corrupted(self, tmp_path):
        """损坏的文件返回 None，不崩溃。"""
        from engine.save_manager import load_from_file
        filepath = tmp_path / "bad.json"
        filepath.write_text("not valid json {{{", encoding="utf-8")
        result = load_from_file(filepath, 1)
        assert result is None
