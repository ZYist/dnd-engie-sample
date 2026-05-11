# Phase 2: World, Navigation & Scenarios - Research

**Researched:** 2026-05-11
**Domain:** YAML scenario loading, room navigation, command parser, D&D SRD game data
**Confidence:** HIGH

## Summary

Phase 2 delivers the world exploration system: YAML scenario loading, room model with exits/objects/enemies, compass-based navigation, look/explore commands, full command parser with Chinese synonyms, all game data files (monsters, items, spells, random tables), and 3 playable scenarios. This phase builds directly on Phase 1's established patterns: command registry dict, PlayerState dataclass (already has `current_room` and `flags`), Rich Console output, and the `ability_check()` function in rules_engine.py.

The architecture research (ARCHITECTURE.md) defines a world model with room graph, YAML-loaded nodes, and directed exits. The flat rooms list structure (D-02) with inline enemy/object definitions (D-01) keeps scenarios self-contained and author-friendly. The command parser extends the existing COMMANDS dict with new verbs and adds a synonym layer for Chinese input. All 6 data files (monsters, items, classes, spells, random tables) are populated with SRD 5.2.1 content from the Open5e API.

**Primary recommendation:** Build in 3 waves: (1) scenario loader + room model + world state, (2) command parser expansion + navigation + look/explore, (3) data files + scenario content + integration.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| YAML scenario loading | Engine / World Model | — | `world_model.py` loads and validates YAML files |
| Room graph navigation | Engine / World Model | — | Room lookup, exit resolution, movement |
| Command parsing | CLI / Parser | — | Synonym resolution, direction extraction |
| Look/explore commands | CLI / Commands | Engine / Rules | Display uses formatter, explore uses ability_check |
| Game data loading | Data / JSON | — | `data/*.json` loaded at startup |
| Scenario selection menu | CLI / Entry Point | — | `main.py` owns menu rendering |
| Room validation | Engine / World Model | — | Validate exit targets at load time |

## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** Inline definitions — enemies and objects defined directly in each room's YAML. Self-contained scenarios.
- **D-02:** Flat rooms list structure — `rooms: [{id: entrance, name: ..., description: ..., exits: {north: hallway}, objects: [...], enemies: [...], checks: [...]}]`.
- **D-03:** Flag-based ending condition triggers — `endings: [{condition: 'flag:escaped_dungeon', text: '...'}]`.
- **D-04:** Full scenario metadata — id, title, intro, level_range, estimated_minutes, starting_room, author, tags.
- **D-05:** `look` (查看) shows visible content only. `explore` (探索) triggers ability check for hidden content.
- **D-06:** Per-room ability specified in YAML for explore checks (e.g., Wisdom/Perception, Intelligence/Investigation).
- **D-07:** Generic "nothing found" message on explore failure.
- **D-08:** Unlimited explore retries — each attempt re-rolls.
- **D-09:** Curated synonym list — 2-3 synonyms per command.
- **D-10:** Accept multiple direction forms — `北`/`north`/`北边`/`go north`/`去北边`.
- **D-11:** Suggest closest match on unrecognized commands.
- **D-12:** Full command set for Phase 2 — add look, explore, move, attack, use, rest, save. Attack/use/rest are stubs.
- **D-13:** All 6 data files created in Phase 2 — monsters.json, items.json, classes.json (update), spells.json, random_tables.json.
- **D-14:** Scenario-sufficient scale — 5-8 monsters, 10-15 items, 6-8 spells, 3-4 random tables.
- **D-15:** Add spell list to Mage class in classes.json.
- **D-16:** Random tables include encounter tables (by scenario) and loot tables (by enemy CR).

### Claude's Discretion
- **Room exit validation:** Validate at load time that all exit targets exist. Log warnings for broken exits, don't crash.
- **Scenario selection menu:** Numbered list showing title + intro snippet. Simple, consistent with main menu style.
- **Hidden content visibility:** Hidden objects/details marked with a flag in YAML. After successful explore, they become visible in subsequent look commands.

### Deferred Ideas (OUT OF SCOPE)
None from discussion.

## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| WRLD-01 | Scenarios load from YAML files in scenarios/ directory with utf-8-sig encoding | PyYAML safe_load with encoding='utf-8-sig' — verified pattern from PITFALLS.md |
| WRLD-02 | Each scenario contains: id, title, intro, level_range, estimated_minutes, starting_room, rooms, exits, objects, enemies, checks, ending conditions | D-04 locked full metadata; flat rooms list (D-02) with inline definitions (D-01) |
| WRLD-03 | Rooms have: id, name, description, exits (N/S/E/W), objects, enemies, checks | Flat list structure from D-02; exits as dict mapping direction→room_id |
| WRLD-04 | Player can move between rooms via compass directions | Direction parser handles 北/north/北边/go north/去北边 (D-10); update PlayerState.current_room |
| WRLD-05 | Player can look at current room to see description, exits, objects, enemies | look command shows visible content only (D-05); uses Rich formatting |
| WRLD-06 | Player can explore current room to discover hidden details (requires ability check) | explore triggers ability_check() from rules_engine.py (D-06); per-room ability + DC in YAML |
| WRLD-07 | Exit validation at load time ensures all exits reference valid rooms | Claude's discretion: validate at load, log warnings, don't crash |
| CMD-01 | Command parser uses keyword matching with Chinese verb mapping | Existing COMMANDS dict pattern; add synonym layer (D-09) |
| CMD-02 | Supported commands: status, inventory, look, explore, move, attack, use, rest, help, save, quit | Extend COMMANDS dict; attack/use/rest are stubs (D-12) |
| CMD-03 | Parser handles synonyms (e.g., 北/north/北边 all map to move north) | Curated synonym list (D-09); direction forms (D-10) |
| CMD-04 | Parser provides clear error messages for unrecognized commands | Suggest closest match (D-11); "未知命令: X。你是不是想输入「Y」？" |
| CMD-05 | Help command lists all available commands with descriptions | Update handle_help() with new commands |
| SCEN-01 | "Blackstone Dungeon Escape" (黑石地牢逃脱) — combat and escape focused | Original scenario; 5-8 rooms, combat encounters, escape ending |
| SCEN-02 | "Misty Forest Missing Case" (雾林失踪案) — investigation and perception checks focused | Original scenario; investigation, Wisdom checks, hidden clues |
| SCEN-03 | "Abandoned Wizard Tower" (废弃法师塔) — traps and magic items focused | Original scenario; traps, Intelligence checks, magic items |
| SCEN-04 | Each scenario has multiple rooms, enemies, objects, ability checks, and ending conditions | D-01/D-02 structure supports all these elements |
| SCEN-05 | Random adventure option selects a random scenario | random.choice() from scenario list |
| DATA-01 | data/monsters.json contains SRD 5.2.1 monsters with stat blocks | Open5e API confirmed: wotc-srd document has 322 low-CR monsters |
| DATA-02 | data/items.json contains weapons, armor, potions, and misc items with properties | SRD 5.2.1 equipment tables |
| DATA-03 | data/classes.json contains Fighter, Ranger, Mage with hit dice, proficiencies, features | Update existing file; add spells list for Mage (D-15) |
| DATA-04 | data/spells.json contains SRD spells for Mage class | Open5e API confirmed: 319 spells level 0-3 in wotc-srd |
| DATA-05 | data/random_tables.json contains random encounter and loot tables | D-16: encounter tables by scenario, loot tables by CR |
| DATA-06 | All data files use SRD 5.2.1 content only (CC-BY 4.0 compliant) | Open5e API with document__slug=wotc-srd filter |

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python | >= 3.10 (installed: 3.11.0) | Runtime | Confirmed available |
| PyYAML | 6.0.3 | YAML scenario loading | De facto standard, safe_load, utf-8-sig support |
| Rich | 15.0.0 | Terminal output formatting | Drop-in print() replacement, Chinese text support |
| prompt-toolkit | 3.0.52 | Terminal input handling | Unicode double-width support, command history |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| pytest | 9.0.3 | Testing (installed) | All unit/integration tests |
| json (stdlib) | — | Data file loading | monsters.json, items.json, spells.json |
| dataclasses (stdlib) | — | State models | Room, Enemy, Object dataclasses |
| random (stdlib) | — | Random selection | random.choice() for scenario selection |
| re (stdlib) | — | Command parsing | Synonym matching, direction extraction |
| pathlib (stdlib) | — | File paths | Cross-platform path handling |
| difflib (stdlib) | — | Fuzzy matching | get_close_matches() for command suggestions |

