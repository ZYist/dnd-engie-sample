# Phase 1: Foundation & Character System - Research

**Researched:** 2026-05-09
**Domain:** Python terminal game engine, D&D 5e SRD character creation, dice system
**Confidence:** HIGH

## Summary

Phase 1 establishes the project skeleton and delivers a playable character creation flow with dice mechanics. The player launches `main.py`, sees a Chinese main menu, creates a character (name + class + ability score assignment), views their character sheet, and rolls dice with formula breakdowns. No world, combat, or scenarios yet.

The architecture research (ARCHITECTURE.md) defines a layered design with command registry pattern, centralized StateManager, and stateless RulesEngine. All 16 requirements map cleanly to 4 modules: `main.py` (entry/menu), `engine/state_manager.py` (data models), `engine/rules_engine.py` (dice + ability checks), and `data/classes.json` (SRD class data). The build order from ARCHITECTURE.md Phase 1 directly applies.

**Primary recommendation:** Build in 3 waves: (1) data models + rules engine, (2) character creation flow + class data, (3) main menu + integration.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Main menu display | CLI / Entry Point | -- | `main.py` owns menu rendering and user flow |
| Character creation logic | Engine / Rules | -- | Class data lookup, ability score assignment rules |
| Player state storage | Engine / State | -- | PlayerState dataclass is the single source of truth |
| Dice rolling | Engine / Rules | -- | Pure functions, no side effects |
| UI text rendering | CLI / Formatter | -- | Rich console output, Chinese text display |
| Class data definitions | Data / JSON | -- | `data/classes.json` loaded at startup |

## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** Ability scores use **Standard Array** [15, 14, 13, 12, 10, 8]. Player assigns each score to an ability interactively (one at a time).
- **D-02:** Player **types their name** freely when prompted.
- **D-03:** Class selection shows **name + 1-2 sentence description + key ability scores**.
- **D-04:** Ability score assignment is **interactive and step-by-step**. Show each ability one by one, player picks from remaining scores.
- **D-05:** Player starts at **level 3** for solo play balance.

### Claude's Discretion
- Main menu design: simple numbered list with Chinese labels, no ASCII art.
- Dice display style: full formula breakdown (e.g., "1d20+3 = 17") with result. Color coding for nat 20/1 if Rich supports easily.
- Data file content scope for Phase 1: include 3 classes and basic items needed for character creation only.

### Deferred Ideas (OUT OF SCOPE)
None from discussion.

## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| CORE-01 | main.py entry point displays main menu with options: new game, load save, random adventure, exit | Standard numbered menu pattern with Rich Console |
| CORE-02 | New game displays selectable scenario list (placeholder for Phase 2) | Can show "coming soon" stubs |
| CORE-03 | Game loop follows input-parse-execute-render cycle with command registry pattern | ARCHITECTURE.md defines GameLoop class with parser/executor/state |
| CORE-04 | All UI text is in Chinese | Centralized strings, Rich handles Unicode natively |
| CORE-05 | Terminal output uses functional formatting (clean text, clear prompts) | Rich Console.print() with minimal styling |
| PLAY-01 | Player can choose from 3 classes: Fighter, Ranger, Mage | data/classes.json with name, description, key_ability |
| PLAY-02 | Player attributes include: name, class_name, level, hp, max_hp, 6 abilities, inventory, gold, current_room, flags | PlayerState dataclass from ARCHITECTURE.md |
| PLAY-03 | Player creation sets class-specific ability scores from D&D 5e SRD | Standard Array assignment, class HP from SRD |
| PLAY-04 | Player can view character status | Rich Table or Panel display of PlayerState |
| PLAY-05 | Player can view inventory contents with item descriptions | Inventory as list[dict], display via Rich |
| PLAY-06 | Player starts at level 3 | Set level=3 in PlayerState init |
| DICE-01 | roll_d20() returns random 1-20 with display | random.randint(1,20) + Rich formatted output |
| DICE-02 | roll_dice("1d6+2") parses standard dice notation | Regex parse: `(\d+)d(\d+)([+-]\d+)?` |
| DICE-03 | ability_check(ability, dc) performs d20 + ability modifier vs DC | Modifier = (score - 10) // 2 |
| DICE-04 | attack_roll(attacker, target) performs d20 + attack bonus vs AC | Stub for Phase 3, basic implementation now |
| DICE-05 | Dice roll results are displayed with formula breakdown | Rich formatted: "[d20: 14] + [STR: 3] = 17 vs DC 15 -> SUCCESS" |

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python | >= 3.10 (installed: 3.11.0) | Runtime | Confirmed available |
| PyYAML | 6.0.3 | YAML scenario loading | De facto standard, safe_load |
| Rich | 15.0.0 | Terminal output formatting | Drop-in print() replacement, Chinese text support |
| prompt-toolkit | 3.0.52 | Terminal input handling | Unicode double-width support, command history |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| pytest | 9.0.3 | Testing (installed) | All unit/integration tests |
| json (stdlib) | -- | Data file loading | classes.json, items.json |
| dataclasses (stdlib) | -- | State models | PlayerState, GameState |
| random (stdlib) | -- | Dice rolling | roll_d20(), roll_dice() |
| re (stdlib) | -- | Dice notation parsing | "2d6+4" regex |
| pathlib (stdlib) | -- | File paths | Cross-platform path handling |

