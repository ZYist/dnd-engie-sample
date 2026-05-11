"""场景加载器单元测试。"""

import pytest
from pathlib import Path

from engine.scenario_loader import load_scenario, load_all_scenarios


def test_load_utf8sig(tmp_path):
    """WRLD-01: YAML 使用 utf-8-sig 编码加载。"""
    yaml_content = (
        "id: test\n"
        "title: 测试场景\n"
        "intro: 你好世界\n"
        "starting_room: r1\n"
        "rooms:\n"
        "  - id: r1\n"
        "    name: 房间1\n"
        "    description: 描述\n"
        "    exits: {}\n"
    )
    filepath = tmp_path / "test.yaml"
    filepath.write_text(yaml_content, encoding="utf-8-sig")
    data = load_scenario(filepath)
    assert data["id"] == "test"
    assert data["title"] == "测试场景"


def test_scenario_fields():
    """WRLD-02: 场景包含所有必需字段。"""
    yaml_content = (
        "id: test\n"
        "title: 测试\n"
        "intro: 简介\n"
        "starting_room: r1\n"
        "rooms:\n"
        "  - id: r1\n"
        "    name: 房间\n"
        "    description: 描述\n"
        "    exits: {}\n"
    )
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False, encoding="utf-8") as f:
        f.write(yaml_content)
        filepath = Path(f.name)
    data = load_scenario(filepath)
    assert "id" in data
    assert "title" in data
    assert "intro" in data
    assert "starting_room" in data
    assert "rooms" in data
    filepath.unlink()


def test_room_fields():
    """WRLD-02: 房间包含必需字段。"""
    yaml_content = (
        "id: test\n"
        "title: 测试\n"
        "intro: 简介\n"
        "starting_room: r1\n"
        "rooms:\n"
        "  - id: r1\n"
        "    name: 房间1\n"
        "    description: 描述\n"
        "    exits: {north: r2}\n"
        "  - id: r2\n"
        "    name: 房间2\n"
        "    description: 描述2\n"
        "    exits: {south: r1}\n"
    )
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False, encoding="utf-8") as f:
        f.write(yaml_content)
        filepath = Path(f.name)
    data = load_scenario(filepath)
    for room in data["rooms"]:
        assert "id" in room
        assert "name" in room
        assert "description" in room
        assert "exits" in room
    filepath.unlink()


def test_exit_validation(caplog):
    """WRLD-07: 加载时验证出口目标，警告无效出口。"""
    yaml_content = (
        "id: test\n"
        "title: 测试\n"
        "intro: 简介\n"
        "starting_room: r1\n"
        "rooms:\n"
        "  - id: r1\n"
        "    name: 房间1\n"
        "    description: 描述\n"
        "    exits: {north: nonexistent}\n"
    )
    import tempfile
    import logging
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False, encoding="utf-8") as f:
        f.write(yaml_content)
        filepath = Path(f.name)
    with caplog.at_level(logging.WARNING):
        data = load_scenario(filepath)
    assert "不存在的房间" in caplog.text
    filepath.unlink()


def test_starting_room_validation():
    """WRLD-07: 无效 starting_room 抛出 ValueError。"""
    yaml_content = (
        "id: test\n"
        "title: 测试\n"
        "intro: 简介\n"
        "starting_room: nonexistent\n"
        "rooms:\n"
        "  - id: r1\n"
        "    name: 房间1\n"
        "    description: 描述\n"
        "    exits: {}\n"
    )
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False, encoding="utf-8") as f:
        f.write(yaml_content)
        filepath = Path(f.name)
    with pytest.raises(ValueError, match="starting_room"):
        load_scenario(filepath)
    filepath.unlink()


def test_load_all_scenarios(tmp_path):
    """WRLD-01: load_all_scenarios 加载目录下所有场景。"""
    yaml1 = (
        "id: s1\n"
        "title: 场景1\n"
        "intro: 简介1\n"
        "starting_room: r1\n"
        "rooms:\n"
        "  - id: r1\n"
        "    name: 房间\n"
        "    description: 描述\n"
        "    exits: {}\n"
    )
    yaml2 = (
        "id: s2\n"
        "title: 场景2\n"
        "intro: 简介2\n"
        "starting_room: r1\n"
        "rooms:\n"
        "  - id: r1\n"
        "    name: 房间\n"
        "    description: 描述\n"
        "    exits: {}\n"
    )
    (tmp_path / "s1.yaml").write_text(yaml1, encoding="utf-8")
    (tmp_path / "s2.yaml").write_text(yaml2, encoding="utf-8")
    scenarios = load_all_scenarios(tmp_path)
    assert len(scenarios) == 2
    ids = {s["id"] for s in scenarios}
    assert ids == {"s1", "s2"}