**Installation:**
```bash
pip install PyYAML==6.0.3 rich==15.0.0 prompt-toolkit==3.0.52
```

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| PyYAML safe_load | strictyaml | Adds dependency; PyYAML with validation is sufficient |
| difflib.get_close_matches | python-Levenshtein | difflib is stdlib; Levenshtein adds C dependency |
| Inline YAML enemies | Separate monster refs | D-01 locked inline; simpler authoring |

## Architecture Patterns

### System Architecture (Phase 2 Scope)

```
main.py (entry + menu + scenario selection)
  |
  v
Scenario Loader (engine/scenario_loader.py)
  |  reads scenarios/*.yaml with utf-8-sig
  |  validates room graph connectivity
  |  returns Scenario dataclass
  v
World Model (engine/world_model.py)
  |  Room graph: dict[room_id, Room]
  |  Movement: move_player(direction) -> (success, narrative)
  |  Exploration: explore_room(player) -> (found, narrative)
  v
Command Parser (engine/command_parser.py)
  |  Synonym resolution: 北→north, 查看→look
  |  Direction extraction: "go north" → ("move", "north")
  |  Fuzzy match: "看看" → suggest "查看"
  v
Command Handlers (main.py COMMANDS dict)
  |  handle_look(), handle_explore(), handle_move(), etc.
  |  Stub handlers: handle_attack(), handle_use(), handle_rest()
  v
Data Files (data/*.json)
  |  monsters.json, items.json, spells.json, random_tables.json
  |  Loaded at startup, referenced by scenarios
```

### Recommended Project Structure
```
dnd_engie/
├── main.py                    # Entry point, main menu, game loop, commands
├── engine/
│   ├── __init__.py
│   ├── state_manager.py       # PlayerState (existing)
│   ├── rules_engine.py        # Dice system (existing)
│   ├── formatter.py           # Rich display (existing)
│   ├── world_model.py         # NEW: Room, Exit, WorldModel classes
│   ├── scenario_loader.py     # NEW: YAML loading + validation
│   └── command_parser.py      # NEW: Synonym resolution, direction parsing
├── data/
│   ├── classes.json           # UPDATE: Add spells list for Mage
│   ├── monsters.json          # NEW: SRD monster stat blocks
│   ├── items.json             # NEW: SRD weapons, armor, potions
│   ├── spells.json            # NEW: SRD spells (cantrips through 3rd level)
│   └── random_tables.json     # NEW: Encounter and loot tables
├── scenarios/
│   ├── blackstone_dungeon.yaml  # NEW: Combat/escape scenario
│   ├── misty_forest.yaml        # NEW: Investigation scenario
│   └── wizard_tower.yaml        # NEW: Traps/magic scenario
├── tests/
│   ├── test_rules_engine.py   # Existing
│   ├── test_state_manager.py  # Existing
│   ├── test_scenario_loader.py  # NEW: YAML loading, validation
│   ├── test_world_model.py      # NEW: Room navigation, exploration
│   └── test_command_parser.py   # NEW: Synonym resolution, direction parsing
└── requirements.txt
```

