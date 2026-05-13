"""存档管理器 - 游戏存档的保存、加载和列表功能。"""

import json
import os
from datetime import datetime
from pathlib import Path

from engine.state_manager import PlayerState
from engine.scenario_loader import load_all_scenarios

SAVES_DIR = Path(__file__).parent.parent / "saves"
SCHEMA_VERSION = 1


def write_json_atomic(filepath: Path, data: dict, encoding: str = "utf-8-sig") -> None:
    """原子写入 JSON 文件（临时文件 + os.replace）。"""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = filepath.with_suffix(".json.tmp")
    try:
        with open(tmp_path, "w", encoding=encoding) as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(str(tmp_path), str(filepath))
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise


def load_from_file(filepath: Path, slot_num: int) -> dict | None:
    """从文件加载 JSON 数据，失败返回 None。"""
    if not filepath.exists():
        return None
    try:
        with open(filepath, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        print(f"存档{slot_num}损坏，无法读取")
        return None


def save_game(player: PlayerState, scenario: dict, slot: int) -> bool:
    """保存游戏到指定存档位。"""
    filepath = SAVES_DIR / f"save_{slot}.json"

    # 查找房间显示名
    room_name = ""
    for room in scenario.get("rooms", []):
        if room["id"] == player.current_room:
            room_name = room["name"]
            break

    save_data = {
        "schema_version": SCHEMA_VERSION,
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "player_name": player.name,
            "class_name": player.class_name,
            "level": player.level,
            "scenario_title": scenario.get("title", ""),
            "current_room_name": room_name,
        },
        "player": player.to_dict(),
        "scenario_id": scenario.get("id", ""),
    }

    write_json_atomic(filepath, save_data)
    return True


def list_saves() -> list[dict | None]:
    """列出所有存档位的状态。返回长度为5的列表。"""
    saves = []
    for i in range(1, 6):
        filepath = SAVES_DIR / f"save_{i}.json"
        data = load_from_file(filepath, i)
        if data and "metadata" in data:
            saves.append({"slot": i, **data["metadata"]})
        else:
            saves.append(None)
    return saves


def load_game(slot: int, scenarios_dir: Path) -> tuple[PlayerState | None, dict | None]:
    """从存档位加载游戏。返回 (player, scenario) 或 (None, None)。"""
    filepath = SAVES_DIR / f"save_{slot}.json"
    data = load_from_file(filepath, slot)
    if data is None:
        return None, None

    # D-11: Version mismatch - best effort load
    schema_ver = data.get("schema_version", 0)
    if schema_ver > SCHEMA_VERSION:
        print(f"警告: 存档版本 ({schema_ver}) 高于当前版本 ({SCHEMA_VERSION})，尝试加载...")

    # Restore player state (D-10: missing fields get defaults)
    player_data = data.get("player", {})
    player = PlayerState.from_dict(player_data)

    # Find scenario by ID
    scenario_id = data.get("scenario_id", "")
    scenarios = load_all_scenarios(scenarios_dir)
    scenario = next((s for s in scenarios if s["id"] == scenario_id), None)

    if scenario is None:
        print(f"错误: 找不到场景 '{scenario_id}'")
        return None, None

    # Verify current_room exists in scenario
    room_ids = {r["id"] for r in scenario.get("rooms", [])}
    if player.current_room not in room_ids:
        print("警告: 存档中的房间不存在，回到起始房间")
        player.current_room = scenario["starting_room"]

    return player, scenario
