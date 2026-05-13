"""玩家状态管理。"""

from dataclasses import dataclass, field, asdict
from typing import Any

from engine.rules_engine import get_modifier


@dataclass
class PlayerState:
    name: str = ""
    class_name: str = ""
    level: int = 3
    hp: int = 0
    max_hp: int = 0
    ac: int = 10
    attack_bonus: int = 0
    abilities: dict[str, int] = field(default_factory=lambda: {
        "strength": 10, "dexterity": 10, "constitution": 10,
        "intelligence": 10, "wisdom": 10, "charisma": 10
    })
    inventory: list[dict] = field(default_factory=list)
    gold: int = 0
    current_room: str = ""
    flags: dict[str, Any] = field(default_factory=dict)

    def calculate_hp(self, hit_die: int) -> None:
        """计算生命值上限。

        Level 1: max hit_die. Levels 2-3: average roll + CON mod per level.
        Formula: hit_die + (level-1) * (hit_die//2 + 1) + level * con_modifier
        """
        con_mod = get_modifier(self.abilities.get("constitution", 10))
        self.max_hp = hit_die + (self.level - 1) * (hit_die // 2 + 1) + self.level * con_mod
        self.hp = self.max_hp

    def get_modifier_for(self, ability: str) -> int:
        """获取指定属性的调整值。"""
        return get_modifier(self.abilities.get(ability, 10))

    def to_dict(self) -> dict:
        """序列化为字典，用于存档。"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "PlayerState":
        """从字典恢复，缺失字段用默认值。"""
        defaults = cls()
        return cls(
            name=data.get("name", defaults.name),
            class_name=data.get("class_name", defaults.class_name),
            level=data.get("level", defaults.level),
            hp=data.get("hp", defaults.hp),
            max_hp=data.get("max_hp", defaults.max_hp),
            ac=data.get("ac", defaults.ac),
            attack_bonus=data.get("attack_bonus", defaults.attack_bonus),
            abilities=data.get("abilities", defaults.abilities),
            inventory=data.get("inventory", defaults.inventory),
            gold=data.get("gold", defaults.gold),
            current_room=data.get("current_room", defaults.current_room),
            flags=data.get("flags", defaults.flags),
        )
