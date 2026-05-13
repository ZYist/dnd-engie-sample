# Phase 4: Persistence & Save System - Research

**Researched:** 2026-05-13
**Domain:** JSON file persistence, atomic writes, game state serialization
**Confidence:** HIGH

## Summary

Phase 4 adds save/load functionality to the DND text adventure engine. The implementation is straightforward because the existing codebase already provides the key building blocks: `PlayerState.to_dict()` returns a fully JSON-serializable dict, `WorldModel.__init__(scenario_data)` rebuilds the world from a dict, and `load_all_scenarios()` can find scenarios by ID. The save system needs a new `engine/save_manager.py` module for serialization/deserialization logic, modifications to `PlayerState` to add `from_dict()`, integration in `main.py` for the save command handler and load menu option, and a `saves/` directory with `save_1.json` through `save_5.json` files.

The primary technical challenge is the load flow: after reading a save file, the system must find the matching scenario by ID, rebuild the WorldModel, restore PlayerState, and resume the game loop in the correct room. This requires coordinating `scenario_loader.load_all_scenarios()`, `WorldModel.__init__()`, and `PlayerState.from_dict()`. Error handling for corrupted files, missing fields, and version mismatches must be robust.

**Primary recommendation:** Create a dedicated `engine/save_manager.py` module with `save_game()` and `load_game()` functions that handle all serialization, file I/O, and error recovery. Keep `main.py` handlers thin — they call save_manager functions and display results.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** Save is **in-game only** — player types `save`/`保存` during gameplay. Load is **main menu only** — option 2 on the main menu.
- **D-02:** Load screen shows **numbered slots with details** — slot number, character name, class, level, scenario title, current room name, timestamp. Player picks by slot number.
- **D-03:** Slot selection uses **confirm overwrite** — player picks slot 1-5. If slot has existing data, confirm before overwriting.
- **D-04:** Feedback is **brief confirmation** — save shows `已保存到存档X`, load shows brief message then resumes in current room.
- **D-05:** Save contains **PlayerState + scenario reference only** — player attributes (hp, max_hp, abilities, inventory, gold, flags, ac, attack_bonus, class_name, level), scenario_id, current_room. WorldModel is rebuilt from YAML on load.
- **D-06:** **Enemies respawn on load** — no tracking of killed enemies in flags. World state resets to YAML defaults.
- **D-07:** Metadata includes **standard fields** — timestamp (ISO format), schema version (integer), player name, class_name, level, scenario title, current_room display name.
- **D-08:** Ending state handled by **player.flags** — ending flags persist in save, loading a completed save replays ending text when conditions are checked.
- **D-09:** Corrupted JSON shows **error message, treat as empty** — display `存档X损坏，无法读取` and list slot as empty.
- **D-10:** Missing required fields use **default fallback** — fill missing fields with sensible defaults.
- **D-11:** Version mismatch uses **best-effort load** — attempt to load anyway, missing fields from newer schema get defaults.
- **D-12:** saves/ directory **auto-created on save** — create directory silently when saving if it doesn't exist.
- **D-13:** File naming is **save_N.json** — save_1.json through save_5.json in saves/ directory.
- **D-14:** **5 save slots** — fixed, simple, sufficient for solo play.
- **D-15:** Schema version uses **integer format** — 1, 2, 3. Increment on breaking changes.
- **D-16:** File encoding is **utf-8-sig** (with BOM) — consistent with YAML scenario loading pattern.

### Agent's Discretion
- **Save slot display order:** Show slots 1-5 in order, empty slots marked as `空存档位`.
- **Atomic write implementation:** Write to temp file (save_N.json.tmp), then os.replace() to final name.
- **Load screen input validation:** Reject non-numeric input, reject slot numbers outside 1-5 range.