**Installation:**
```bash
pip install PyYAML==6.0.3 rich==15.0.0 prompt-toolkit==3.0.52
```

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Rich | print() | No colors, no tables, no formatting |
| prompt-toolkit | input() | No history, no completion, no Unicode handling |

## Architecture Patterns

### System Architecture (Phase 1 Scope Only)

```
main.py (entry + menu)
  |
  v
Character Creation Flow (inline in main.py or separate module)
  |  reads data/classes.json
  |  creates PlayerState via StateManager
  v
Game Loop (stub - shows status, dice commands, quit)
  |  parse input -> execute -> render
  v
engine/rules_engine.py (dice system, ability checks)
engine/state_manager.py (PlayerState dataclass, mutations)
engine/formatter.py (Rich output formatting)
```

### Recommended Project Structure
```
dnd_engie/
├── main.py                    # Entry point, main menu, character creation
├── engine/
│   ├── __init__.py
│   ├── state_manager.py       # PlayerState, GameState dataclasses
│   ├── rules_engine.py        # Dice rolling, ability checks, modifiers
│   └── formatter.py           # Rich console output helpers
├── data/
│   └── classes.json           # Fighter, Ranger, Mage class definitions
├── saves/                     # (empty dir, placeholder for Phase 4)
├── scenarios/                 # (empty dir, placeholder for Phase 2)
├── tests/
│   ├── test_rules_engine.py   # Dice rolling, ability check tests
│   ├── test_state_manager.py  # PlayerState creation, serialization
│   └── test_character_creation.py  # Integration test for creation flow
├── requirements.txt           # PyYAML, Rich, prompt-toolkit
└── CLAUDE.md                  # (exists)
```

### Pattern 1: Command Registry (for future game loop)
**What:** Dict mapping verb strings to handler functions
**When to use:** Phase 2+ when full command system is needed
**Example:**
```python
# From ARCHITECTURE.md
commands: dict[str, Callable] = {
    "status": handle_status,
    "inventory": handle_inventory,
    "quit": handle_quit,
}
handler = commands.get(verb, handle_unknown)
result = handler(command, state)
```

### Pattern 2: State as Dataclass
**What:** PlayerState as @dataclass with explicit fields
**When to use:** Always - single source of truth
**Example:**
```python
@dataclass
class PlayerState:
    name: str
    class_name: str
    level: int
    hp: int
    max_hp: int
    abilities: dict[str, int]  # {"str": 15, "dex": 14, ...}
    inventory: list[dict]
    gold: int
    current_room: str
    flags: dict[str, Any]
```

### Pattern 3: Dice Formula Parsing
**What:** Regex-based parser for "NdS+M" notation
**When to use:** DICE-02 requirement
**Example:**
```python
import re
def roll_dice(expression: str) -> tuple[int, str]:
    """Parse '2d6+4' and return (total, breakdown_string)."""
    match = re.match(r'(\d+)d(\d+)([+-]\d+)?', expression)
    count, sides = int(match.group(1)), int(match.group(2))
    modifier = int(match.group(3)) if match.group(3) else 0
    rolls = [random.randint(1, sides) for _ in range(count)]
    total = sum(rolls) + modifier
    breakdown = f"{expression} = [{'+'.join(map(str, rolls))}]+{modifier} = {total}"
    return total, breakdown
```

