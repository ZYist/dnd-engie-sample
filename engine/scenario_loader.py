"""场景加载器 - YAML 场景文件加载与验证。"""

import logging
from pathlib import Path

import yaml

logger = logging.getLogger(__name__)


def load_scenario(filepath: Path) -> dict:
    """加载并验证 YAML 场景文件。

    Args:
        filepath: YAML 文件路径。

    Returns:
        场景数据字典。

    Raises:
        ValueError: 缺少必需字段或 starting_room 无效。
    """
    with open(filepath, "r", encoding="utf-8-sig") as f:
        data = yaml.safe_load(f)

    required = ["id", "title", "intro", "starting_room", "rooms"]
    missing = [k for k in required if k not in data]
    if missing:
        raise ValueError(f"场景文件缺少必需字段: {', '.join(missing)}")

    room_ids = {room["id"] for room in data["rooms"]}
    for room in data["rooms"]:
        for direction, target_id in room.get("exits", {}).items():
            if target_id not in room_ids:
                logger.warning(
                    f"场景 '{data['id']}': 房间 '{room['id']}' 的出口 "
                    f"'{direction}' 指向不存在的房间 '{target_id}'"
                )

    if data["starting_room"] not in room_ids:
        raise ValueError(
            f"场景 '{data['id']}': starting_room '{data['starting_room']}' 不在房间列表中"
        )

    return data


def load_all_scenarios(scenarios_dir: Path) -> list[dict]:
    """加载目录下所有场景文件。

    Args:
        scenarios_dir: 场景文件目录。

    Returns:
        成功加载的场景列表。
    """
    scenarios = []
    for filepath in scenarios_dir.glob("*.yaml"):
        try:
            scenario = load_scenario(filepath)
            scenarios.append(scenario)
        except Exception as e:
            logger.error(f"加载场景失败 {filepath}: {e}")
    return scenarios