### Pattern 1: Scenario YAML Schema
**What:** Flat rooms list with inline enemies/objects/checks per D-01/D-02
**When to use:** All scenario files
**Example:**
```yaml
# Source: D-01, D-02, D-04 decisions
id: blackstone_dungeon
title: 黑石地牢逃脱
intro: |
  你醒来时发现自己身处一间黑暗的石室。
  远处传来铁链的叮当声和低沉的咆哮。
level_range: "3-5"
estimated_minutes: 30
starting_room: entrance
author: DND Engine Team
tags: [combat, escape, dungeon]

rooms:
  - id: entrance
    name: 地牢入口
    description: |
      潮湿的石室，墙壁上挂着生锈的铁链。
      北面有一扇半开的铁门，透出微弱的火光。
    exits:
      north: torchlit_hall
    objects:
      - id: rusty_key
        name: 生锈的钥匙
        description: 一把布满锈迹的铁钥匙，似乎能打开某扇门。
        hidden: false
    enemies: []
    checks: []

  - id: torchlit_hall
    name: 火把走廊
    description: |
      长廊两侧的火把发出摇曳的光芒。
      地面上散落着碎石和枯骨。
    exits:
      south: entrance
      north: guard_room
      east: storage
    objects:
      - id: old_map
        name: 古旧的地图
        description: 一张褪色的羊皮纸，上面画着地牢的布局。
        hidden: true
    enemies: []
    checks:
      - ability: wisdom
        dc: 13
        description: 检查走廊是否有隐藏的通道
        reveal_objects: [old_map]

  - id: guard_room
    name: 卫兵室
    description: |
      一间宽大的房间，中央有一张木桌。
      两个骷髅守卫正盯着入口的方向。
    exits:
      south: torchlit_hall
      north: exit_hall
    objects:
      - id: healing_potion
        name: 治疗药水
        description: 一瓶散发着淡淡光芒的红色药水。
        hidden: false
    enemies:
      - id: skeleton_1
        name: 骷髅守卫
        ac: 13
        hp: 13
        attack_bonus: 4
        damage: "1d6+2"
        description: 一副被黑暗魔法驱动的骨架。
      - id: skeleton_2
        name: 骷髅守卫
        ac: 13
        hp: 13
        attack_bonus: 4
        damage: "1d6+2"
        description: 另一副骨架，手中握着生锈的短剑。
    checks: []

  - id: exit_hall
    name: 出口大厅
    description: |
      阳光从天花板的裂缝中洒下。
      远处可以看到通往自由的阶梯。
    exits:
      south: guard_room
    objects: []
    enemies: []
    checks: []
    endings:
      - condition: "flag:reached_exit"
        text: |
          你终于逃出了黑石地牢！
          阳光刺眼，但自由的感觉无与伦比。
          === 恭喜通关！ ===

endings:
  - condition: "flag:reached_exit"
    text: |
      你成功逃离了黑石地牢！
      === 黑石地牢逃脱 - 通关！ ===
```

### Pattern 2: Room Dataclass
**What:** Room model with exits, objects, enemies, checks
**When to use:** world_model.py
**Example:**
```python
# Source: ARCHITECTURE.md World Model + D-01/D-02 decisions
from dataclasses import dataclass, field
from typing import Any

@dataclass
class RoomObject:
    id: str
    name: str
    description: str
    hidden: bool = False

@dataclass
class RoomEnemy:
    id: str
    name: str
    ac: int
    hp: int
    attack_bonus: int
    damage: str
    description: str = ""

@dataclass
class RoomCheck:
    ability: str      # "wisdom", "intelligence", etc.
    dc: int
    description: str
    reveal_objects: list[str] = field(default_factory=list)

@dataclass
class Room:
    id: str
    name: str
    description: str
    exits: dict[str, str]  # direction -> room_id
    objects: list[RoomObject] = field(default_factory=list)
    enemies: list[RoomEnemy] = field(default_factory=list)
    checks: list[RoomCheck] = field(default_factory=list)
    endings: list[dict] = field(default_factory=list)
```