### Anti-Patterns to Avoid
- **Global state:** Never use module-level mutable variables for game state. Pass GameState explicitly.
- **Monolithic main.py:** Keep character creation, menu, and game loop as separate functions at minimum.
- **Hardcoded strings:** All Chinese UI text should be in a central location or inline with clear comments.
- **yaml.load() without Loader:** Always use yaml.safe_load(). [PITFALLS.md]

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Terminal colored output | ANSI escape codes | Rich Console | Handles Windows terminals, Unicode, Chinese text |
| Dice notation parsing | Complex custom parser | Simple regex `(\d+)d(\d+)([+-]\d+)?` | SRD uses standard notation only |
| Input with history | Custom key handling | prompt-toolkit PromptSession | Cross-platform, Unicode support |
| Data serialization | Custom binary format | json (stdlib) + dataclasses.asdict() | Human-readable, debuggable |

## Common Pitfalls

### Pitfall 1: PyYAML Type Coercion
**What goes wrong:** YAML `yes`/`no` become Python booleans silently
**Why it happens:** PyYAML safe_load still coerces ambiguous scalars
**How to avoid:** Quote all string values in YAML; validate field types post-load
**Warning signs:** "True" appearing in UI text instead of "yes"

### Pitfall 2: YAML Chinese Encoding (utf-8-sig)
**What goes wrong:** Chinese text in YAML files fails to load or displays garbled on Windows
**Why it happens:** Windows editors save with BOM; PyYAML doesn't handle BOM
**How to avoid:** Always open YAML with `encoding='utf-8-sig'`
**Warning signs:** UnicodeDecodeError on load

### Pitfall 3: Mutable Global State
**What goes wrong:** PlayerState stored as module-level variable, tests interfere with each other
**How to avoid:** Pass GameState as explicit parameter; create fresh state per test

### Pitfall 4: Level 1 Combat Swinginess
**What goes wrong:** Level 1 characters die in one hit from any monster
**How to avoid:** Start at level 3 (D-05 decision). HP buffer makes solo play viable.

### Pitfall 5: Ability Modifier Calculation
**What goes wrong:** Off-by-one in modifier formula
**How to avoid:** Modifier = (score - 10) // 2 (floor division, not truncation). Test with edge cases: score 8 = -1, score 10 = 0, score 15 = +2.

## Code Examples

### Ability Modifier Calculation
```python
def get_modifier(score: int) -> int:
    """D&D 5e ability modifier: (score - 10) // 2."""
    return (score - 10) // 2
```

### SRD Class Data (classes.json structure)
```json
{
  "fighter": {
    "name": "战士",
    "name_en": "Fighter",
    "description": "精通各种武器和护甲的战斗专家。",
    "hit_die": 10,
    "key_abilities": ["strength", "constitution"],
    "hp_at_level_3": 28,
    "proficiency_bonus": 2
  },
  "ranger": {
    "name": "游侠",
    "name_en": "Ranger",
    "description": "擅长野外生存和远程攻击的猎手。",
    "hit_die": 10,
    "key_abilities": ["dexterity", "wisdom"],
    "hp_at_level_3": 28,
    "proficiency_bonus": 2
  },
  "mage": {
    "name": "法师",
    "name_en": "Mage",
    "description": "掌握奥术力量的施法者，擅长法术攻击。",
    "hit_die": 6,
    "key_abilities": ["intelligence"],
    "hp_at_level_3": 16,
    "proficiency_bonus": 2
  }
}
```
[ASSUMED] HP values: Fighter/Ranger at level 3 with +2 CON = 10 + 2*6 + 3*2 = 28. Mage with +0 CON = 6 + 2*4 + 3*0 = 14. Actual values depend on CON modifier assigned by player.

### Rich Console for Chinese Output
```python
from rich.console import Console
console = Console()
console.print("[bold]角色状态[/bold]")
console.print(f"名字: {player.name}")
console.print(f"生命值: [green]{player.hp}[/green]/{player.max_hp}")
```

### Dice Roll Display with Rich
```python
from rich.console import Console
console = Console()

def display_roll(expression: str, rolls: list[int], modifier: int, total: int):
    """Display dice roll with formula breakdown."""
    roll_str = "+".join(map(str, rolls))
    if modifier >= 0:
        formula = f"{expression} = [{roll_str}]+{modifier} = {total}"
    else:
        formula = f"{expression} = [{roll_str}]{modifier} = {total}"
    console.print(f"[bold cyan]{formula}[/bold cyan]")
```

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | HP at level 3: Fighter/Ranger ~28, Mage ~16 (depends on player-assigned CON) | Code Examples | Only affects display; actual HP calculated from assigned CON modifier |
| A2 | proficiency_bonus at level 3 is +2 | Code Examples | Low risk; SRD standard is +2 at levels 1-4 |
| A3 | Class key_abilities list (Fighter=STR/CON, Ranger=DEX/WIS, Mage=INT) | Code Examples | Matches SRD 5e; may differ slightly in 5.2.1 |

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | All modules | ✓ | 3.11.0 | -- |
| PyYAML | YAML loading | ✗ | -- | pip install (not needed for Phase 1) |
| Rich | Terminal output | ✗ | -- | pip install |
| prompt-toolkit | Input handling | ✗ | -- | pip install |
| pytest | Testing | ✓ | 9.0.3 | -- |