### Deferred Ideas (OUT OF SCOPE)
None — discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| SAVE-01 | Player can save game state to JSON file with versioned schema | PlayerState.to_dict() already serializes all fields; schema version integer in metadata |
| SAVE-02 | Save uses atomic writes (write to temp, then rename) to prevent corruption | os.replace() pattern verified working on Windows; write to .tmp then replace |
| SAVE-03 | Player can load from saved game | PlayerState.from_dict() + WorldModel.__init__(scenario_data) + load_all_scenarios() for scenario lookup |
| SAVE-04 | Save file includes: player state, current room, scenario state, flags, timestamp | PlayerState fields cover all needed data; scenario_id + current_room for reconstruction |
| SAVE-05 | Multiple save slots supported | save_1.json through save_5.json in saves/ directory; slot selection with confirm overwrite |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Save game state | API / Backend | — | save_manager.py serializes PlayerState to JSON file |
| Load game state | API / Backend | — | save_manager.py deserializes JSON, rebuilds WorldModel |
| Save slot UI | Browser / Client | — | Terminal input for slot selection, confirm overwrite |
| Load slot UI | Browser / Client | — | Terminal display of save slots with details |
| Atomic file writes | API / Backend | — | os.replace() pattern in save_manager.py |
| Error recovery | API / Backend | — | Corrupted JSON handling, missing field defaults |
| World rebuild on load | API / Backend | — | WorldModel.__init__(scenario_data) from YAML |

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| json (stdlib) | 3.11 | Save file serialization | Human-readable, debuggable, already used in project |
| os (stdlib) | 3.11 | Atomic writes via os.replace() | Cross-platform atomic file replacement |
| pathlib (stdlib) | 3.11 | File path handling | Cross-platform, already used in project |
| dataclasses (stdlib) | 3.11 | PlayerState serialization | asdict() for dict conversion, from_dict() for deserialization |
| datetime (stdlib) | 3.11 | Save timestamps | ISO format timestamps for metadata |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| copy (stdlib) | 3.11 | Deep copy game state | Not needed — to_dict() creates new dict |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| json (stdlib) | pickle | Security risk (arbitrary code execution). JSON is human-readable. |
| json (stdlib) | msgpack | Binary format. Not human-readable. No benefit for save files. |
| os.replace() | shutil.move() | os.replace() is atomic on all platforms. shutil.move() may copy. |

**Installation:** No additional packages needed. All functionality uses Python standard library.

**Version verification:** Python 3.11.0 confirmed available on target machine. [VERIFIED: python --version]

## Architecture Patterns

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        main.py                               │
│  ┌─────────────┐    ┌──────────────┐    ┌──────────────┐    │
│  │  Save Cmd    │    │  Load Menu   │    │  Game Loop   │    │
│  │  (in-game)   │    │  (main menu) │    │  (resume)    │    │
│  └──────┬───────┘    └──────┬───────┘    └──────────────┘    │
│         │                   │                                 │
│         ▼                   ▼                                 │
│  ┌──────────────────────────────────────────────────────┐    │
│  │              engine/save_manager.py                   │    │
│  │  save_game() ──► JSON ──► atomic write               │    │
│  │  load_game() ◄── JSON ◄── read file                  │    │
│  │  list_saves() ──► scan saves/ directory               │    │
│  └──────────────────────────────────────────────────────┘    │
│         │                   │                                 │
│         ▼                   ▼                                 │
│  ┌─────────────┐    ┌──────────────┐    ┌──────────────┐    │
│  │ PlayerState  │    │ WorldModel   │    │ scenario_    │    │
│  │ .to_dict()   │    │ .__init__()  │    │ loader.py    │    │
│  │ .from_dict() │    │ (rebuild)    │    │ (find by ID) │    │
│  └─────────────┘    └──────────────┘    └──────────────┘    │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│                    saves/ directory                          │
│  save_1.json  save_2.json  save_3.json  save_4.json  save_5.json │
└─────────────────────────────────────────────────────────────┘
```

### Recommended Project Structure
```
engine/
├── save_manager.py    # NEW: save_game(), load_game(), list_saves()
├── state_manager.py   # MODIFY: add from_dict() classmethod
├── world_model.py     # NO CHANGE: already rebuilds from dict
├── scenario_loader.py # NO CHANGE: load_all_scenarios() already works
└── ...                # existing files unchanged

saves/                 # NEW: auto-created directory
├── save_1.json        # save files (1-5)
├── save_2.json
└── ...

main.py                # MODIFY: implement handle_save(), add load flow for menu option 2
```

### Pattern 1: Atomic File Write
**What:** Write JSON to a temporary file, then atomically replace the target file using os.replace().
**When to use:** Any file write where corruption would lose data (save files, config files).
**Example:**
```python
# Source: Python stdlib os.replace() documentation
import os, json, tempfile

def write_json_atomic(filepath: Path, data: dict, encoding: str = "utf-8-sig") -> None:
    """Write JSON atomically using temp file + os.replace()."""
    tmp_path = filepath.with_suffix(".json.tmp")
    try:
        with open(tmp_path, "w", encoding=encoding) as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(str(tmp_path), str(filepath))
    except Exception:
        # Clean up temp file on failure
        if tmp_path.exists():
            tmp_path.unlink()
        raise