### Pattern 3: Command Parser with Synonyms
**What:** Synonym resolution layer on top of existing COMMANDS dict
**When to use:** All command input
**Example:**
```python
# Source: D-09, D-10, D-11 decisions
import difflib

# Synonym mapping: user input -> canonical verb
SYNONYMS = {
    # Chinese synonyms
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
    "掷骰": "roll",
    "检定": "check",
    # English synonyms
    "look": "look", "l": "look", "examine": "look",
    "explore": "explore", "search": "explore",
    "move": "move", "go": "move", "walk": "move",
    "north": "move", "south": "move", "east": "move", "west": "move",
    "n": "move", "s": "move", "e": "move", "w": "move",
    "attack": "attack", "fight": "attack", "hit": "attack",
    "use": "use",
    "rest": "rest", "sleep": "rest",
    "status": "status", "stats": "status",
    "inventory": "inventory", "inv": "inventory", "i": "inventory",
    "help": "help", "?": "help",
    "save": "save",
    "quit": "quit", "exit": "quit", "q": "quit",
}

# Direction mapping: various forms -> canonical direction
DIRECTIONS = {
    "北": "north", "north": "north", "北边": "north", "北方": "north",
    "南": "south", "south": "south", "南边": "south", "南方": "south",
    "东": "east", "east": "east", "东边": "east", "东方": "east",
    "西": "west", "west": "west", "西边": "west", "西方": "west",
}

def parse_command(raw_input: str) -> tuple[str, list[str]]:
    """Parse raw input into (canonical_verb, args)."""
    text = raw_input.strip().lower()
    parts = text.split()
    
    # Try direct synonym match on first word
    verb = SYNONYMS.get(parts[0])
    
    # Try "go + direction" pattern
    if verb is None and len(parts) >= 2:
        if parts[0] in ("go", "去", "走", "移动"):
            direction = DIRECTIONS.get(parts[-1])
            if direction:
                return "move", [direction]
    
    # Try standalone direction (e.g., "north", "北")
    if verb is None:
        direction = DIRECTIONS.get(parts[0])
        if direction:
            return "move", [direction]
    
    # Fuzzy match on failure
    if verb is None:
        all_verbs = set(SYNONYMS.keys())
        suggestions = difflib.get_close_matches(parts[0], all_verbs, n=1, cutoff=0.6)
        if suggestions:
            return "suggest", [parts[0], suggestions[0]]
        return "unknown", parts
    
    return verb, parts[1:]
```

### Anti-Patterns to Avoid
- **Hardcoded room connections in Python:** All world data in YAML files. Engine is data-driven.
- **yaml.load() without Loader:** Always use yaml.safe_load(). [PITFALLS.md]
- **No exit validation:** Validate all exits at load time, log warnings for broken references.
- **Monolithic command handler:** Keep each command as a separate function in the COMMANDS registry.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| YAML parsing | Custom parser | PyYAML safe_load | Handles encoding, type coercion, error reporting |
| Fuzzy command matching | Levenshtein distance | difflib.get_close_matches | Stdlib, sufficient for small command set |
| Chinese text display | ANSI escape codes | Rich Console | Handles Windows terminals, Unicode, Chinese text |
| Room graph traversal | NetworkX or custom graph | dict lookup | Simple dict[room_id] is sufficient for 3 scenarios |
| Dice notation parsing | Complex custom parser | Existing roll_dice() in rules_engine.py | Already implemented in Phase 1 |
| Random number generation | Custom RNG | random.choice(), random.randint() | Stdlib, seeded for testing |

## Common Pitfalls

### Pitfall 1: PyYAML Type Coercion
**What goes wrong:** YAML `yes`/`no` become Python booleans silently. Room descriptions containing "yes" display as "True".
**Why it happens:** PyYAML safe_load still coerces ambiguous scalars.
**How to avoid:** Quote all string values in YAML; validate field types post-load.
**Warning signs:** "True" appearing in UI text instead of "yes".

### Pitfall 2: YAML Chinese Encoding (utf-8-sig)
**What goes wrong:** Chinese text in YAML files fails to load or displays garbled on Windows.
**Why it happens:** Windows editors save with BOM; PyYAML doesn't handle BOM.
**How to avoid:** Always open YAML with `encoding='utf-8-sig'`.
**Warning signs:** UnicodeDecodeError on load.

### Pitfall 3: Missing Exit Targets
**What goes wrong:** Room exit references a room_id that doesn't exist. Player moves to non-existent room, crash.
**Why it happens:** Typo in YAML, copy-paste error, room renamed but exit not updated.
**How to avoid:** Validate all exit targets at load time. Log warnings for broken exits.
**Warning signs:** KeyError when moving between rooms.

