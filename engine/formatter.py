"""Rich 格式化显示工具。"""

from rich.console import Console

from engine.state_manager import PlayerState

ABILITY_NAMES_CN = {
    "strength": "力量", "dexterity": "敏捷", "constitution": "体质",
    "intelligence": "智力", "wisdom": "感知", "charisma": "魅力"
}


def display_character_sheet(console: Console, player: PlayerState) -> None:
    """显示角色状态。Per PLAY-04."""
    console.print("\n[bold]=== 角色状态 ===[/bold]")
    console.print(f"名字: {player.name}")
    console.print(f"职业: {player.class_name}")
    console.print(f"等级: {player.level}")
    console.print(f"生命值: [green]{player.hp}[/green]/{player.max_hp}")
    console.print(f"金币: {player.gold}")
    console.print("\n[bold]属性:[/bold]")
    for ability, score in player.abilities.items():
        mod = player.get_modifier_for(ability)
        mod_str = f"+{mod}" if mod >= 0 else str(mod)
        cn_name = ABILITY_NAMES_CN.get(ability, ability)
        console.print(f"  {cn_name}: {score} ({mod_str})")


def display_inventory(console: Console, player: PlayerState) -> None:
    """显示背包内容。Per PLAY-05."""
    console.print("\n[bold]=== 背包 ===[/bold]")
    if not player.inventory:
        console.print("  (空)")
        return
    for item in player.inventory:
        name = item.get("name", "未知物品")
        desc = item.get("description", "")
        console.print(f"  - {name}: {desc}")


def display_class_info(console: Console, class_data: dict) -> None:
    """显示职业选择信息。Per D-03: name + description + key abilities."""
    console.print(f"  {class_data['name']} ({class_data['name_en']})")
    console.print(f"  {class_data['description']}")
    key_abs = ", ".join(ABILITY_NAMES_CN.get(a, a) for a in class_data.get("key_abilities", []))
    console.print(f"  关键属性: {key_abs}")


def display_combat_status(console: Console, player: PlayerState, enemies: list[dict], combat_state: dict) -> None:
    """显示战斗状态概览。Per COMB-07。"""
    console.print("\n[bold]═══ 战斗状态 ═══[/bold]")
    # Player status
    hp_pct = player.hp / player.max_hp if player.max_hp > 0 else 0
    hp_color = "green" if hp_pct > 0.5 else "yellow" if hp_pct > 0.25 else "red"
    console.print(f"  ▶ 你:    HP [{hp_color}]{player.hp}[/{hp_color}]/{player.max_hp} | AC {player.ac} | 攻击+{player.attack_bonus}")

    # Enemy status
    for enemy in enemies:
        state = combat_state.get(enemy["id"], {})
        hp = state.get("hp", enemy.get("hp", 0))
        max_hp = state.get("max_hp", enemy.get("hp", 0))
        if hp <= 0:
            console.print(f"  💀 {enemy['name']}: 已击败")
        else:
            hp_pct = hp / max_hp if max_hp > 0 else 0
            hp_color = "red" if hp_pct > 0.5 else "yellow" if hp_pct > 0.25 else "red"
            console.print(f"  {enemy['name']}: HP [{hp_color}]{hp}[/{hp_color}]/{max_hp} | AC {enemy['ac']}")
