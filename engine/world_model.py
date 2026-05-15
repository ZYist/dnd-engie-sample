"""世界模型 - 房间图与导航。"""

from dataclasses import dataclass, field


@dataclass
class RoomObject:
    """房间内可交互物体。"""
    id: str
    name: str
    description: str
    hidden: bool = False


@dataclass
class RoomEnemy:
    """房间内敌人。"""
    id: str
    name: str
    ac: int
    hp: int
    attack_bonus: int
    damage: str
    description: str = ""


@dataclass
class RoomCheck:
    """房间内属性检定。"""
    ability: str
    dc: int
    description: str
    reveal_objects: list[str] = field(default_factory=list)


@dataclass
class Room:
    """房间。"""
    id: str
    name: str
    description: str
    exits: dict[str, str] = field(default_factory=dict)
    objects: list[dict] = field(default_factory=list)
    enemies: list[dict] = field(default_factory=list)
    checks: list[dict] = field(default_factory=list)
    endings: list[dict] = field(default_factory=list)
    combat_state: dict = field(default_factory=dict)


class WorldModel:
    """世界模型 - 管理房间图和导航。"""

    def __init__(self, scenario_data: dict):
        """从场景数据构建世界模型。

        Args:
            scenario_data: 场景数据字典，包含 rooms 列表。
        """
        self.scenario = scenario_data
        self.rooms: dict[str, Room] = {}
        for room_data in scenario_data["rooms"]:
            room = Room(
                id=room_data["id"],
                name=room_data["name"],
                description=room_data["description"],
                exits=room_data.get("exits", {}),
                objects=room_data.get("objects", []),
                enemies=room_data.get("enemies", []),
                checks=room_data.get("checks", []),
                endings=room_data.get("endings", []),
            )
            self.rooms[room.id] = room

    def get_room(self, room_id: str) -> Room | None:
        """获取房间，不存在返回 None。"""
        return self.rooms.get(room_id)

    def get_exit(self, room_id: str, direction: str) -> str | None:
        """获取出口目标房间 ID，不存在返回 None。"""
        room = self.rooms.get(room_id)
        if room:
            return room.exits.get(direction)
        return None