### Pitfall 4: Hidden Object State Not Tracked
**What goes wrong:** Player explores and finds hidden object, but next look command doesn't show it because `hidden: true` is still in YAML.
**Why it happens:** YAML is read-only; hidden state must be tracked in game state.
**How to avoid:** After successful explore, add revealed object IDs to `player.flags["revealed_objects"]`. Check this flag in look command.
**Warning signs:** Player explores same room repeatedly, always finds the same hidden item.

### Pitfall 5: Command Parser Direction Ambiguity
**What goes wrong:** Player types "north" and parser treats it as a verb instead of a direction for move.
**Why it happens:** Direction words are in the synonym table but also valid standalone commands.
**How to avoid:** Check for direction words first, before verb lookup. Standalone direction = implicit "move".
**Warning signs:** "未知命令: north" when player expects to move.

### Pitfall 6: Scenario File Paths Hardcoded
**What goes wrong:** Scenario paths are absolute. Fails on any other machine.
**Why it happens:** Hardcoded paths during development.
**How to avoid:** Use `pathlib.Path` with relative paths from project root.
**Warning signs:** Game fails on any machine other than developer's.

## Code Examples

### YAML Loading with utf-8-sig
```python
# Source: PyYAML documentation + PITFALLS.md
import yaml
from pathlib import Path

def load_scenario(filepath: Path) -> dict:
    """Load a scenario YAML file with proper encoding."""
    with open(filepath, "r", encoding="utf-8-sig") as f:
        data = yaml.safe_load(f)
    return data
```

### Scenario Loader with Validation
```python
# Source: D-01/D-02 decisions + WRLD-07 requirement
from pathlib import Path
import yaml
import logging

logger = logging.getLogger(__name__)

def load_scenario(filepath: Path) -> dict:
    """Load and validate a scenario YAML file."""
    with open(filepath, "r", encoding="utf-8-sig") as f:
        data = yaml.safe_load(f)
    
    # Validate required fields
    required = ["id", "title", "intro", "starting_room", "rooms"]
    for field in required:
        if field not in data:
            raise ValueError(f"Scenario missing required field: {field}")
    
    # Build room index for validation
    room_ids = {room["id"] for room in data["rooms"]}
    
    # Validate exit targets (WRLD-07)
    for room in data["rooms"]:
        for direction, target_id in room.get("exits", {}).items():
            if target_id not in room_ids:
                logger.warning(
                    f"Scenario '{data['id']}': Room '{room['id']}' has exit "
                    f"'{direction}' pointing to non-existent room '{target_id}'"
                )
    
    # Validate starting room exists
    if data["starting_room"] not in room_ids:
        raise ValueError(f"Starting room '{data['starting_room']}' not found in rooms")
    
    return data

def load_all_scenarios(scenarios_dir: Path) -> list[dict]:
    """Load all scenario YAML files from directory."""
    scenarios = []
    for filepath in scenarios_dir.glob("*.yaml"):
        try:
            scenario = load_scenario(filepath)
            scenarios.append(scenario)
        except Exception as e:
            logger.error(f"Failed to load scenario {filepath}: {e}")
    return scenarios
```

### World Model with Room Graph
```python
# Source: ARCHITECTURE.md World Model + D-05/D-06 decisions
from dataclasses import dataclass, field

@dataclass
class Room:
    id: str
    name: str
    description: str
    exits: dict[str, str]  # direction -> room_id
    objects: list[dict] = field(default_factory=list)
    enemies: list[dict] = field(default_factory=list)
    checks: list[dict] = field(default_factory=list)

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
        return self.rooms.get(room_id)
    
    def get_exit(self, room_id: str, direction: str) -> str | None:
        """Get target room ID for a direction, or None."""
        room = self.rooms.get(room_id)
        if room:
            return room.exits.get(direction)
        return None
```

