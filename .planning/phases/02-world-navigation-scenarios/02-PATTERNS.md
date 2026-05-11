# Phase 2: World, Navigation & Scenarios - Pattern Map

**Mapped:** 2026-05-11
**Files analyzed:** 18 (10 new, 1 modified, 4 new tests, 3 new scenarios)
**Analogs found:** 14 / 18

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `engine/scenario_loader.py` | service | file-I/O | `main.py:load_classes()` | role-match |
| `engine/world_model.py` | model | CRUD | `engine/state_manager.py` | exact |
| `engine/command_parser.py` | utility | transform | `main.py:COMMANDS` dict | role-match |
| `scenarios/blackstone_dungeon.yaml` | config | data | none | no-analog |
| `scenarios/misty_forest.yaml` | config | data | none | no-analog |
| `scenarios/wizard_tower.yaml` | config | data | none | no-analog |
| `data/monsters.json` | config | data | `data/classes.json` | exact |
| `data/items.json` | config | data | `data/classes.json` | exact |
| `data/spells.json` | config | data | `data/classes.json` | exact |
| `data/random_tables.json` | config | data | `data/classes.json` | exact |
| `main.py` (modified) | controller | request-response | self (existing) | exact |
| `data/classes.json` (modified) | config | data | self (existing) | exact |
| `tests/test_scenario_loader.py` | test | CRUD | `tests/test_rules_engine.py` | exact |
| `tests/test_world_model.py` | test | CRUD | `tests/test_state_manager.py` | exact |
| `tests/test_command_parser.py` | test | transform | `tests/test_rules_engine.py` | exact |
| `tests/test_data_files.py` | test | CRUD | `tests/test_state_manager.py` | exact |

## Pattern Assignments

### `engine/scenario_loader.py` (service, file-I/O)

**Analog:** `main.py:load_classes()` (lines 33-37) for file loading pattern; `engine/rules_engine.py` for module docstring pattern

**Module docstring pattern** (from `engine/rules_engine.py` line 1):
```python
"""场景加载器 - YAML 场景文件加载与验证。"""
```

**Imports pattern** (combine existing patterns):
```python
import yaml
import logging
from pathlib import Path

logger = logging.getLogger(__name__)
```

**File loading core pattern** (from `main.py` lines 33-37, adapted):
```python
def load_classes() -> dict:
    """加载职业数据。"""
    classes_path = Path(__file__).parent / "data" / "classes.json"
    with open(classes_path, "r", encoding="utf-8") as f:
        return json.load(f)
```

**YAML loading adaptation** (per PITFALLS.md — use `utf-8-sig`):
```python
def load_scenario(filepath: Path) -> dict:
    """加载并验证 YAML 场景文件。"""
    with open(filepath, "r", encoding="utf-8-sig") as f:
        data = yaml.safe_load(f)
    # validate required fields...
    return data
```

