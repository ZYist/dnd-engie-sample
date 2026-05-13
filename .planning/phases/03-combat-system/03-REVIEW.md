---
phase: 03-combat-system
reviewed: 2026-05-13T00:00:00Z
depth: standard
files_reviewed: 11
files_reviewed_list:
  - engine/combat.py
  - engine/rules_engine.py
  - engine/state_manager.py
  - engine/world_model.py
  - engine/formatter.py
  - engine/command_parser.py
  - engine/scenario_loader.py
  - main.py
  - data/monsters.json
  - data/items.json
  - tests/test_combat.py
findings:
  critical: 3
  warning: 6
  info: 4
  total: 13
status: issues_found
---

# Phase 03: Code Review Report

**Reviewed:** 2026-05-13T00:00:00Z
**Depth:** standard
**Files Reviewed:** 11
**Status:** issues_found

## Summary

Reviewed the combat system implementation across engine modules, main game loop, data files, and tests. Found **3 critical bugs** that produce incorrect game behavior and **6 warnings** affecting robustness and maintainability. The most severe issues are: (1) the enemy HP color display is always red regardless of actual HP percentage, (2) enemy deaths during enemy turns are not synced back to the room combat state causing ghost enemies, and (3) `execute_opportunity_attacks` uses a fundamentally different data interface than `execute_enemy_turns` with no player death check.

## Critical Issues

### CR-01: Enemy HP color always red — green/yellow logic inverted

**File:** `engine/formatter.py:66`
**Issue:** The enemy HP color ternary has the same condition for the first and last branches, making the middle `yellow` branch unreachable and enemies always display as red regardless of HP percentage.
```python
# Current (BROKEN):
hp_color = "red" if hp_pct > 0.5 else "yellow" if hp_pct > 0.25 else "red"
#   → hp_pct=0.9 → "red" (should be green)
#   → hp_pct=0.3 → "yellow" (happens to be right)
#   → hp_pct=0.1 → "red" (correct)
```
Compare with the correct player HP logic on line 54:
```python
hp_color = "green" if hp_pct > 0.5 else "yellow" if hp_pct > 0.25 else "red"
```
**Fix:**
```python
hp_color = "green" if hp_pct > 0.5 else "yellow" if hp_pct > 0.25 else "red"
```

---

### CR-02: Enemy deaths not synced to room combat state after enemy turns

**File:** `main.py:481-483`
**Issue:** After `execute_enemy_turns()` modifies `Combatant.hp` in memory, the code never writes the updated HP values back to `room.combat_state`. On the next `handle_attack` call, `room.combat_state` still shows the old HP for enemies that died during enemy turns. This means:
- Dead enemies appear alive in `handle_look` and `handle_attack` target selection
- `living_enemies` filter in `handle_attack` (line 403) reads stale HP and includes dead enemies
- Player can "attack" already-dead enemies, triggering a new combat round with a ghost

The player-attack path correctly syncs (line 466: `room.combat_state[target["id"]]["hp"] = target_combatant.hp`), but the enemy-turn path does not.

**Fix:** After `execute_enemy_turns`, sync all enemy HP values back:
```python
# After line 483 in main.py
for c in combat_state.combatants:
    if not c.is_player and c.id in room.combat_state:
        room.combat_state[c.id]["hp"] = c.hp
```

---

### CR-03: `execute_opportunity_attacks` uses raw dict interface — inconsistent damage calculation

**File:** `engine/combat.py:195-214`
**Issue:** `execute_opportunity_attacks` takes `enemies: list[dict]` and `combat_state: dict` — a completely different interface from `execute_enemy_turns` which uses `self.combat.combatants`. This means:
1. The attack bonus comes from `enemy["attack_bonus"]` (raw scenario data) instead of the Combatant object — functionally the same value, but fragile
2. The function is never called with `self.combat` data; it operates on the room-level `combat_state` dict
3. If the combat system's enemy stats ever diverge from the raw scenario dict (e.g., buff/debuff), opportunity attacks would use stale values

Additionally, the function does not check for player death after damage (`player.hp <= 0`), unlike `execute_enemy_turns` which appends a death message.

**Fix:** Unify the interface or at minimum add a player death check:
```python
# At end of execute_opportunity_attacks, after the loop:
if player.hp <= 0:
    feedback.append("  💀 你倒下了...")
```

## Warnings

### WR-01: Monster database reloaded from disk on every attack command

**File:** `main.py:434-436`
**Issue:** `handle_attack` opens and parses `monsters.json` on every invocation. In a typical combat with 3-6 attack rounds, this means 3-6 redundant disk reads and JSON parses. If the file is modified externally during play, monster stats could change mid-combat.
**Fix:** Load `monster_db` once at game start and pass it through the game loop, or cache it at module level.

---

### WR-02: Room ending flag condition triggers on every room entry