### Look Command Handler
```python
# Source: D-05 decision - look shows visible content only
def handle_look(console, player, args, world_model):
    """查看当前房间。Per WRLD-05."""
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
            console.print(f"  - {enemy['name']}: {enemy.get('description', '')}")
```

### Explore Command Handler
```python
# Source: D-05/D-06/D-07/D-08 decisions
def handle_explore(console, player, args, world_model):
    """探索当前房间以发现隐藏内容。Per WRLD-06."""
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
```

### Direction Parsing
```python
# Source: D-10 decision - multiple direction forms
DIRECTIONS = {
    "北": "north", "north": "north", "北边": "north", "北方": "north",
    "南": "south", "south": "south", "南边": "south", "南方": "south",
    "东": "east", "east": "east", "东边": "east", "东方": "east",
    "西": "west", "west": "west", "西边": "west", "西方": "west",
    "n": "north", "s": "south", "e": "east", "w": "west",
}

def extract_direction(parts: list[str]) -> str | None:
    """Extract canonical direction from command parts."""
    # Check last word for direction
    for part in parts:
        direction = DIRECTIONS.get(part.lower())
        if direction:
            return direction
    return None
```

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | SRD 5.2.1 monsters available via Open5e API with document__slug=wotc-srd | Standard Stack | Low — API confirmed working; fallback to manual data entry |
| A2 | PyYAML 6.0.3 supports encoding='utf-8-sig' parameter on open() | Code Examples | Low — standard Python file handling; PyYAML reads from file object |
| A3 | difflib.get_close_matches works well for Chinese character matching | Pattern 3 | Medium — Chinese characters may need different cutoff; test with actual input |
| A4 | Room objects/enemies defined inline in YAML are sufficient for 3 scenarios | Pattern 1 | Low — D-01 decision locked this; acceptable duplication |
| A5 | Player flags dict can store revealed_objects as a list of strings | Code Examples | Low — flags is dict[str, Any] per PlayerState definition |

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | All modules | ✓ | 3.11.0 | — |
| PyYAML | YAML loading | ✗ | — | pip install PyYAML==6.0.3 |
| Rich | Terminal output | ✗ | — | pip install rich==15.0.0 |
| prompt-toolkit | Input handling | ✗ | — | pip install prompt-toolkit==3.0.52 |
| pytest | Testing | ✓ | 9.0.3 | — |
| Open5e API | SRD data extraction | ✓ | — | Manual data entry from SRD PDF |

**Missing dependencies with no fallback:**
- PyYAML, Rich, prompt-toolkit must be installed: `pip install PyYAML==6.0.3 rich==15.0.0 prompt-toolkit==3.0.52`

**Missing dependencies with fallback:**
- Open5e API unavailable → Manual data entry from SRD 5.2.1 PDF document

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.0.3 |
| Config file | none (use defaults) |
| Quick run command | `pytest tests/ -x -q` |
| Full suite command | `pytest tests/ -v` |

