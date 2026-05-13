"""战斗系统 - 状态机与回合管理。"""

import random
from dataclasses import dataclass, field
from enum import Enum

from engine.rules_engine import roll_d20, roll_dice, attack_roll, damage_roll, calculate_ac, calculate_attack_bonus, get_modifier
from engine.state_manager import PlayerState


class CombatPhase(Enum):
    INITIATIVE = "initiative"
    PLAYER_TURN = "player_turn"
    ENEMY_TURN = "enemy_turn"
    RESOLVED = "resolved"


@dataclass
class Combatant:
    id: str
    name: str
    ac: int
    hp: int
    max_hp: int
    attack_bonus: int
    damage_expr: str
    initiative: int = 0
    is_player: bool = False


@dataclass
class CombatState:
    phase: CombatPhase = CombatPhase.INITIATIVE
    combatants: list[Combatant] = field(default_factory=list)
    turn_order: list[int] = field(default_factory=list)
    current_turn: int = 0
    round_number: int = 0
    loot_pending: list[dict] = field(default_factory=list)


class CombatSystem:
    """战斗系统管理器。"""

    def __init__(self):
        self.combat: CombatState | None = None

    def start_combat(self, player: PlayerState, enemies: list[dict], monster_db: dict) -> CombatState:
        """开始战斗 - 掷先攻并初始化战斗状态。"""
        # 掷先攻 - 玩家
        player_initiative, player_init_breakdown = roll_d20()
        player_dex_mod = get_modifier(player.abilities.get("dexterity", 10))
        player_total = player_initiative + player_dex_mod

        # 创建玩家战斗单位
        player_combatant = Combatant(
            id="player",
            name=player.name,
            ac=player.ac,
            hp=player.hp,
            max_hp=player.max_hp,
            attack_bonus=player.attack_bonus,
            damage_expr="",  # 玩家伤害来自武器
            initiative=player_total,
            is_player=True
        )

        # 创建敌人战斗单位
        enemy_combatants = []
        for enemy in enemies:
            # 查找怪物数据获取 DEX
            enemy_data = None
            for mid, mdata in monster_db.items():
                if mdata.get("name") == enemy["name"] or mid in enemy["id"]:
                    enemy_data = mdata
                    break

            # 默认 DEX 10
            enemy_dex = enemy_data.get("abilities", {}).get("dexterity", 10) if enemy_data else 10
            enemy_dex_mod = get_modifier(enemy_dex)
            enemy_initiative, _ = roll_d20()
            enemy_total = enemy_initiative + enemy_dex_mod

            enemy_combatant = Combatant(
                id=enemy["id"],
                name=enemy["name"],
                ac=enemy["ac"],
                hp=enemy["hp"],
                max_hp=enemy["hp"],
                attack_bonus=enemy["attack_bonus"],
                damage_expr=enemy["damage"],
                initiative=enemy_total,
                is_player=False
            )
            enemy_combatants.append(enemy_combatant)

        # 所有战斗单位
        all_combatants = [player_combatant] + enemy_combatants

        # 按先攻排序 (降序)
        all_combatants.sort(key=lambda c: c.initiative, reverse=True)

        # 创建战斗状态
        self.combat = CombatState(
            phase=CombatPhase.PLAYER_TURN,
            combatants=all_combatants,
            turn_order=list(range(len(all_combatants))),
            current_turn=0,
            round_number=1
        )

        return self.combat

    def execute_player_attack(self, player: PlayerState, target_id: str) -> tuple[str, bool]:
        """执行玩家攻击。"""
        if not self.combat:
            return "错误：战斗未开始", False

        # 查找目标
        target = next((c for c in self.combat.combatants if c.id == target_id), None)
        if not target or target.hp <= 0:
            return "错误：目标无效或已死亡", False

        # 获取玩家武器
        weapon = next((i for i in player.inventory if i.get("type") == "weapon"), None)
        if not weapon:
            return "你没有装备武器！", False

        # 确定使用的能力
        is_ranged = "ranged" in weapon.get("properties", [])
        ability_key = "dexterity" if is_ranged else "strength"
        ability_mod = player.get_modifier_for(ability_key)

        # 攻击检定
        hit, attack_breakdown = attack_roll(player.attack_bonus, target.ac)

        if not hit:
            return f"你用{weapon['name']}攻击{target.name}——{attack_breakdown}\n  ❌ 未命中！", False

        # 伤害计算
        damage, damage_breakdown = damage_roll(weapon["damage"], ability_mod)
        target.hp -= damage

        # 构建反馈
        feedback = f"你用{weapon['name']}攻击{target.name}——{attack_breakdown}\n"
        feedback += f"  ✅ 命中！伤害: {damage_breakdown}\n"
        feedback += f"  {target.name} HP: {target.hp}/{target.max_hp}"

        # 检查是否死亡
        killed = False
        if target.hp <= 0:
            feedback += f"\n  💀 {target.name}被击败了！"
            killed = True

        return feedback, killed

    def get_living_enemies(self) -> list[Combatant]:
        """获取存活的敌人。"""
        if not self.combat:
            return []
        return [c for c in self.combat.combatants if c.hp > 0 and not c.is_player]

    def is_combat_active(self) -> bool:
        """检查战斗是否仍在进行中。"""
        return self.combat is not None and self.combat.phase != CombatPhase.RESOLVED

    def end_combat(self):
        """结束战斗。"""
        if self.combat:
            self.combat.phase = CombatPhase.RESOLVED
            self.combat = None

    def execute_enemy_turns(self, player: PlayerState) -> list[str]:
        """执行所有存活敌人的回合。Per COMB-04, D-06。

        每个敌人独立进行攻击检定。
        返回所有敌人行动的反馈文本列表。
        """
        feedback = []
        for combatant in self.combat.combatants:
            if combatant.is_player or combatant.hp <= 0:
                continue
            # Enemy attacks player
            hit, attack_breakdown = attack_roll(combatant.attack_bonus, player.ac)
            if not hit:
                feedback.append(f"  {combatant.name}攻击你——{attack_breakdown}\n  ❌ 未命中！")
            else:
                damage, damage_breakdown = damage_roll(combatant.damage_expr, 0)
                player.hp -= damage
                text = f"  {combatant.name}攻击你——{attack_breakdown}\n  ✅ 命中！伤害: {damage_breakdown} → 你的HP: {player.hp}/{player.max_hp}"
                if player.hp <= 0:
                    text += "\n  💀 你倒下了..."
                feedback.append(text)
        return feedback

    def execute_opportunity_attacks(self, player: PlayerState, enemies: list[dict], combat_state: dict) -> list[str]:
        """逃跑时触发借机攻击。Per D-07。

        每个存活敌人进行一次攻击检定。
        返回借机攻击反馈文本列表。
        """
        feedback = []
        for enemy in enemies:
            state = combat_state.get(enemy["id"], {})
            hp = state.get("hp", 0)
            if hp <= 0:
                continue
            hit, attack_breakdown = attack_roll(enemy["attack_bonus"], player.ac)
            if not hit:
                feedback.append(f"  {enemy['name']}借机攻击——{attack_breakdown}\n  ❌ 未命中！")
            else:
                damage, damage_breakdown = damage_roll(enemy["damage"], 0)
                player.hp -= damage
                text = f"  {enemy['name']}借机攻击——{attack_breakdown}\n  ✅ 命中！伤害: {damage_breakdown} → 你的HP: {player.hp}/{player.max_hp}"
                feedback.append(text)
        return feedback