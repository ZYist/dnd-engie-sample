"""DND 文字冒险引擎 - 入口"""

import json
import random
from pathlib import Path

from rich.console import Console

from engine.state_manager import PlayerState
from engine.formatter import display_character_sheet, display_inventory, display_class_info, ABILITY_NAMES_CN
from engine.rules_engine import roll_d20, roll_dice, ability_check, attack_roll, calculate_ac, calculate_attack_bonus
from engine.scenario_loader import load_all_scenarios
from engine.world_model import WorldModel
from engine.command_parser import parse_command, DIRECTIONS

TITLE = "=== DND 文字冒险引擎 ==="
MENU_NEW_GAME = "1. 新游戏"
MENU_LOAD = "2. 读取存档"
MENU_RANDOM = "3. 随机冒险"
MENU_EXIT = "4. 退出"
PROMPT_CHOICE = "请选择 (1-4): "
MSG_NOT_IMPLEMENTED = "该功能尚未实现，敬请期待。"
MSG_GOODBYE = "再见！"
MSG_INVALID_CHOICE = "无效选择，请重新输入。"


def display_menu(console):
    """显示主菜单。"""
    console.print(f"\n[bold]{TITLE}[/bold]")
    console.print(MENU_NEW_GAME)
    console.print(MENU_LOAD)
    console.print(MENU_RANDOM)
    console.print(MENU_EXIT)
    console.print()