### Phase Requirements to Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| WRLD-01 | YAML loads with utf-8-sig encoding | unit | `pytest tests/test_scenario_loader.py::test_load_utf8sig -x` | Wave 0 |
| WRLD-02 | Scenario has all required fields | unit | `pytest tests/test_scenario_loader.py::test_scenario_fields -x` | Wave 0 |
| WRLD-03 | Room has id, name, description, exits | unit | `pytest tests/test_scenario_loader.py::test_room_fields -x` | Wave 0 |
| WRLD-04 | Move between rooms via directions | unit | `pytest tests/test_world_model.py::test_move -x` | Wave 0 |
| WRLD-05 | Look shows visible content | unit | `pytest tests/test_world_model.py::test_look -x` | Wave 0 |
| WRLD-06 | Explore triggers ability check | unit | `pytest tests/test_world_model.py::test_explore -x` | Wave 0 |
| WRLD-07 | Exit validation at load time | unit | `pytest tests/test_scenario_loader.py::test_exit_validation -x` | Wave 0 |
| CMD-01 | Chinese verb mapping | unit | `pytest tests/test_command_parser.py::test_chinese_synonyms -x` | Wave 0 |
| CMD-03 | Direction synonyms work | unit | `pytest tests/test_command_parser.py::test_directions -x` | Wave 0 |
| CMD-04 | Error messages for unknown commands | unit | `pytest tests/test_command_parser.py::test_unknown_command -x` | Wave 0 |
| SCEN-01 | Blackstone Dungeon loads | integration | `pytest tests/test_scenario_loader.py::test_blackstone_loads -x` | Wave 0 |
| SCEN-02 | Misty Forest loads | integration | `pytest tests/test_scenario_loader.py::test_misty_forest_loads -x` | Wave 0 |
| SCEN-03 | Wizard Tower loads | integration | `pytest tests/test_scenario_loader.py::test_wizard_tower_loads -x` | Wave 0 |
| DATA-01 | monsters.json loads and has required fields | unit | `pytest tests/test_data_files.py::test_monsters -x` | Wave 0 |
| DATA-02 | items.json loads and has required fields | unit | `pytest tests/test_data_files.py::test_items -x` | Wave 0 |
| DATA-04 | spells.json loads and has required fields | unit | `pytest tests/test_data_files.py::test_spells -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest tests/ -x -q`
- **Per wave merge:** `pytest tests/ -v`
- **Phase gate:** Full suite green before verification

### Wave 0 Gaps
- [ ] `tests/test_scenario_loader.py` — covers WRLD-01, WRLD-02, WRLD-03, WRLD-07, SCEN-01..03
- [ ] `tests/test_world_model.py` — covers WRLD-04, WRLD-05, WRLD-06
- [ ] `tests/test_command_parser.py` — covers CMD-01, CMD-03, CMD-04
- [ ] `tests/test_data_files.py` — covers DATA-01..06

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Separate enemy/object YAML files | Inline definitions in room YAML | D-01 decision | Simpler authoring, self-contained scenarios |
| Nested room hierarchy | Flat rooms list | D-02 decision | Easier to read and author |
| Look shows everything | Look vs Explore separation | D-05/D-06 decisions | D&D-faithful exploration mechanics |
| Exact command matching | Synonym resolution + fuzzy match | D-09/D-11 decisions | Better Chinese input handling |

## Sources

### Primary (HIGH confidence)
- `.planning/research/ARCHITECTURE.md` — World model, room graph, command parser design
- `.planning/research/PITFALLS.md` — YAML encoding, type coercion, exit validation, command parser pitfalls
- `.planning/research/FEATURES.md` — Table stakes features, command pattern, room navigation
- `.planning/research/STACK.md` — Python versions, library versions, installation commands
- `.planning/REQUIREMENTS.md` — 23 Phase 2 requirements (WRLD-01..07, CMD-01..05, SCEN-01..05, DATA-01..06)
- `.planning/phases/02-world-navigation-scenarios/02-CONTEXT.md` — Locked decisions D-01..D-16
- `main.py` — Existing command registry pattern, game loop, COMMANDS dict
- `engine/state_manager.py` — PlayerState with current_room and flags fields
- `engine/rules_engine.py` — ability_check() function ready for explore checks
- `engine/formatter.py` — ABILITY_NAMES_CN mapping, Rich display functions

### Secondary (MEDIUM confidence)
- PyYAML documentation (pyyaml.org/wiki/PyYAMLDocumentation) — safe_load, encoding handling
- Open5e API (api.open5e.com) — SRD 5.2.1 monster/spell data confirmed available with wotc-srd filter
- D&D SRD 5.2.1 — CC-BY 4.0 content for monsters, items, spells

### Tertiary (LOW confidence)
- difflib.get_close_matches effectiveness for Chinese character matching — needs testing

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all versions verified, dependencies confirmed
- Architecture: HIGH — patterns validated against Phase 1 codebase and project requirements
- Pitfalls: HIGH — sourced from PITFALLS.md research with specific mitigations
- D&D content: MEDIUM — SRD data available via Open5e API; exact data needs extraction

**Research date:** 2026-05-11
**Valid until:** 2026-06-11 (stable stack, slow-moving domain)
