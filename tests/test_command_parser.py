"""命令解析器单元测试。"""

import pytest

from engine.command_parser import parse_command, SYNONYMS, DIRECTIONS


def test_chinese_synonyms():
    """CMD-01: 中文动词映射。"""
    assert parse_command("查看") == ("look", [])
    assert parse_command("探索") == ("explore", [])
    assert parse_command("移动") == ("move", [])
    assert parse_command("攻击") == ("attack", [])
    assert parse_command("使用") == ("use", [])
    assert parse_command("休息") == ("rest", [])
    assert parse_command("状态") == ("status", [])
    assert parse_command("背包") == ("inventory", [])
    assert parse_command("帮助") == ("help", [])
    assert parse_command("保存") == ("save", [])
    assert parse_command("退出") == ("quit", [])


def test_english_synonyms():
    """CMD-01: 英文动词映射。"""
    assert parse_command("look") == ("look", [])
    assert parse_command("explore") == ("explore", [])
    assert parse_command("move") == ("move", [])
    assert parse_command("attack") == ("attack", [])
    assert parse_command("use") == ("use", [])
    assert parse_command("rest") == ("rest", [])
    assert parse_command("status") == ("status", [])
    assert parse_command("inventory") == ("inventory", [])
    assert parse_command("help") == ("help", [])
    assert parse_command("save") == ("save", [])
    assert parse_command("quit") == ("quit", [])


def test_short_forms():
    """CMD-01: 简写形式。"""
    assert parse_command("l") == ("look", [])
    assert parse_command("i") == ("inventory", [])
    assert parse_command("?") == ("help", [])
    assert parse_command("q") == ("quit", [])
    assert parse_command("n") == ("move", ["north"])
    assert parse_command("s") == ("move", ["south"])
    assert parse_command("e") == ("move", ["east"])
    assert parse_command("w") == ("move", ["west"])


def test_direction_standalone():
    """CMD-03: 独立方向词。"""
    assert parse_command("北") == ("move", ["north"])
    assert parse_command("南") == ("move", ["south"])
    assert parse_command("东") == ("move", ["east"])
    assert parse_command("西") == ("move", ["west"])
    assert parse_command("north") == ("move", ["north"])
    assert parse_command("south") == ("move", ["south"])
    assert parse_command("east") == ("move", ["east"])
    assert parse_command("west") == ("move", ["west"])


def test_direction_forms():
    """CMD-03: 方向变体。"""
    assert parse_command("北边") == ("move", ["north"])
    assert parse_command("南方") == ("move", ["south"])
    assert parse_command("东方") == ("move", ["east"])
    assert parse_command("西方") == ("move", ["west"])


def test_direction_with_verb():
    """CMD-03: 动词+方向组合。"""
    assert parse_command("go north") == ("move", ["north"])
    assert parse_command("去北边") == ("move", ["north"])
    assert parse_command("走南") == ("move", ["south"])
    assert parse_command("移动东") == ("move", ["east"])


def test_unknown_command():
    """CMD-04: 未知命令返回 suggest 或 unknown。"""
    verb, args = parse_command("看看")
    assert verb in ("suggest", "unknown")


def test_args_passed():
    """CMD-01: 参数正确传递。"""
    assert parse_command("roll 2d6+4") == ("roll", ["2d6+4"])
    assert parse_command("check 力量 10") == ("check", ["力量", "10"])


def test_empty_input():
    """空输入返回 unknown。"""
    assert parse_command("") == ("unknown", [])
    assert parse_command("   ") == ("unknown", [])


def test_suggest_on_close_match():
    """CMD-04: 模糊匹配给出建议。"""
    verb, args = parse_command("hlep")
    if verb == "suggest":
        assert args[1] == "help"
    else:
        assert verb == "unknown"