```

### Pattern 2: Save File Schema
**What:** Versioned JSON structure with metadata header and player state body.
**When to use:** All save files.
**Example:**
```python
# Save file structure
{
    "schema_version": 1,
    "metadata": {
        "timestamp": "2026-05-13T14:30:00",
        "player_name": "冒险者",
        "class_name": "战士",
        "level": 3,
        "scenario_title": "黑石地牢逃脱",
        "current_room_name": "地牢入口"
    },
    "player": {
        "name": "冒险者",
        "class_name": "战士",
        "level": 3,
        "hp": 28,
        "max_hp": 28,
        "ac": 16,
        "attack_bonus": 5,
        "abilities": {"strength": 15, ...},
        "inventory": [{"id": "longsword", "name": "长剑", ...}],
        "gold": 0,
        "current_room": "entrance",
        "flags": {}
    },
    "scenario_id": "blackstone_dungeon"
}
```

### Pattern 3: PlayerState Deserialization
**What:** Classmethod to reconstruct PlayerState from dict with default fallbacks.
**When to use:** Loading save files, handling missing fields gracefully.
**Example:**
```python
# In engine/state_manager.py
@classmethod
def from_dict(cls, data: dict) -> "PlayerState":
    """从存档字典恢复玩家状态。缺失字段使用默认值。"""
    defaults = cls()  # Get default values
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
```

### Anti-Patterns to Avoid
- **Storing WorldModel in save file:** Don't serialize the entire world state. Save PlayerState + scenario_id only. Rebuild WorldModel from YAML on load. This keeps save files small and avoids serialization complexity.
- **Tracking killed enemies in save:** Don't add enemy tracking to flags. Enemies respawn on load (D-06). This avoids complex state synchronization.
- **Using pickle for save files:** Never use pickle. It's a security risk (arbitrary code execution) and not human-readable. JSON is safe and debuggable.
- **Hardcoding save paths:** Don't hardcode paths. Use Path objects relative to project root. The saves/ directory is auto-created.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| JSON serialization | Custom serializer | json.dump()/json.load() | stdlib handles all our types natively |
| Atomic file writes | Manual temp file + rename | os.replace() | os.replace() is atomic on all platforms |
| Dict conversion | Manual field extraction | dataclasses.asdict() | Already used in PlayerState.to_dict() |
| Timestamps | Manual formatting | datetime.now().isoformat() | ISO format is standard, sortable |
| Directory creation | Check + mkdir | os.makedirs(exist_ok=True) | Single call, handles race conditions |

**Key insight:** Python's standard library already provides everything needed for this save system. No external dependencies required. The existing codebase patterns (utf-8-sig encoding, Path objects, dataclasses) align perfectly with the implementation approach.

## Common Pitfalls

### Pitfall 1: Corrupted Save File Handling
**What goes wrong:** JSON.parse() throws on malformed JSON, crashing the game.
**Why it happens:** Power loss during write, manual file editing, encoding issues.
**How to avoid:** Wrap json.load() in try/except (json.JSONDecodeError, OSError). On error, display `存档X损坏，无法读取` and treat slot as empty.
**Warning signs:** Any unhandled exception in load path.

### Pitfall 2: Missing Scenario on Load
**What goes wrong:** Save references scenario_id that no longer exists (scenario file deleted/renamed).
**Why it happens:** User deleted scenario file, or save from different version.
**How to avoid:** After loading save, call load_all_scenarios() and find by ID. If not found, display error message and return to main menu.
**Warning signs:** KeyError or None return from scenario lookup.

### Pitfall 3: Room ID Mismatch on Load
**What goes wrong:** Save's current_room doesn't exist in scenario (scenario edited since save).
**Why it happens:** Scenario YAML was modified, room IDs changed.
**How to avoid:** After rebuilding WorldModel, verify player.current_room exists in world_model.rooms. If not, reset to scenario's starting_room with warning.
**Warning signs:** None return from world_model.get_room().

### Pitfall 4: Inventory Item Schema Changes
**What goes wrong:** Save contains items with old schema (missing fields, different keys).
**Why it happens:** items.json updated, old saves reference old item structure.
**How to avoid:** Items are dicts, not dataclasses. Load them as-is. Code that reads item fields should use .get() with defaults. Don't validate item schema on load.
**Warning signs:** KeyError when accessing item properties.

### Pitfall 5: Windows File Locking
**What goes wrong:** os.replace() fails on Windows if target file is open by another process.
**Why it happens:** Antivirus, file explorer preview, or IDE holding file handle.
**How to avoid:** os.replace() on Windows is atomic for same-volume moves. The .tmp file approach avoids locking the target. If replace fails, catch OSError and show error message.
**Warning signs:** PermissionError or WindowsError during save.

### Pitfall 6: BOM Double-Write
**What goes wrong:** utf-8-sig encoding adds BOM. If file is opened in binary mode and BOM is manually added, you get double BOM.
**Why it happens:** Mixing binary and text mode writes.
**How to avoid:** Always use text mode with encoding="utf-8-sig". The codec handles BOM automatically. Never manually write BOM bytes.
**Warning signs:** Garbled first character in loaded data.

## Code Examples

Verified patterns from official sources:

### Atomic Write to JSON
```python
# Source: Python os.replace() documentation - atomic on Windows NTFS
import os
import json
from pathlib import Path