**Validation pattern** (from WRLD-07 — log warnings, don't crash):
```python
room_ids = {room["id"] for room in data["rooms"]}
for room in data["rooms"]:
    for direction, target_id in room.get("exits", {}).items():
        if target_id not in room_ids:
            logger.warning(
                f"场景 '{data['id']}': 房间 '{room['id']}' 的出口 "
                f"'{direction}' 指向不存在的房间 '{target_id}'"
            )
```

**Directory scanning pattern** (new — follows pathlib conventions):
```python
def load_all_scenarios(scenarios_dir: Path) -> list[dict]:
    """加载目录下所有场景文件。"""
    scenarios = []
    for filepath in scenarios_dir.glob("*.yaml"):
        try:
            scenario = load_scenario(filepath)
            scenarios.append(scenario)
        except Exception as e:
            logger.error(f"加载场景失败 {filepath}: {e}")
    return scenarios
```

**Error handling pattern** (from `main.py` lines 120-124 — try/except with user-facing message):
```python
try:
    total, breakdown = roll_dice(expression)
    console.print(f"[bold cyan]{breakdown}[/bold cyan]")
except ValueError:
    console.print(f"[red]无效的骰子表达式: {expression}[/red]")
```

---

### `engine/world_model.py` (model, CRUD)

**Analog:** `engine/state_manager.py` — dataclass model with typed fields

**Module docstring pattern** (from `engine/state_manager.py` line 1):
```python
"""世界模型 - 房间图与导航。"""
```

**Imports pattern** (from `engine/state_manager.py` lines 1-4):
```python
from dataclasses import dataclass, field
from typing import Any
```

**Dataclass pattern** (from `engine/state_manager.py` lines 9-23):
```python
@dataclass
class PlayerState:
    name: str = ""
    class_name: str = ""
    level: int = 3
    hp: int = 0
    max_hp: int = 0
    abilities: dict[str, int] = field(default_factory=lambda: {
        "strength": 10, "dexterity": 10, "constitution": 10,
        "intelligence": 10, "wisdom": 10, "charisma": 10
    })
    inventory: list[dict] = field(default_factory=list)
    gold: int = 0
    current_room: str = ""
    flags: dict[str, Any] = field(default_factory=dict)
```

**Room model implementation** (follows same dataclass pattern):
```python
@dataclass
class Room:
    id: str
    name: str
    description: str
    exits: dict[str, str]  # direction -> room_id
    objects: list[dict] = field(default_factory=list)
    enemies: list[dict] = field(default_factory=list)
    checks: list[dict] = field(default_factory=list)
    endings: list[dict] = field(default_factory=list)
```

**WorldModel class pattern** (new — follows state_manager's method style):
```python
class WorldModel:
    def __init__(self, scenario_data: dict):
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
```

---

### `engine/command_parser.py` (utility, transform)

**Analog:** `main.py:COMMANDS` dict (lines 166-179) for synonym mapping; `rules_engine.py` for pure function pattern

**Module docstring pattern**:
```python
"""命令解析器 - 同义词解析、方向提取、模糊匹配。"""
```

**Imports pattern**:
```python
import difflib
```

**Synonym dict pattern** (from `main.py:COMMANDS` lines 166-179, expanded):
```python
COMMANDS = {
    "status": handle_status,
    "状态": handle_status,
    "inventory": handle_inventory,
    "背包": handle_inventory,
    "roll": handle_roll,
    "掷骰": handle_roll,
    "check": handle_check,
    "检定": handle_check,
    "help": handle_help,
    "帮助": handle_help,
    "quit": handle_quit,
    "退出": handle_quit,
}
```

**Expanded synonym mapping** (per D-09, D-10):
```python
SYNONYMS = {
    "查看": "look", "看": "look", "观察": "look",
    "探索": "explore", "搜索": "explore", "调查": "explore",
    "移动": "move", "走": "move", "去": "move",
    "攻击": "attack", "打": "attack",
    "使用": "use", "用": "use",
    "休息": "rest", "休整": "rest",
    "状态": "status", "属性": "status",
    "背包": "inventory", "物品": "inventory",
    "帮助": "help", "指令": "help",
    "保存": "save", "存档": "save",
    "退出": "quit", "结束": "quit",
    "掷骰": "roll", "检定": "check",
    # English
    "look": "look", "l": "look", "examine": "look",
    "explore": "explore", "search": "explore",
    "move": "move", "go": "move", "walk": "move",
    "north": "move", "south": "move", "east": "move", "west": "move",
    "n": "move", "s": "move", "e": "move", "w": "move",
    "attack": "attack", "fight": "attack", "hit": "attack",
    "use": "use", "rest": "rest", "sleep": "rest",
    "status": "status", "stats": "status",
    "inventory": "inventory", "inv": "inventory", "i": "inventory",
    "help": "help", "?": "help",
    "save": "save", "quit": "quit", "exit": "quit", "q": "quit",
}
```

**Direction mapping pattern** (per D-10):
```python
DIRECTIONS = {
    "北": "north", "north": "north", "北边": "north", "北方": "north",
    "南": "south", "south": "south", "南边": "south", "南方": "south",
    "东": "east", "east": "east", "东边": "east", "东方": "east",
    "西": "west", "west": "west", "西边": "west", "西方": "west",
    "n": "north", "s": "south", "e": "east", "w": "west",
}
```

**Pure function pattern** (from `rules_engine.py` — no side effects, return tuples):
```python
def parse_command(raw_input: str) -> tuple[str, list[str]]:
    """解析原始输入为 (规范动词, 参数列表)。"""
    text = raw_input.strip().lower()
    parts = text.split()
    # ... synonym resolution logic ...
    return verb, parts[1:]
```

**Fuzzy match pattern** (per D-11):
```python
if verb is None:
    all_verbs = set(SYNONYMS.keys())
    suggestions = difflib.get_close_matches(parts[0], all_verbs, n=1, cutoff=0.6)
    if suggestions:
        return "suggest", [parts[0], suggestions[0]]
    return "unknown", parts
```

---

### `main.py` (modified — controller, request-response)

**Analog:** self (existing file — extend existing patterns)

**Command handler pattern** (from `main.py` lines 104-111 — new handlers follow same signature):
```python
def handle_status(console, player, args):
    """显示角色状态。"""
    display_character_sheet(console, player)

def handle_inventory(console, player, args):
    """显示背包。"""
    display_inventory(console, player)
```

**New command handlers to add** (follow same `handler(console, player, args)` signature):
```python
def handle_look(console, player, args):
    """查看当前房间。"""
    # ... uses world_model.get_room(player.current_room) ...

def handle_explore(console, player, args):
    """探索当前房间以发现隐藏内容。"""
    # ... uses ability_check() from rules_engine.py ...

def handle_move(console, player, args):
    """移动到指定方向的房间。"""
    # ... updates player.current_room ...

def handle_attack(console, player, args):
    """攻击敌人（桩函数）。"""
    console.print("[yellow]攻击功能尚未实现，敬请期待。[/yellow]")

def handle_use(console, player, args):
    """使用物品（桩函数）。"""
    console.print("[yellow]使用功能尚未实现，敬请期待。[/yellow]")

def handle_rest(console, player, args):
    """休息恢复（桩函数）。"""
    console.print("[yellow]休息功能尚未实现，敬请期待。[/yellow]")
```

**Command registry expansion** (from `main.py` lines 166-179, add new entries):
```python
COMMANDS = {
    # existing entries...
    "look": handle_look, "查看": handle_look, "看": handle_look,
    "explore": handle_explore, "探索": handle_explore,
    "move": handle_move, "移动": handle_move,
    "attack": handle_attack, "攻击": handle_attack,
    "use": handle_use, "使用": handle_use,
    "rest": handle_rest, "休息": handle_rest,
    "save": handle_save, "保存": handle_save,
}
```

**Scenario selection menu pattern** (from `main.py` lines 214-230, adapted):
```python
# In main(), replace options 1 and 3:
if choice == "1":
    # Show scenario selection
    scenarios = load_all_scenarios(scenarios_dir)
    for i, sc in enumerate(scenarios, 1):
        console.print(f"{i}. {sc['title']} - {sc['intro'][:50]}...")
    # ... handle selection, then create_character + game_loop with world_model
elif choice == "3":
    # Random adventure
    import random
    scenario = random.choice(scenarios)
    # ... start with random scenario
```

**Game loop integration** (from `main.py` lines 182-208, needs world_model parameter):
```python
def game_loop(console, player, world_model=None):
    """游戏主循环。"""
    # ... existing loop, but handler signature changes to:
    # handler(console, player, args, world_model)
```

**Help command update** (from `main.py` lines 147-155, add new commands):
```python
def handle_help(console, player, args):
    """显示帮助。"""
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
```

---

### `data/*.json` files (config, data)

**Analog:** `data/classes.json` — JSON data file with Chinese + English names

**JSON structure pattern** (from `data/classes.json` lines 1-26):
```json
{
  "fighter": {
    "name": "战士",
    "name_en": "Fighter",
    "description": "精通各种武器和护甲的战斗专家。",
    "hit_die": 10,
    "key_abilities": ["strength", "constitution"],
    "proficiency_bonus": 2
  }
}
```

**Monsters JSON pattern** (per DATA-01):
```json
{
  "skeleton": {
    "name": "骷髅",
    "name_en": "Skeleton",
    "size": "中型",
    "type": "不死生物",
    "ac": 13,
    "hp": 13,
    "speed": "30尺",
    "abilities": {"strength": 10, "dexterity": 14, "constitution": 15, "intelligence": 6, "wisdom": 8, "charisma": 5},
    "attack_bonus": 4,
    "damage": "1d6+2",
    "cr": "1/4",
    "description": "一副被黑暗魔法驱动的骨架。"
  }
}
```

**Items JSON pattern** (per DATA-02):
```json
{
  "longsword": {
    "name": "长剑",
    "name_en": "Longsword",
    "type": "weapon",
    "damage": "1d8",
    "properties": ["versatile"],
    "weight": 3,
    "cost": "15 gp",
    "description": "一把标准的长剑。"
  }
}
```

**Spells JSON pattern** (per DATA-04):
```json
{
  "fire_bolt": {
    "name": "火焰箭",
    "name_en": "Fire Bolt",
    "level": 0,
    "school": "塑能",
    "casting_time": "1动作",
    "range": "120尺",
    "duration": "立即",
    "damage": "1d10",
    "description": "你向目标射出一支火焰。"
  }
}
```

**Random tables JSON pattern** (per DATA-16):
```json
{
  "encounter_tables": {
    "blackstone_dungeon": [
      {"weight": 40, "result": "骷髅 x2"},
      {"weight": 30, "result": "巨型蜘蛛 x1"},
      {"weight": 30, "result": "无事发生"}
    ]
  },
  "loot_tables": {
    "cr_0_1": [
      {"weight": 60, "result": "1d6 金币"},
      {"weight": 30, "result": "治疗药水 x1"},
      {"weight": 10, "result": "无"}
    ]
  }
}
```

**Mage class update** (per D-15 — add spells list):
```json
{
  "mage": {
    "name": "法师",
    "name_en": "Mage",
    "description": "掌握奥术力量的施法者，擅长法术攻击。",
    "hit_die": 6,
    "key_abilities": ["intelligence"],
    "proficiency_bonus": 2,
    "spells": ["fire_bolt", "mage_hand", "magic_missile", "shield", "burning_hands", "detect_magic", "sleep", "thunderwave"]
  }
}
```

---

### `tests/test_scenario_loader.py` (test, file-I/O)

**Analog:** `tests/test_rules_engine.py` — pytest test structure

**Module docstring pattern** (from `tests/test_rules_engine.py` line 1):
```python
"""场景加载器单元测试。"""
```

**Imports pattern** (from `tests/test_rules_engine.py` lines 1-6):
```python
import pytest
from pathlib import Path
from engine.scenario_loader import load_scenario, load_all_scenarios
```

**Test function pattern** (from `tests/test_rules_engine.py` lines 36-41):
```python
def test_roll_d20_range():
    """DICE-01: roll_d20 返回 1-20。"""
    for _ in range(100):
        result, breakdown = roll_d20()
        assert 1 <= result <= 20
        assert "[d20:" in breakdown
```

**Scenario loader tests** (follow same pattern):
```python
def test_load_utf8sig(tmp_path):
    """WRLD-01: YAML 使用 utf-8-sig 编码加载。"""
    yaml_content = "id: test\ntitle: 测试\nintro: 你好\nstarting_room: r1\nrooms:\n  - id: r1\n    name: 房间1\n    description: 描述\n    exits: {}\n"
    filepath = tmp_path / "test.yaml"
    filepath.write_text(yaml_content, encoding="utf-8-sig")
    data = load_scenario(filepath)
    assert data["id"] == "test"
    assert data["title"] == "测试"

def test_scenario_fields():
    """WRLD-02: 场景包含所有必需字段。"""
    # ... load and assert required fields present ...

def test_exit_validation(caplog):
    """WRLD-07: 加载时验证出口目标。"""
    # ... load scenario with broken exit, assert warning logged ...

def test_blackstone_loads():
    """SCEN-01: 黑石地牢场景可加载。"""
    # ... load actual scenario file ...
```

---

### `tests/test_world_model.py` (test, CRUD)

**Analog:** `tests/test_state_manager.py` — dataclass testing pattern

**Imports pattern** (from `tests/test_state_manager.py` lines 1-3):
```python
from engine.world_model import WorldModel, Room
from engine.state_manager import PlayerState
```

**Dataclass field test pattern** (from `tests/test_state_manager.py` lines 6-18):
```python
def test_player_state_fields():
    """PlayerState 拥有所有必需字段。"""
    p = PlayerState()
    assert hasattr(p, "name")
    assert hasattr(p, "class_name")
```

**World model tests**:
```python
def test_room_fields():
    """WRLD-03: Room 拥有所有必需字段。"""
    r = Room(id="test", name="测试", description="描述", exits={})
    assert r.id == "test"
    assert r.name == "测试"
    assert r.exits == {}

def test_move():
    """WRLD-04: 玩家通过方向在房间间移动。"""
    scenario = {"rooms": [
        {"id": "a", "name": "A", "description": "", "exits": {"north": "b"}},
        {"id": "b", "name": "B", "description": "", "exits": {"south": "a"}},
    ]}
    wm = WorldModel(scenario)
    assert wm.get_exit("a", "north") == "b"
    assert wm.get_exit("b", "south") == "a"
    assert wm.get_exit("a", "south") is None

def test_look():
    """WRLD-05: look 显示可见内容。"""
    # ... test with hidden and visible objects ...

def test_explore():
    """WRLD-06: explore 触发属性检定。"""
    # ... test with ability check in room ...
```

---

### `tests/test_command_parser.py` (test, transform)

**Analog:** `tests/test_rules_engine.py` — pure function testing

**Imports pattern**:
```python
from engine.command_parser import parse_command, SYNONYMS, DIRECTIONS
```

**Command parser tests**:
```python
def test_chinese_synonyms():
    """CMD-01: 中文动词映射。"""
    verb, args = parse_command("查看")
    assert verb == "look"
    verb, args = parse_command("探索")
    assert verb == "explore"

def test_directions():
    """CMD-03: 方向同义词。"""
    verb, args = parse_command("北")
    assert verb == "move"
    assert args == ["north"]
    verb, args = parse_command("go north")
    assert verb == "move"
    assert args == ["north"]
    verb, args = parse_command("去北边")
    assert verb == "move"
    assert args == ["north"]

def test_unknown_command():
    """CMD-04: 未知命令给出建议。"""
    verb, args = parse_command("看看")
    assert verb in ("suggest", "unknown")
```

---

### `tests/test_data_files.py` (test, CRUD)

**Analog:** `tests/test_state_manager.py` — data loading tests

**Data file tests**:
```python
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"

def test_monsters():
    """DATA-01: monsters.json 包含怪物数据。"""
    with open(DATA_DIR / "monsters.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) >= 5
    for key, monster in data.items():
        assert "name" in monster
        assert "ac" in monster
        assert "hp" in monster

def test_items():
    """DATA-02: items.json 包含物品数据。"""
    with open(DATA_DIR / "items.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) >= 10
    for key, item in data.items():
        assert "name" in item
        assert "type" in item

def test_spells():
    """DATA-04: spells.json 包含法术数据。"""
    with open(DATA_DIR / "spells.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) >= 6
    for key, spell in data.items():
        assert "name" in spell
        assert "level" in spell
```

---

## Shared Patterns

### Chinese Display
**Source:** `engine/formatter.py` (lines 1-10)
**Apply to:** All files with Chinese output
```python
ABILITY_NAMES_CN = {
    "strength": "力量", "dexterity": "敏捷", "constitution": "体质",
    "intelligence": "智力", "wisdom": "感知", "charisma": "魅力"
}
```

### Rich Console Output
**Source:** `main.py` (lines 6, 25-30) and `engine/formatter.py` (lines 13-26)
**Apply to:** All command handlers, display functions
```python
from rich.console import Console

console.print(f"\n[bold]{TITLE}[/bold]")
console.print("[red]无效选择，请重新输入。[/red]")
console.print(f"[green]{player.hp}[/green]/{player.max_hp}")
```

### Dataclass Model Pattern
**Source:** `engine/state_manager.py` (lines 1-23)
**Apply to:** `engine/world_model.py`
```python
from dataclasses import dataclass, field
from typing import Any

@dataclass
class PlayerState:
    name: str = ""
    # ... typed fields with defaults ...
    flags: dict[str, Any] = field(default_factory=dict)
```

### File Loading Pattern
**Source:** `main.py` (lines 33-37)
**Apply to:** `engine/scenario_loader.py`, all data file loading
```python
from pathlib import Path

classes_path = Path(__file__).parent / "data" / "classes.json"
with open(classes_path, "r", encoding="utf-8") as f:
    return json.load(f)
```

### Test Pattern
**Source:** `tests/test_rules_engine.py` (lines 1-113)
**Apply to:** All new test files
```python
"""模块名单元测试。"""
import pytest
from engine.module import function

def test_function_behavior():
    """REQ-ID: 描述。"""
    result = function(input)
    assert result == expected
```

### Command Handler Signature
**Source:** `main.py` (lines 104-161)
**Apply to:** All new command handlers
```python
def handle_xxx(console, player, args):
    """命令描述。"""
    # ... implementation ...
    # return "quit" to exit, None to continue
```

### Stub Command Pattern
**Source:** `main.py` (lines 222-225 — MSG_NOT_IMPLEMENTED)
**Apply to:** handle_attack, handle_use, handle_rest
```python
MSG_NOT_IMPLEMENTED = "该功能尚未实现，敬请期待。"
console.print(MSG_NOT_IMPLEMENTED)
```

## No Analog Found

Files with no close match in the codebase (planner should use RESEARCH.md patterns instead):

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `scenarios/blackstone_dungeon.yaml` | config | data | No YAML scenario files exist yet |
| `scenarios/misty_forest.yaml` | config | data | No YAML scenario files exist yet |
| `scenarios/wizard_tower.yaml` | config | data | No YAML scenario files exist yet |

For these files, use the YAML schema pattern from RESEARCH.md Pattern 1 (lines 179-285).

## Metadata

**Analog search scope:** `main.py`, `engine/`, `data/`, `tests/`
**Files scanned:** 9 (main.py, engine/rules_engine.py, engine/state_manager.py, engine/formatter.py, engine/__init__.py, data/classes.json, tests/test_rules_engine.py, tests/test_state_manager.py, tests/__init__.py)
**Pattern extraction date:** 2026-05-11