def load_classes() -> dict:
    """加载职业数据。"""
    classes_path = Path(__file__).parent / "data" / "classes.json"
    with open(classes_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_items() -> dict:
    """加载物品数据。"""
    items_path = Path(__file__).parent / "data" / "items.json"
    with open(items_path, "r", encoding="utf-8") as f:
        return json.load(f)


def select_scenario(console, scenarios_dir):
    """显示场景选择菜单，返回选中的场景数据。Per SCEN-05。"""
    scenarios = load_all_scenarios(scenarios_dir)
    if not scenarios:
        console.print("[red]没有可用的场景文件。[/red]")
        return None

    console.print("\n[bold]=== 选择冒险 ===[/bold]")
    for i, sc in enumerate(scenarios, 1):
        intro_short = sc["intro"][:50].replace("\n", " ")
        console.print(f"  {i}. {sc['title']} — {intro_short}...")
    console.print(f"  0. 返回主菜单")

    while True:
        choice = input("请选择场景编号: ").strip()
        if choice == "0":
            return None
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(scenarios):
                return scenarios[idx]
        except ValueError:
            pass
        console.print("[red]无效选择，请重新输入。[/red]")


def create_character(console):
    """角色创建流程。"""
    # 1. 输入名字
    console.print("\n请输入你的角色名字：")
    name = input().strip()
    if not name:
        name = "冒险者"

    # 2. 选择职业
    classes = load_classes()
    class_keys = list(classes.keys())
    while True:
        console.print("\n请选择职业：")
        for i, key in enumerate(class_keys, 1):
            console.print(f"\n{i}.", end=" ")
            display_class_info(console, classes[key])
        choice = input("\n请选择 (1-3): ").strip()
        if choice in ("1", "2", "3"):
            idx = int(choice) - 1
            class_key = class_keys[idx]
            break
        console.print("[red]无效选择，请重新输入。[/red]")

    # 3. 分配属性点
    player = PlayerState(name=name)
    standard_array = [15, 14, 13, 12, 10, 8]
    remaining = list(standard_array)
    ability_order = ["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]

    console.print("\n请分配属性点 (标准数组: 15, 14, 13, 12, 10, 8)")
    for ability in ability_order:
        cn_name = ABILITY_NAMES_CN[ability]
        while True:
            console.print(f"\n分配属性点 - {cn_name}")
            console.print(f"剩余点数: {remaining}")
            choice = input(f"选择一个数值分配给{cn_name}: ").strip()
            if choice in [str(s) for s in remaining]:
                score = int(choice)
                player.abilities[ability] = score
                remaining.remove(score)
                break
            console.print("[red]无效选择，请从剩余点数中选择。[/red]")

    # 4. 计算 HP
    hit_die = classes[class_key]["hit_die"]
    player.calculate_hp(hit_die)
    player.class_name = classes[class_key]["name"]

    # D-04: Starting equipment by class
    starting_gear = {
        "fighter": ["longsword", "chain_mail"],
        "ranger": ["longbow", "leather_armor"],
        "mage": ["quarterstaff"],
    }
    gear_ids = starting_gear.get(class_key, [])
    items_data = load_items()
    for item_id in gear_ids:
        if item_id in items_data:
            item = dict(items_data[item_id])
            item["id"] = item_id
            player.inventory.append(item)

    # D-10: Calculate AC from equipped armor
    player.ac = calculate_ac(player.inventory, player.abilities.get("dexterity", 10))

    # Calculate attack bonus: proficiency_bonus + ability_mod
    # Melee uses STR, ranged uses DEX
    weapon = next((i for i in player.inventory if i.get("type") == "weapon"), None)
    if weapon:
        is_ranged = "ranged" in weapon.get("properties", [])
        ability_key = "dexterity" if is_ranged else "strength"
        ability_mod = player.get_modifier_for(ability_key)
        prof_bonus = classes[class_key].get("proficiency_bonus", 2)
        player.attack_bonus = calculate_attack_bonus(ability_mod, prof_bonus)

    # 5. 显示角色信息
    console.print("\n[bold green]角色创建完成！[/bold green]")
    display_character_sheet(console, player)
    display_inventory(console, player)

    return player


# --- 命令处理函数 ---

ABILITY_NAMES_CN_TO_KEY = {
    "力量": "strength", "敏捷": "dexterity", "体质": "constitution",
    "智力": "intelligence", "感知": "wisdom", "魅力": "charisma"
}


def handle_status(console, player, args):
    """显示角色状态。"""
    display_character_sheet(console, player)


def handle_inventory(console, player, args):
    """显示背包。"""
    display_inventory(console, player)


def handle_roll(console, player, args):
    """掷骰子。"""
    if not args:
        console.print("[yellow]用法: roll <表达式> (例如: roll 2d6+4)[/yellow]")
        return
    expression = args[0]
    try:
        total, breakdown = roll_dice(expression)
        console.print(f"[bold cyan]{breakdown}[/bold cyan]")
    except ValueError:
        console.print(f"[red]无效的骰子表达式: {expression}[/red]")


def handle_check(console, player, args):
    """进行属性检定。"""
    if len(args) < 2:
        console.print("[yellow]用法: check <属性> <DC> (例如: check 力量 10)[/yellow]")
        return
    ability_input = args[0]
    ability_key = ABILITY_NAMES_CN_TO_KEY.get(ability_input, ability_input)
    if ability_key not in player.abilities:
        console.print(f"[red]未知属性: {ability_input}[/red]")
        return
    try:
        dc = int(args[1])
    except ValueError:
        console.print(f"[red]无效的 DC 值: {args[1]}[/red]")
        return
    score = player.abilities[ability_key]
    passed, breakdown = ability_check(score, dc)
    console.print(f"[bold cyan]{breakdown}[/bold cyan]")


def handle_help(console, player, args):
    """显示帮助。Per CMD-05。"""
    console.print("\n[bold]=== 可用命令 ===[/bold]")
    console.print("  status (状态)        - 查看角色状态")
    console.print("  inventory (背包)     - 查看背包")
    console.print("  look (查看)          - 查看当前房间")
    console.print("  explore (探索)       - 探索当前房间")
    console.print("  move <方向> (移动)   - 移动 (北/南/东/西)")
    console.print("  attack (攻击)        - 攻击敌人")
    console.print("  use (使用)           - 使用物品")
    console.print("  rest (休息)          - 休息恢复")
    console.print("  save (保存)          - 保存游戏")
    console.print("  roll <表达式> (掷骰) - 掷骰子")
    console.print("  check <属性> <DC> (检定) - 进行属性检定")
    console.print("  help (帮助)          - 显示此帮助")
    console.print("  quit (退出)          - 退出游戏")


def handle_quit(console, player, args):
    """退出游戏。"""
    console.print("再见！")
    return "quit"


def handle_look(console, player, args, world_model):
    """查看当前房间。Per WRLD-05, D-05。"""
    if world_model is None:
        console.print("[red]错误：没有加载场景。[/red]")
        return
    room = world_model.get_room(player.current_room)
    if not room:
        console.print("[red]错误：找不到当前房间。[/red]")
        return

    # Room name and description
    console.print(f"\n[bold]{room.name}[/bold]")
    console.print(room.description)

    # Visible exits
    if room.exits:
        exit_dirs = list(room.exits.keys())
        console.print(f"\n[bold]出口:[/bold] {', '.join(exit_dirs)}")

    # Visible objects (not hidden, or revealed)
    revealed = player.flags.get("revealed_objects", [])
    visible_objects = [
        obj for obj in room.objects
        if not obj.get("hidden", False) or obj["id"] in revealed
    ]
    if visible_objects:
        console.print("\n[bold]物品:[/bold]")
        for obj in visible_objects:
            console.print(f"  - {obj['name']}: {obj['description']}")

    # Visible enemies
    if room.enemies:
        console.print("\n[bold]敌人:[/bold]")
        for enemy in room.enemies:
            desc = enemy.get("description", "")
            state = room.combat_state.get(enemy["id"], {})
            hp = state.get("hp", enemy.get("hp", 0))
            max_hp = state.get("max_hp", enemy.get("hp", 0))
            hp_str = f" (HP: {hp}/{max_hp})" if state else ""
            console.print(f"  - {enemy['name']}{hp_str}" + (f": {desc}" if desc else ""))


def handle_explore(console, player, args, world_model):
    """探索当前房间以发现隐藏内容。Per WRLD-06, D-06, D-07, D-08。"""
    if world_model is None:
        console.print("[red]错误：没有加载场景。[/red]")
        return
    room = world_model.get_room(player.current_room)
    if not room:
        console.print("[red]错误：找不到当前房间。[/red]")
        return

    # Check if room has any checks
    if not room.checks:
        console.print("你仔细搜索了一番，但没有发现任何异常。")
        return

    # Perform ability check for each check in room
    for check in room.checks:
        ability = check["ability"]
        dc = check["dc"]
        ability_score = player.abilities.get(ability, 10)

        passed, breakdown = ability_check(ability_score, dc)
        console.print(f"\n{check['description']}")
        console.print(f"[cyan]{breakdown}[/cyan]")

        if passed:
            # Reveal hidden objects
            for obj_id in check.get("reveal_objects", []):
                if obj_id not in player.flags.get("revealed_objects", []):
                    player.flags.setdefault("revealed_objects", []).append(obj_id)
                    # Find and display the object
                    for obj in room.objects:
                        if obj["id"] == obj_id:
                            console.print(f"[green]你发现了: {obj['name']}[/green]")
                            console.print(f"  {obj['description']}")
        else:
            console.print("你仔细搜索了一番，但没有发现任何异常。")


def handle_move(console, player, args, world_model):
    """移动到指定方向的房间。Per WRLD-04, D-10。"""
    if world_model is None:
        console.print("[red]错误：没有加载场景。[/red]")
        return

    # Extract direction from args
    direction = None
    if args:
        # Try DIRECTIONS mapping on each arg
        for arg in args:
            d = DIRECTIONS.get(arg.lower())
            if d:
                direction = d
                break

    if not direction:
        console.print("[yellow]请指定方向。用法: move <方向> (北/南/东/西)[/yellow]")
        return

    # D-07: Check for enemies → opportunity attacks on flee
    room = world_model.get_room(player.current_room)
    living_enemies = [
        e for e in room.enemies
        if room.combat_state.get(e["id"], {}).get("hp", e.get("hp", 0)) > 0
    ]
    if living_enemies:
        console.print("\n[yellow]敌人挡住了去路！逃跑会触发借机攻击。[/yellow]")
        confirm = input("确定逃跑？(y/n): ").strip().lower()
        if confirm != "y":
            return
        # Opportunity attacks
        from engine.combat import CombatSystem
        combat_sys = CombatSystem()
        oa_feedback = combat_sys.execute_opportunity_attacks(player, living_enemies, room.combat_state)
        console.print("\n[bold]⚔️ 借机攻击！[/bold]")
        for fb in oa_feedback:
            console.print(fb)
        if player.hp <= 0:
            console.print("\n[bold red]你被击败了...游戏结束。[/bold red]")
            return

    target_room_id = world_model.get_exit(player.current_room, direction)
    if not target_room_id:
        console.print(f"[yellow]那个方向没有出口。[/yellow]")
        return

    target_room = world_model.get_room(target_room_id)
    if not target_room:
        console.print(f"[red]错误：目标房间不存在。[/red]")
        return

    player.current_room = target_room_id
    console.print(f"\n你向{direction}走去...")
    # Auto-look on entering new room
    handle_look(console, player, [], world_model)

    # Check for ending conditions in the new room
    if target_room.endings:
        for ending in target_room.endings:
            condition = ending.get("condition", "")
            if condition.startswith("flag:"):
                flag_name = condition[5:]
                player.flags[flag_name] = True
                console.print(f"\n[bold green]{ending['text']}[/bold green]")

    # Also check top-level scenario endings
    scenario_endings = world_model.scenario.get("endings", [])
    for ending in scenario_endings:
        condition = ending.get("condition", "")
        if condition.startswith("flag:"):
            flag_name = condition[5:]
            if player.flags.get(flag_name):
                console.print(f"\n[bold green]{ending['text']}[/bold green]")


def handle_attack(console, player, args, world_model):
    """攻击敌人。Per COMB-01, COMB-02, COMB-03, COMB-05。"""
    if world_model is None:
        console.print("[red]错误：没有加载场景。[/red]")
        return
    room = world_model.get_room(player.current_room)
    if not room:
        console.print("[red]错误：找不到当前房间。[/red]")
        return

    # Check if enemies in room
    living_enemies = [e for e in room.enemies if room.combat_state.get(e["id"], {}).get("hp", e.get("hp", 0)) > 0]
    if not living_enemies:
        console.print("[yellow]这个房间没有敌人。[/yellow]")
        return

    # Initialize combat state for room enemies if not already done
    for enemy in room.enemies:
        if enemy["id"] not in room.combat_state:
            room.combat_state[enemy["id"]] = {"hp": enemy["hp"], "max_hp": enemy["hp"]}

    # Target selection (auto-target if only one enemy)
    if len(living_enemies) == 1:
        target = living_enemies[0]
    else:
        console.print("\n选择目标:")
        for i, e in enumerate(living_enemies, 1):
            hp_info = room.combat_state.get(e["id"], {})
            console.print(f"  {i}. {e['name']} (HP: {hp_info.get('hp', e['hp'])}/{hp_info.get('max_hp', e['hp'])})")
        choice = input("选择目标编号: ").strip()
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(living_enemies):
                target = living_enemies[idx]
            else:
                console.print("[red]无效选择。[/red]")
                return
        except ValueError:
            console.print("[red]无效选择。[/red]")
            return

    # Load monster DB for stats lookup
    monsters_path = Path(__file__).parent / "data" / "monsters.json"
    with open(monsters_path, "r", encoding="utf-8") as f:
        monster_db = json.load(f)

    # D-05: Initialize combat with initiative rolls
    from engine.combat import CombatSystem, Combatant
    combat_sys = CombatSystem()

    # Build enemy list for start_combat (only living enemies)
    living_enemy_data = [
        e for e in room.enemies
        if room.combat_state.get(e["id"], {}).get("hp", e.get("hp", 0)) > 0
    ]
    combat_state = combat_sys.start_combat(player, living_enemy_data, monster_db)

    # Display initiative order (D-05)
    console.print("\n[bold]⚔️ 先攻掷骰[/bold]")
    for c in combat_state.combatants:
        console.print(f"  {c.name}: 先攻 {c.initiative}")

    # Find target combatant by id
    target_combatant = next(
        (c for c in combat_state.combatants if c.id == target["id"]), None
    )
    if not target_combatant:
        console.print("[red]错误：找不到目标。[/red]")
        return

    # --- Player Attack ---
    feedback, killed = combat_sys.execute_player_attack(player, target_combatant.id)
    console.print(f"\n[bold]⚔️ 你的回合[/bold]")
    console.print(feedback)
    room.combat_state[target["id"]]["hp"] = target_combatant.hp

    if killed:
        # Loot resolution (D-08: show after combat)
        _process_loot(console, player, target, monster_db, room)
        room.enemies = [e for e in room.enemies if e["id"] != target["id"]]
        del room.combat_state[target["id"]]
        # Check if more enemies
        remaining = [e for e in room.enemies if room.combat_state.get(e["id"], {}).get("hp", 0) > 0]
        if not remaining:
            console.print("\n[bold green]战斗结束！[/bold green]")
        return

    # --- Enemy Turns (COMB-04) ---
    console.print(f"\n[bold]👹 敌人回合[/bold]")
    enemy_feedback = combat_sys.execute_enemy_turns(player)
    for fb in enemy_feedback:
        console.print(fb)

    # Display combat status (COMB-07)
    from engine.formatter import display_combat_status
    display_combat_status(console, player, room.enemies, room.combat_state)

    # Check player death
    if player.hp <= 0:
        console.print("\n[bold red]你被击败了...游戏结束。[/bold red]")
        # Don't actually end game here — let game_loop handle it


def _process_loot(console, player, enemy, monster_db, room):
    """处理敌人死亡掉落。Per COMB-06, D-14, D-15, D-08。"""
    from engine.rules_engine import resolve_loot
    items_data = load_items()

    # Find monster data by matching name
    monster_data = None
    for mkey, mval in monster_db.items():
        if mval.get("name") == enemy["name"] or mkey in enemy["id"]:
            monster_data = mval
            break

    if not monster_data:
        return

    gold, item_ids = resolve_loot(monster_data)
    if gold > 0:
        player.gold += gold
        console.print(f"  💰 获得 {gold} 金币！")
    for item_id in item_ids:
        if item_id in items_data:
            item = dict(items_data[item_id])
            item["id"] = item_id
            player.inventory.insert(0, item)  # D-11: auto-prioritize
            console.print(f"  🎁 获得: {item['name']}")


def handle_use(console, player, args, world_model):
    """使用物品。Per D-12: 战斗中可用药水。"""
    if not args:
        console.print("[yellow]用法: use <物品名>[/yellow]")
        return

    item_name = " ".join(args)

    # Find matching item in inventory
    target_item = None
    target_idx = -1
    for i, item in enumerate(player.inventory):
        if item_name in item.get("name", "") or item_name in item.get("id", ""):
            target_item = item
            target_idx = i
            break

    if not target_item:
        console.print(f"[yellow]背包中没有「{item_name}」。[/yellow]")
        return

    # Handle potions
    if target_item.get("type") == "potion":
        effect = target_item.get("effect", "")
        if "heal" in effect:
            # Parse "heal 2d4+2"
            dice_expr = effect.replace("heal ", "")
            heal_amount, breakdown = roll_dice(dice_expr)
            player.hp = min(player.hp + heal_amount, player.max_hp)
            console.print(f"[green]你喝下了{target_item['name']}！[/green]")
            console.print(f"  恢复: {breakdown} → HP: {player.hp}/{player.max_hp}")
            player.inventory.pop(target_idx)
        else:
            console.print(f"[yellow]这个药水的效果暂时无法使用。[/yellow]")
    else:
        console.print(f"[yellow]你不知道怎么使用{target_item['name']}。[/yellow]")


def handle_rest(console, player, args, world_model):
    """休息恢复（桩函数）。Per D-12。"""
    console.print("[yellow]休息功能尚未实现，敬请期待。[/yellow]")


def handle_save(console, player, args, world_model):
    """保存游戏。Per SAVE-01, SAVE-02, SAVE-04, SAVE-05, D-01, D-03, D-04。"""
    from engine.save_manager import save_game, list_saves

    # 列出当前存档
    saves = list_saves()
    console.print("\n[bold]=== 存档位 ===[/bold]")
    for i, s in enumerate(saves, 1):
        if s:
            console.print(f"  {i}. {s.get('player_name', '?')} - {s.get('class_name', '?')} Lv{s.get('level', '?')} - {s.get('scenario_title', '?')} - {s.get('current_room_name', '?')} - {s.get('timestamp', '?')[:16]}")
        else:
            console.print(f"  {i}. 空存档位")

    # 选择存档位
    while True:
        choice = input("选择存档位 (1-5, 0 取消): ").strip()
        if choice == "0":
            return
        if choice in ("1", "2", "3", "4", "5"):
            slot = int(choice)
            break
        console.print("[red]请输入 1-5 的数字。[/red]")

    # 确认覆盖 (D-03)
    if saves[slot - 1] is not None:
        confirm = input(f"存档位 {slot} 已有数据，确定覆盖？(y/n): ").strip().lower()
        if confirm != "y":
            console.print("[yellow]已取消。[/yellow]")
            return

    # 保存
    scenario_data = world_model.scenario if world_model else {}
    save_game(player, scenario_data, slot)
    console.print(f"[green]已保存到存档{slot}[/green]")  # D-04: brief confirmation


# --- 命令注册表 ---

COMMANDS = {
    "status": handle_status, "状态": handle_status, "属性": handle_status,
    "inventory": handle_inventory, "背包": handle_inventory, "物品": handle_inventory,
    "look": handle_look, "查看": handle_look, "看": handle_look, "观察": handle_look,
    "explore": handle_explore, "探索": handle_explore, "搜索": handle_explore, "调查": handle_explore,
    "move": handle_move, "移动": handle_move, "走": handle_move, "去": handle_move,
    "attack": handle_attack, "攻击": handle_attack, "打": handle_attack,
    "use": handle_use, "使用": handle_use, "用": handle_use,
    "rest": handle_rest, "休息": handle_rest, "休整": handle_rest,
    "save": handle_save, "保存": handle_save, "存档": handle_save,
    "roll": handle_roll, "掷骰": handle_roll,
    "check": handle_check, "检定": handle_check,
    "help": handle_help, "帮助": handle_help, "指令": handle_help,
    "quit": handle_quit, "退出": handle_quit, "结束": handle_quit,
}


def game_loop(console, player, world_model=None):
    """游戏主循环 - 输入-解析-执行-渲染。Per CORE-03。"""
    console.print(f"\n欢迎, {player.name}！输入 'help' 查看可用命令。")

    # Auto-look on game start if world_model loaded
    if world_model:
        handle_look(console, player, [], world_model)

    while True:
        try:
            raw = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n再见！")
            break

        if not raw:
            continue

        # Use command parser for synonym resolution
        verb, args = parse_command(raw)

        # Handle suggest (fuzzy match)
        if verb == "suggest":
            original, suggestion = args[0], args[1]
            console.print(f"[yellow]未知命令: {original}。你是不是想输入「{suggestion}」？[/yellow]")
            continue

        # Handle unknown
        if verb == "unknown":
            console.print(f"[red]未知命令: {args[0] if args else ''}。输入 'help' 查看可用命令。[/red]")
            continue

        handler = COMMANDS.get(verb)
        if handler is None:
            console.print(f"[red]未知命令: {verb}。输入 'help' 查看可用命令。[/red]")
            continue

        # New handlers take world_model parameter
        if handler in (handle_look, handle_explore, handle_move, handle_attack, handle_use, handle_rest, handle_save):
            result = handler(console, player, args, world_model)
        else:
            result = handler(console, player, args)

        if result == "quit":
            break


def main():
    """主函数。"""
    console = Console()
    scenarios_dir = Path(__file__).parent / "scenarios"

    while True:
        display_menu(console)
        choice = input(PROMPT_CHOICE).strip()

        if choice == "1":
            # New game with scenario selection
            scenario = select_scenario(console, scenarios_dir)
            if scenario is None:
                continue
            player = create_character(console)
            if player:
                world_model = WorldModel(scenario)
                player.current_room = scenario["starting_room"]
                console.print(f"\n[bold]{scenario['title']}[/bold]")
                console.print(scenario["intro"])
                game_loop(console, player, world_model)
        elif choice == "2":
            # Load game (D-01: main menu only)
            from engine.save_manager import load_game, list_saves

            saves = list_saves()
            console.print("\n[bold]=== 读取存档 ===[/bold]")
            has_saves = False
            for i, s in enumerate(saves, 1):
                if s:
                    has_saves = True
                    console.print(f"  {i}. {s.get('player_name', '?')} - {s.get('class_name', '?')} Lv{s.get('level', '?')} - {s.get('scenario_title', '?')} - {s.get('current_room_name', '?')} - {s.get('timestamp', '?')[:16]}")
                else:
                    console.print(f"  {i}. 空存档位")
            console.print("  0. 返回主菜单")

            if not has_saves:
                console.print("[yellow]没有可用的存档。[/yellow]")
                continue

            while True:
                choice_slot = input("选择存档位 (1-5, 0 返回): ").strip()
                if choice_slot == "0":
                    break
                if choice_slot in ("1", "2", "3", "4", "5"):
                    slot = int(choice_slot)
                    if saves[slot - 1] is None:
                        console.print("[yellow]该存档位为空。[/yellow]")
                        continue
                    # Load game
                    player, scenario = load_game(slot, scenarios_dir)
                    if player and scenario:
                        world_model = WorldModel(scenario)
                        console.print(f"\n[bold]{scenario['title']}[/bold]")
                        console.print(f"[green]已读取存档{slot}[/green]")
                        game_loop(console, player, world_model)
                    else:
                        console.print("[red]读取存档失败。[/red]")
                    break
                else:
                    console.print("[red]请输入 1-5 的数字。[/red]")
        elif choice == "3":
            # Random adventure
            scenarios = load_all_scenarios(scenarios_dir)
            if not scenarios:
                console.print("[red]没有可用的场景文件。[/red]")
                continue
            scenario = random.choice(scenarios)
            player = create_character(console)
            if player:
                world_model = WorldModel(scenario)
                player.current_room = scenario["starting_room"]
                console.print(f"\n[bold]随机冒险: {scenario['title']}[/bold]")
                console.print(scenario["intro"])
                game_loop(console, player, world_model)
        elif choice == "4":
            console.print(MSG_GOODBYE)
            break
        else:
            console.print(MSG_INVALID_CHOICE)


if __name__ == "__main__":
    main()