**Missing dependencies with no fallback:**
- Rich, prompt-toolkit, PyYAML must be installed before implementation: `pip install PyYAML==6.0.3 rich==15.0.0 prompt-toolkit==3.0.52`

**Missing dependencies with fallback:**
- None

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.0.3 |
| Config file | none (use defaults or create pytest.ini in Wave 0) |
| Quick run command | `pytest tests/ -x -q` |
| Full suite command | `pytest tests/ -v` |

### Phase Requirements to Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| DICE-01 | roll_d20() returns 1-20 | unit | `pytest tests/test_rules_engine.py::test_roll_d20 -x` | Wave 0 |
| DICE-02 | roll_dice("1d6+2") parses and rolls | unit | `pytest tests/test_rules_engine.py::test_roll_dice -x` | Wave 0 |
| DICE-03 | ability_check returns pass/fail vs DC | unit | `pytest tests/test_rules_engine.py::test_ability_check -x` | Wave 0 |
| DICE-04 | attack_roll calculates d20+bonus vs AC | unit | `pytest tests/test_rules_engine.py::test_attack_roll -x` | Wave 0 |
| DICE-05 | Roll display includes formula breakdown | unit | `pytest tests/test_rules_engine.py::test_roll_display -x` | Wave 0 |
| PLAY-02 | PlayerState has all required fields | unit | `pytest tests/test_state_manager.py::test_player_state_fields -x` | Wave 0 |
| PLAY-03 | Ability scores from Standard Array | unit | `pytest tests/test_state_manager.py::test_standard_array -x` | Wave 0 |
| PLAY-06 | Player starts at level 3 | unit | `pytest tests/test_state_manager.py::test_level_3_start -x` | Wave 0 |
| CORE-03 | Game loop input-parse-execute cycle | integration | `pytest tests/test_game_loop.py -x` | Wave 0 |
| PLAY-01 | Class selection from 3 classes | integration | `pytest tests/test_character_creation.py -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest tests/ -x -q`
- **Per wave merge:** `pytest tests/ -v`
- **Phase gate:** Full suite green before verification

### Wave 0 Gaps
- [ ] `tests/test_rules_engine.py` -- covers DICE-01..05
- [ ] `tests/test_state_manager.py` -- covers PLAY-02, PLAY-03, PLAY-06
- [ ] `tests/test_character_creation.py` -- covers PLAY-01, CORE-01
- [ ] `requirements.txt` -- PyYAML, Rich, prompt-toolkit pinned versions
- [ ] `pytest.ini` or `pyproject.toml` test config -- optional but recommended

## Sources

### Primary (HIGH confidence)
- `.planning/research/STACK.md` -- Python versions, library versions, installation commands
- `.planning/research/ARCHITECTURE.md` -- Component boundaries, data models, build order
- `.planning/research/PITFALLS.md` -- YAML encoding, type coercion, global state, combat balance
- `.planning/research/FEATURES.md` -- Table stakes features, command pattern
- `.planning/REQUIREMENTS.md` -- 16 Phase 1 requirements (CORE-01..05, PLAY-01..06, DICE-01..05)
- `.planning/phases/01-foundation-character-system/01-CONTEXT.md` -- Locked decisions D-01..D-05

### Secondary (MEDIUM confidence)
- D&D SRD 5.2.1 class data (hit dice, key abilities) -- verified against SRD document references

### Tertiary (LOW confidence)
- Exact HP values at level 3 (depends on player-assigned CON, calculated dynamically)

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- all versions verified via PyPI in STACK.md
- Architecture: HIGH -- patterns validated against project requirements in ARCHITECTURE.md
- Pitfalls: HIGH -- sourced from PITFALLS.md research with specific mitigations
- D&D content: MEDIUM -- SRD class data from research, exact HP depends on player choices

**Research date:** 2026-05-09
**Valid until:** 2026-06-09 (stable stack, slow-moving domain)