**File:** `main.py:374-380`
**Issue:** When the player enters a room with an `ending` whose condition starts with `flag:`, the flag is set and ending text is printed every time. If the player leaves and re-enters the room, the ending text displays again. The flag is set unconditionally without checking if it already exists.
```python
if condition.startswith("flag:"):
    flag_name = condition[5:]
    player.flags[flag_name] = True  # Always sets, even if already True
    console.print(f"\n[bold green]{ending['text']}[/bold green]")  # Always prints
```
**Fix:**
```python
if condition.startswith("flag:"):
    flag_name = condition[5:]
    if not player.flags.get(flag_name):
        player.flags[flag_name] = True
        console.print(f"\n[bold green]{ending['text']}[/bold green]")
```

---

### WR-03: Medium armor AC calculation will break when data is added

**File:** `engine/rules_engine.py:102-106`
**Issue:** The AC calculation logic uses heuristics to determine armor type:
- Light armor: `"dex" in str(ac_str)` (e.g., `"11+dex"`)
- Heavy armor: `isinstance(ac_str, int) and "stealth_disadvantage" in properties`
- Medium armor: `isinstance(ac_str, int) and ac_str >= 14`

Medium armor (e.g., hide armor, AC 12 with max +2 DEX) would fall through to the `else` branch and be calculated as `10 + dex_mod` instead of `12 + min(dex_mod, 2)`. The `ac >= 14` threshold is too high — chain shirt (AC 13) would also be misclassified.

Current data only has leather_armor (light) and chain_mail (heavy), so this is a latent bug.

**Fix:** Add an explicit `armor_category` field to item JSON data, or use a more reliable heuristic (e.g., check for specific armor names or add a `max_dex_bonus` field).

---

### WR-04: Unused imports in `combat.py`

**File:** `engine/combat.py:3,7`
**Issue:** `import random` on line 3 is unused. `roll_d20`, `roll_dice`, `calculate_ac`, `calculate_attack_bonus` imported from `rules_engine` on line 7 are never called within `combat.py`. Only `attack_roll`, `damage_roll`, and `get_modifier` are actually used.
**Fix:** Remove unused imports:
```python
from engine.rules_engine import attack_roll, damage_roll, get_modifier
```

---

### WR-05: `CombatState.phase` is a state machine that never transitions

**File:** `engine/combat.py:11-15,33,104`
**Issue:** `CombatPhase` defines `INITIATIVE`, `PLAYER_TURN`, `ENEMY_TURN`, `RESOLVED` phases. The code sets `PLAYER_TURN` at start (line 104) and `RESOLVED` on end (line 169), but never sets `ENEMY_TURN`. The `is_combat_active` check on line 164 only checks for `RESOLVED`. The phase field is never used for flow control — `execute_enemy_turns` runs regardless of current phase.

This is dead state machine code that adds confusion without providing guardrails.

**Fix:** Either remove the phase enum and simplify to a boolean `active` flag, or implement phase transitions properly (e.g., check phase before executing turns).

---

### WR-06: `CombatState.loot_pending` field is never used

**File:** `engine/combat.py:38`
**Issue:** `loot_pending: list[dict]` is defined in `CombatState` with a default factory but is never populated or read anywhere in the codebase.
**Fix:** Remove the field if there are no plans to use it in the immediate next phase.

## Info

### IN-01: `handle_attack` reinitializes combat every call

**File:** `main.py:439-447`
**Issue:** Each `handle_attack` call creates a new `CombatSystem()` and calls `start_combat()`, which re-rolls initiative for all combatants. This means initiative order changes every round, which violates D&D 5e rules (initiative is rolled once at combat start and persists). The current design only supports one player attack + one round of enemy attacks per `handle_attack` invocation.
**Fix:** Persist `CombatSystem` state in `Room.combat_state` or a separate combat session object that survives across command invocations.

---

### IN-02: Players can continue attacking after death

**File:** `main.py:392-493`
**Issue:** `handle_attack` does not check `player.hp <= 0` at entry. If the game loop doesn't prevent it, a dead player could issue attack commands. The game loop currently has no death-state check.
**Fix:** Add an early return at the top of `handle_attack`:
```python
if player.hp <= 0:
    console.print("[red]你已经倒下了，无法战斗。[/red]")
    return
```

---

### IN-03: Test assertions are probabilistic

**File:** `tests/test_combat.py:123-138`
**Issue:** `test_player_attack_hit` uses `random.seed(10)` and then checks if "命中" or "未命中" is in the feedback — but the assertion `assert "命中" in feedback or "未命中" in feedback` is always true (every attack either hits or misses). The test doesn't actually verify that a hit occurred when expected; it only verifies the feedback format.
**Fix:** Use a seed known to produce a hit, or mock `random.randint` to control the d20 roll.

---

### IN-04: Enemy HP can go negative

**File:** `engine/combat.py:141,188`
**Issue:** When damage exceeds remaining HP, `target.hp` or `player.hp` goes negative (e.g., -5). The death check `hp <= 0` works correctly, but displaying "HP: -5/30" in feedback is misleading. D&D convention is to track damage but display 0.
**Fix:** For display purposes, show `max(0, hp)` in feedback strings.

---

_Reviewed: 2026-05-13T00:00:00Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