def save_to_file(filepath: Path, data: dict) -> None:
    """Atomically write JSON data to file."""
    filepath.parent.mkdir(parents=True, exist_ok=True)  # D-12: auto-create
    tmp_path = filepath.with_suffix(".json.tmp")
    try:
        with open(tmp_path, "w", encoding="utf-8-sig") as f:  # D-16: BOM encoding
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(str(tmp_path), str(filepath))  # Atomic rename
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise
```

### Load JSON with Error Recovery
```python
# Source: json module documentation
import json
from pathlib import Path

def load_from_file(filepath: Path, slot_num: int) -> dict | None:
    """Load JSON from file with error recovery. Returns None on failure."""
    if not filepath.exists():
        return None
    try:
        with open(filepath, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print(f"存档{slot_num}损坏，无法读取: {e}")  # D-09
        return None
```

### PlayerState.from_dict() with Defaults
```python
# Source: dataclasses documentation - field defaults
from dataclasses import dataclass, field
from typing import Any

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

    @classmethod
    def from_dict(cls, data: dict) -> "PlayerState":
        """从字典恢复，缺失字段用默认值。D-10。"""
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
```

### Save Game Function
```python
from datetime import datetime

SCHEMA_VERSION = 1  # D-15: integer format

def save_game(player: PlayerState, scenario: dict, slot: int) -> bool:
    """保存游戏到指定存档位。"""
    filepath = SAVES_DIR / f"save_{slot}.json"

    # Get room display name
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
```

### Load Game Function
```python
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
        print(f"警告: 存档中的房间不存在，回到起始房间")
        player.current_room = scenario["starting_room"]

    return player, scenario
```

### List Saves Function
```python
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
```

## Runtime State Inventory

> Not applicable — this is a greenfield feature addition, not a rename/refactor/migration phase. No existing runtime state to migrate.

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| No save system | JSON file persistence | Phase 4 (this phase) | New feature |
| Menu option 2 stub | Full load flow | Phase 4 | main.py modification |
| handle_save() stub | Full save implementation | Phase 4 | main.py modification |

**Deprecated/outdated:**
- MSG_NOT_IMPLEMENTED for load menu option: Will be replaced with actual load flow

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | os.replace() is atomic on Windows NTFS for same-volume moves | Pitfall 5 | Save corruption on power loss (low risk — Python docs confirm atomicity) |
| A2 | utf-8-sig encoding handles Chinese characters correctly | Pattern 1 | Encoding errors in save files (low risk — already used for YAML loading) |
| A3 | PlayerState fields are all JSON-serializable (no nested objects that json.dump can't handle) | Pattern 3 | Serialization errors (low risk — verified with round-trip test) |
| A4 | load_all_scenarios() is fast enough to call on every load (loads all YAML files) | Load Game Function | Slow load times (low risk — only 3 scenarios, small files) |
| A5 | No concurrency issues with save files (single-player, single-process) | Architecture | File corruption (low risk — single-player game) |

## Open Questions

1. **Save during combat?**
   - What we know: D-01 says save is "in-game only" during gameplay. Combat is part of gameplay.
   - What's unclear: Should save be allowed during active combat? If yes, what happens to combat state?
   - Recommendation: Allow save during combat. Combat state is transient (enemies respawn on load per D-06). Player saves mid-combat, loads back to same room with full enemy HP. Simple, no combat state serialization needed.

2. **Load overwrites current game?**
   - What we know: Load is main-menu only (D-01). Player can only load before starting a game.
   - What's unclear: What if player is mid-game and wants to load? Must quit first?
   - Recommendation: Yes, player must quit to main menu to load. This is the clean separation D-01 specifies. No in-game load command.

3. **Save file size limits?**
   - What we know: PlayerState is small (a few KB at most). JSON indent=2 adds whitespace.
   - What's unclear: Should there be a max file size check?
   - Recommendation: No size limit needed. Save files will be < 10KB. No need for complexity.

## Environment Availability

> Skip this section if the phase has no external dependencies (code/config-only changes).

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | All code | ✓ | 3.11.0 | — |
| json (stdlib) | Save file I/O | ✓ | 3.11 | — |
| os (stdlib) | Atomic writes | ✓ | 3.11 | — |
| pathlib (stdlib) | File paths | ✓ | 3.11 | — |
| datetime (stdlib) | Timestamps | ✓ | 3.11 | — |
| pytest | Testing | ✓ | (installed) | unittest |

**Missing dependencies with no fallback:**
- None — all dependencies are Python stdlib or already installed.

**Missing dependencies with fallback:**
- None

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest (installed, no pytest.ini found) |
| Config file | none — see Wave 0 |
| Quick run command | `python -m pytest tests/test_save_manager.py -x` |
| Full suite command | `python -m pytest tests/ -x` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| SAVE-01 | Save game to JSON with versioned schema | unit | `pytest tests/test_save_manager.py::test_save_game_schema -x` | ❌ Wave 0 |
| SAVE-02 | Atomic writes prevent corruption | unit | `pytest tests/test_save_manager.py::test_atomic_write -x` | ❌ Wave 0 |
| SAVE-03 | Load game from saved state | unit | `pytest tests/test_save_manager.py::test_load_game -x` | ❌ Wave 0 |
| SAVE-04 | Save file includes all required fields | unit | `pytest tests/test_save_manager.py::test_save_fields -x` | ❌ Wave 0 |
| SAVE-05 | Multiple save slots work independently | unit | `pytest tests/test_save_manager.py::test_multiple_slots -x` | ❌ Wave 0 |
| SAVE-01 | PlayerState round-trip (to_dict → from_dict) | unit | `pytest tests/test_state_manager.py::test_from_dict_roundtrip -x` | ❌ Wave 0 |

### Sampling Rate
- **Per task commit:** `python -m pytest tests/test_save_manager.py -x`
- **Per wave merge:** `python -m pytest tests/ -x`
- **Phase gate:** Full suite green before `/gsd-verify-work`

### Wave 0 Gaps
- [ ] `tests/test_save_manager.py` — covers SAVE-01 through SAVE-05
- [ ] `tests/test_state_manager.py` — add test_from_dict_roundtrip
- [ ] `pytest.ini` or `pyproject.toml` — pytest config (optional, tests work without it)

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | Single-player game, no auth needed |
| V3 Session Management | no | No sessions, no cookies |
| V4 Access Control | no | Single-player, no access control |
| V5 Input Validation | yes | Validate slot numbers (1-5), reject non-numeric input |
| V6 Cryptography | no | No encryption needed for local save files |

### Known Threat Patterns for JSON Save Files

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Malformed JSON injection | Tampering | json.load() with try/except, no eval() |
| Path traversal via save slot | Information Disclosure | Hardcoded save_N.json pattern, no user-controlled paths |
| Arbitrary code execution | Elevation of Privilege | Never use pickle, only json.load() |

## Sources

### Primary (HIGH confidence)
- Python 3.11 os.replace() documentation — atomic file replacement
- Python 3.11 json module documentation — JSON serialization
- Python 3.11 dataclasses documentation — asdict(), field defaults
- Existing codebase: engine/state_manager.py — PlayerState.to_dict() verified working
- Existing codebase: engine/world_model.py — WorldModel.__init__(scenario_data) verified working
- Existing codebase: engine/scenario_loader.py — load_all_scenarios() verified working
- Verified: atomic write + utf-8-sig BOM round-trip test on target machine

### Secondary (MEDIUM confidence)
- Python os.replace() atomicity on Windows NTFS — documented behavior, not explicitly tested

### Tertiary (LOW confidence)
- None — all claims verified or from official documentation

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — Python stdlib only, no external dependencies
- Architecture: HIGH — existing codebase provides all building blocks
- Pitfalls: HIGH — common patterns well-documented, verified on target machine

**Research date:** 2026-05-13
**Valid until:** 2026-06-13 (30 days — stable stdlib APIs)
