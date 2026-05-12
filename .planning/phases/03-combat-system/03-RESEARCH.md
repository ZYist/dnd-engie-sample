# Phase 3: Combat System - Research

**Researched:** 2026-05-12
**Domain:** D&D 5e SRD combat mechanics, Python turn-based combat system
**Confidence:** HIGH

## Summary

Phase 3 implements full D&D 5e combat for the text adventure engine. The existing codebase provides strong foundations: `attack_roll()` in rules_engine.py is fully implemented, `RoomEnemy` dataclass exists in world_model.py, and scenario YAML files already define enemies with ac/hp/attack_bonus/damage fields. The primary work is building the combat orchestration layer (initiative, turn sequencing, enemy AI, loot), extending data models (PlayerState needs ac/attack_bonus/equipped_weapon, monsters.json needs loot_tables), and wiring the stubbed `handle_attack()` and `handle_use()` handlers in main.py.

Key gap identified: `items.json` is missing `longbow` (长弓) — D-04 specifies Ranger starts with longbow + leather armor, but only `crossbow_light` exists. Must add longbow to items.json.

All 16 user decisions (D-01 through D-16) are locked and researched below. No alternatives need exploration — the research focuses on HOW to implement each decision correctly against D&D 5e SRD rules.

**Primary recommendation:** Build combat as a state machine in `engine/combat.py` with pure-function combat math in `rules_engine.py`, keeping the existing pattern of stateless rules + stateful handlers.

## User Constraints (from CONTEXT.md)

### Locked Decisions

- **D-01:** AC = armor value + DEX modifier (with caps per armor type)
- **D-02:** Attack bonus uses STR for melee, DEX for ranged
- **D-03:** Damage = weapon damage die + ability modifier
- **D-04:** Starting equipment by class: Fighter (longsword + chain mail), Ranger (longbow + leather armor), Mage (quarterstaff + no armor)
- **D-05:** Initiative: d20 + DEX modifier at combat start
- **D-06:** Each enemy has independent initiative and attacks
- **D-07:** Fleeing triggers opportunity attacks
- **D-08:** Combat results display during combat, loot shown after combat ends
- **D-09:** Auto-use first weapon in inventory
- **D-10:** Armor equipped during character creation
- **D-11:** New weapons auto-prioritize to front of inventory
- **D-12:** Potions usable in combat
- **D-13:** Enemy HP tracking via combat_state dict in Room
- **D-14:** Loot tables in monsters.json, random drops based on CR
- **D-15:** Loot = gold + items
- **D-16:** Enemies permanently clear, events can trigger respawn

### Claude's Discretion

- **Combat UI layout:** Claude decides — show initiative order, current turn indicator, and HP bars for all combatants. Clear, functional display.
- **Opportunity attack details:** Claude decisions — enemies make one attack roll when player flees, using their normal attack stats.
- **Combat entry detection:** Claude decides — entering a room with enemies shows them but doesn't auto-start combat. Player must use `attack` command to initiate.

### Deferred Ideas (OUT OF SCOPE)

None — discussion stayed within phase scope.

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| COMB-01 | Player can attack enemies in current room | handle_attack() stub exists; needs full implementation with target selection |
| COMB-02 | Combat uses d20 + attack bonus vs target AC to determine hit | attack_roll() already implemented in rules_engine.py; needs attack_bonus calculation |
| COMB-03 | Hit deals damage based on weapon/spell (dice roll) | roll_dice() exists; needs damage_roll() wrapper + ability modifier addition |
| COMB-04 | Enemies counter-attack on their turn with same d20 mechanics | attack_roll() reusable for enemies; needs turn sequencing in combat module |
| COMB-05 | HP is reduced by damage; at 0 HP, entity dies | Simple subtraction; needs death handling (remove enemy, trigger loot) |
| COMB-06 | Enemy death drops items or gold into room | Needs loot_tables in monsters.json + loot resolution logic |
| COMB-07 | Combat feedback shows each roll, hit/miss, damage dealt, remaining HP | Breakdown strings already in attack_roll()/roll_dice(); needs Rich formatting |
| COMB-08 | Solo play balance: max 2 enemies per encounter, scaled for single player | Scenarios already have max 2 enemies per room; verify CR balance |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Attack/damage math | Rules Engine (pure functions) | — | Stateless calculations, testable in isolation |
| Combat turn sequencing | Combat Module (state machine) | — | Owns initiative order, turn progression, win/loss conditions |
| Enemy AI behavior | Combat Module | — | Simple "attack player" logic, no external service needed |
| Loot resolution | Rules Engine (pure function) | Combat Module (trigger) | Random loot table lookup is a pure function |
| HP mutation | State Manager | Combat Module (caller) | State mutations go through state_manager per AIDM-06 |
| Combat UI display | Formatter | Main.py handlers | Rich formatting for terminal output |
| Equipment/AC calculation | Rules Engine | State Manager (storage) | AC formula is pure math; stored on PlayerState |

## Standard Stack

### Core (already installed)

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python | 3.11.0 | Runtime | Already installed, >= 3.10 required |
| PyYAML | 6.0.3 | YAML scenario loading | Already in use |
| Rich | 15.0.0 | Terminal output formatting | Already in use; combat feedback uses Rich Console |
| pytest | 9.0.3 | Testing | Already in use for all existing tests |

### No new dependencies needed

Phase 3 uses only existing libraries and standard library modules (`random`, `dataclasses`, `json`). No new packages required.

## Architecture Patterns

### Combat System Architecture

```
Player Input ("attack" / "攻击")
       │
       ▼
  handle_attack() in main.py
       │
       ├── Target Selection (which enemy in room?)
       ├── Check: is combat active? If no → start_combat()
       │
       ▼
  Combat State Machine (engine/combat.py)
       │
       ├── INITIATIVE phase: roll d20+DEX for all combatants
       ├── PLAYER_TURN: execute player attack
       │     ├── rules_engine.attack_roll(bonus, ac) → hit/miss
       │     ├── rules_engine.roll_damage(weapon, ability_mod) → damage
       │     └── Apply damage to enemy HP in combat_state
       ├── ENEMY_TURN: each enemy attacks
       │     ├── rules_engine.attack_roll(enemy_bonus, player_ac) → hit/miss
       │     ├── rules_engine.roll_dice(enemy_damage) → damage
       │     └── Apply damage to player HP
       ├── DEATH_CHECK: any entity at 0 HP?
       │     ├── Enemy dead → process_loot(), remove from room
       │     └── Player dead → game over
       └── COMBAT_END: display loot summary
```

### Recommended Project Structure (additions)

```
engine/
├── combat.py          # NEW: CombatSystem class, state machine, turn logic
├── rules_engine.py    # EXTEND: add damage_roll(), calculate_ac(), calculate_attack_bonus()
├── state_manager.py   # EXTEND: add ac, attack_bonus, equipped_weapon to PlayerState
├── world_model.py     # EXTEND: add combat_state dict to Room
├── formatter.py       # EXTEND: add combat display functions
└── ...existing...

data/
├── monsters.json      # EXTEND: add loot_tables to each monster
├── items.json         # EXTEND: add longbow weapon
└── ...existing...

main.py                # EXTEND: implement handle_attack(), handle_use(), handle_rest()
```

### Pattern 1: Combat State Machine

**What:** A turn-based combat system modeled as a state machine with phases: INITIATIVE → PLAYER_TURN → ENEMY_TURN → RESOLVED.

**When to use:** Any turn-based combat encounter. State machine ensures correct turn ordering and prevents illegal actions (e.g., attacking when it's not your turn).

**Example:**
```python
# Source: D&D 5e SRD combat flow + project architecture patterns
from enum import Enum
from dataclasses import dataclass, field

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
    turn_order: list[int] = field(default_factory=list)  # indices into combatants
    current_turn: int = 0
    round_number: int = 0
    loot_pending: list[dict] = field(default_factory=list)
```

### Pattern 2: Pure Function Combat Math

**What:** All dice rolls and calculations are pure functions in rules_engine.py. No state mutations.

**When to use:** Every combat calculation. This pattern already exists — extend it.

**Example:**
```python
# Source: existing rules_engine.py pattern
def calculate_ac(armor_items: list[dict], dex_score: int) -> int:
    """Calculate AC from equipped armor + DEX modifier.
    
    Light armor: base + full DEX mod
    Medium armor: base + min(DEX mod, 2)  
    Heavy armor: base only (no DEX)
    No armor: 10 + DEX mod
    """
    dex_mod = get_modifier(dex_score)
    armor = next((a for a in armor_items if a.get("type") == "armor"), None)
    
    if not armor:
        return 10 + dex_mod
    
    base_ac = armor.get("ac", 10)
    if isinstance(base_ac, str) and "dex" in base_ac:
        # Light armor: "11+dex" → 11 + full DEX mod
        base = int(base_ac.split("+")[0])
        return base + dex_mod
    elif armor.get("ac") in range(14, 18):
        # Medium armor heuristic: cap DEX at +2
        return base_ac + min(dex_mod, 2)
    else:
        # Heavy armor: no DEX bonus
        return base_ac

def calculate_attack_bonus(ability_mod: int, proficiency_bonus: int) -> int:
    """Attack bonus = ability modifier + proficiency bonus."""
    return ability_mod + proficiency_bonus

def damage_roll(damage_expr: str, ability_mod: int) -> tuple[int, str]:
    """Roll damage: weapon die + ability modifier.
    
    Args:
        damage_expr: e.g. "1d8", "2d6+2"
        ability_mod: STR for melee, DEX for ranged
    
    Returns:
        (total_damage, breakdown_string)
    """
    base_total, base_breakdown = roll_dice(damage_expr)
    total = max(base_total + ability_mod, 1)  # Minimum 1 damage
    mod_str = f"+{ability_mod}" if ability_mod >= 0 else str(ability_mod)
    breakdown = f"{base_breakdown}{mod_str} = {total}"
    return total, breakdown
```

### Pattern 3: Equipment System

**What:** Weapons and armor stored in inventory as dicts. First weapon auto-selected for attacks. Armor AC calculated from equipped armor in inventory.

**When to use:** Character creation (auto-equip), item pickup (auto-prioritize weapon), attack resolution (find first weapon).

**Example:**
```python
# Source: D-09, D-10, D-11 decisions
def get_equipped_weapon(inventory: list[dict]) -> dict | None:
    """Get first weapon in inventory (auto-use per D-09)."""
    return next((item for item in inventory if item.get("type") == "weapon"), None)

def get_equipped_armor(inventory: list[dict]) -> dict | None:
    """Get equipped armor from inventory."""
    return next((item for item in inventory if item.get("type") == "armor"), None)

def add_weapon_to_front(inventory: list[dict], weapon: dict) -> list[dict]:
    """Add weapon at front of inventory (D-11: auto-prioritize)."""
    return [weapon] + inventory
```

### Anti-Patterns to Avoid

- **Global combat state:** Don't use module-level variables for combat state. Pass combat_state explicitly through function parameters.
- **Mutating scenario data:** Don't modify the original enemy dicts from YAML. Use separate combat_state dict (D-13) to track HP.
- **Mixed concerns in handlers:** Don't put combat math in main.py handlers. Handlers orchestrate; rules_engine.py calculates.
- **Hardcoded enemy stats:** Don't duplicate monster stats in code. Load from monsters.json and scenario YAML.
- **Auto-starting combat on room entry:** Per Claude's discretion, entering a room shows enemies but doesn't start combat. Player must use `attack` command.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Dice expression parsing | Custom regex parser | Existing `roll_dice()` in rules_engine.py | Already handles NdS+M format, tested |
| Attack resolution | Custom hit/miss logic | Existing `attack_roll()` in rules_engine.py | Already implements d20+bonus vs AC |
| Ability modifier calculation | Custom formula | Existing `get_modifier()` | Standard D&D 5e formula, tested |
| Rich terminal output | print() with manual formatting | Rich Console methods | Already imported, handles Chinese text |
| Random number generation | Custom RNG | `random.randint()` | Standard library, seedable for tests |

**Key insight:** The dice system and attack_roll() are already built and tested. Phase 3 extends them with damage_roll() and AC calculation — it does NOT rebuild the core mechanics.

## Common Pitfalls

### Pitfall 1: Armor AC Interpretation
**What goes wrong:** Treating "11+dex" in leather_armor.ac as a plain integer, causing TypeError or wrong AC.
**Why it happens:** items.json stores light armor AC as string "11+dex", medium/heavy as integer.
**How to avoid:** In `calculate_ac()`, check `isinstance(ac, str)` before parsing. Light armor has "dex" in the string; heavy armor is a plain int.
**Warning signs:** AC calculations returning None or crashing on string concatenation.

### Pitfall 2: Missing Longbow in items.json
**What goes wrong:** Ranger starting equipment references "longbow" but items.json only has "crossbow_light".
**Why it happens:** D-04 specifies longbow, but Phase 2 data didn't include it.
**How to avoid:** Add longbow to items.json as part of Phase 3. Use SRD 5.2.1 stats: 1d8 piercing, range 150/600, two-handed.
**Warning signs:** KeyError or empty weapon when creating Ranger character.

### Pitfall 3: Combat State vs Scenario Data Confusion
**What goes wrong:** Modifying room.enemies dicts directly to track HP, corrupting scenario data.
**Why it happens:** Room.enemies is a list of dicts loaded from YAML. Easy to accidentally mutate.
**How to avoid:** Use separate `combat_state` dict keyed by enemy_id. Never modify room.enemies. Per D-13.
**Warning signs:** Enemy HP resetting when re-entering room, or scenario data corrupted for save/load.

### Pitfall 4: Turn Order After Enemy Death
**What goes wrong:** Dead enemies still take turns, or turn_order indices become invalid after removal.
**Why it happens:** Removing from list shifts indices; turn_order still points to old positions.
**How to avoid:** Use enemy_id-based turn order instead of list indices. Skip dead combatants in turn loop.
**Warning signs:** IndexError during combat, or dead enemies attacking.

### Pitfall 5: Opportunity Attack Infinite Loop
**What goes wrong:** Fleeing triggers opportunity attack, which triggers another flee check, creating infinite loop.
**Why it happens:** Opportunity attack handler calls movement handler recursively.
**How to avoid:** Opportunity attack is a single attack roll, NOT a full combat turn. It does not trigger further reactions. Use a flag to prevent re-entry.
**Warning signs:** Game hangs when player tries to flee.

### Pitfall 6: D-08 Display Timing
**What goes wrong:** Showing loot mid-combat instead of after combat ends.
**Why it happens:** Death handler immediately prints loot drop details.
**How to avoid:** Accumulate loot in `CombatState.loot_pending`. Display combat results (hit/miss/damage) during combat. Display loot summary only when phase = RESOLVED. Per D-08.
**Warning signs:** Loot text mixed in with attack resolution text.

## Code Examples

### Combat Entry and Initiative Roll
```python
# Source: D-05, D-06 decisions + existing roll_d20() pattern
def start_combat(player: PlayerState, enemies: list[dict], room_id: str) -> CombatState:
    """Initialize combat: roll initiative for all combatants."""
    combatants = []
    
    # Player initiative
    dex_mod = player.get_modifier_for("dexterity")
    player_init, player_breakdown = roll_d20()
    player_total = player_init + dex_mod
    combatants.append(Combatant(
        id="player", name=player.name,
        ac=player.ac, hp=player.hp, max_hp=player.max_hp,
        attack_bonus=player.attack_bonus,
        damage_expr=get_equipped_weapon(player.inventory)["damage"],
        initiative=player_total, is_player=True
    ))
    
    # Enemy initiatives (D-06: each independent)
    for enemy in enemies:
        enemy_dex = enemy.get("abilities", {}).get("dexterity", 10)
        enemy_dex_mod = get_modifier(enemy_dex)
        enemy_init, _ = roll_d20()
        enemy_total = enemy_init + enemy_dex_mod
        combatants.append(Combatant(
            id=enemy["id"], name=enemy["name"],
            ac=enemy["ac"], hp=enemy["hp"], max_hp=enemy["hp"],
            attack_bonus=enemy["attack_bonus"],
            damage_expr=enemy["damage"],
            initiative=enemy_total
        ))
    
    # Sort by initiative (descending), ties broken by DEX
    combatants.sort(key=lambda c: (-c.initiative, -get_modifier(10)))
    
    return CombatState(
        phase=CombatPhase.PLAYER_TURN,
        combatants=combatants,
        turn_order=list(range(len(combatants))),
        current_turn=0
    )
```

### Player Attack Resolution
```python
# Source: existing attack_roll() + D-02, D-03 decisions
def execute_player_attack(player: PlayerState, target: Combatant) -> tuple[str, bool]:
    """Execute player attack. Returns (feedback_text, target_killed)."""
    weapon = get_equipped_weapon(player.inventory)
    if not weapon:
        return "你没有装备武器！", False
    
    # D-02: melee uses STR, ranged uses DEX
    is_ranged = "ranged" in weapon.get("properties", [])
    ability_key = "dexterity" if is_ranged else "strength"
    ability_mod = player.get_modifier_for(ability_key)
    
    # Attack roll (existing function)
    hit, attack_breakdown = attack_roll(player.attack_bonus, target.ac)
    
    if not hit:
        return f"你用{weapon['name']}攻击{target.name}——{attack_breakdown}\n  ❌ 未命中！", False
    
    # Damage roll (D-03: weapon die + ability mod)
    damage, damage_breakdown = damage_roll(weapon["damage"], ability_mod)
    target.hp -= damage
    
    text = f"你用{weapon['name']}攻击{target.name}——{attack_breakdown}\n  ✅ 命中！伤害: {damage_breakdown} → {target.name} HP: {target.hp}/{target.max_hp}"
    
    if target.hp <= 0:
        text += f"\n  💀 {target.name}被击败了！"
        return text, True
    
    return text, False
```

### Enemy Turn Resolution
```python
# Source: D-04, existing attack_roll() pattern
def execute_enemy_turn(enemy: Combatant, player: PlayerState) -> str:
    """Execute enemy attack on player."""
    # Enemy attacks player
    hit, attack_breakdown = attack_roll(enemy.attack_bonus, player.ac)
    
    if not hit:
        return f"  {enemy.name}攻击你——{attack_breakdown}\n  ❌ 未命中！"
    
    # Enemy damage
    damage, damage_breakdown = damage_roll(enemy.damage_expr, 0)  # enemies use raw damage expr
    player.hp -= damage
    
    text = f"  {enemy.name}攻击你——{attack_breakdown}\n  ✅ 命中！伤害: {damage_breakdown} → 你的HP: {player.hp}/{player.max_hp}"
    
    if player.hp <= 0:
        text += "\n  💀 你倒下了..."
    
    return text
```

### Loot Table Resolution
```python
# Source: D-14, D-15 decisions
import random

def resolve_loot(monster_data: dict) -> tuple[int, list[str]]:
    """Roll loot from monster's loot table. Returns (gold, item_ids)."""
    loot_table = monster_data.get("loot_tables", {})
    if not loot_table:
        return 0, []
    
    gold_range = loot_table.get("gold", [0, 0])
    gold = random.randint(gold_range[0], gold_range[1])
    
    items = []
    for item_entry in loot_table.get("items", []):
        chance = item_entry.get("chance", 100)
        if random.randint(1, 100) <= chance:
            items.append(item_entry["id"])
    
    return gold, items
```

### AC Calculation with Armor Types
```python
# Source: D-01 decision + SRD 5.2.1 armor rules
def calculate_ac(armor_items: list[dict], dex_score: int) -> int:
    """Calculate AC from equipped armor + DEX modifier.
    
    SRD 5.2.1 armor categories:
    - Light armor: base + full DEX mod (leather: 11+dex)
    - Medium armor: base + min(DEX mod, 2) (hide: 12+dex, cap +2)
    - Heavy armor: base only (chain mail: 16, no DEX)
    - Shield: +2 bonus (separate item)
    - No armor: 10 + DEX mod
    """
    dex_mod = get_modifier(dex_score)
    
    armor = next((a for a in armor_items if a.get("type") == "armor" and "ac_bonus" not in a), None)
    shield = next((a for a in armor_items if "ac_bonus" in a), None)
    
    if not armor:
        base = 10 + dex_mod
    elif isinstance(armor.get("ac"), str) and "dex" in armor["ac"]:
        # Light armor: "11+dex"
        base_val = int(armor["ac"].replace("+dex", ""))
        base = base_val + dex_mod
    elif armor.get("ac", 0) >= 14:
        # Heuristic: AC >= 14 suggests medium/heavy armor
        # Medium: add min(dex_mod, 2); Heavy: add 0
        # Check properties for more accurate detection
        base_val = armor["ac"]
        if "stealth_disadvantage" in armor.get("properties", []):
            # Heavy armor indicator
            base = base_val
        else:
            # Medium armor
            base = base_val + min(dex_mod, 2)
    else:
        base = armor["ac"] + dex_mod
    
    if shield:
        base += shield.get("ac_bonus", 0)
    
    return base
```

### Combat UI Display
```python
# Source: Rich Console patterns from formatter.py
from rich.console import Console
from rich.table import Table

def display_combat_status(console: Console, combat: CombatState) -> None:
    """Display combat status with HP bars and turn indicator."""
    table = Table(title=f"⚔️ 战斗 — 第{combat.round_number}轮")
    table.add_column("", width=3)
    table.add_column("名称", style="bold")
    table.add_column("HP", justify="center")
    table.add_column("AC", justify="center")
    
    for i, c in enumerate(combat.combatants):
        if c.hp <= 0:
            continue
        is_current = (i == combat.turn_order[combat.current_turn])
        indicator = "▶" if is_current else " "
        hp_bar = f"{c.hp}/{c.max_hp}"
        style = "green" if c.is_player else "red"
        table.add_row(indicator, f"[{style}]{c.name}[/{style}]", hp_bar, str(c.ac))
    
    console.print(table)
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| No combat system | Phase 3 implementation | This phase | Core gameplay loop complete |
| handle_attack() stub | Full combat handler | This phase | Attack command functional |
| PlayerState without AC | PlayerState with ac/attack_bonus fields | This phase | Equipment system works |
| Enemies as static dicts | combat_state dict tracking HP | This phase | Combat damage persists |
| No loot system | Loot tables in monsters.json | This phase | Enemy death rewards |

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Medium armor DEX cap detection via AC >= 14 heuristic | Code Examples - AC Calculation | If a light armor has AC 14+, it would be misclassified. Low risk: no SRD light armor has base AC >= 14. Use properties field for more robust detection. |
| A2 | Enemy damage expressions in monsters.json are already modifier-inclusive (e.g., "1d6+2" includes STR mod) | Code Examples - Enemy Turn | If enemies need separate ability mod added, damage would be double-counted. Verify against SRD monster stat blocks. |
| A3 | Loot table format: `{"gold": [min, max], "items": [{"id": "...", "chance": N}]}` | Code Examples - Loot | If format differs, loot resolution code needs adjustment. Define format in monsters.json update. |
| A4 | Longbow stats: 1d8 piercing, range 150/600, two-handed, heavy | Common Pitfalls - Missing Longbow | If stats differ from user expectation, Ranger balance affected. Use SRD 5.2.1 standard longbow. |

## Open Questions

1. **Armor type detection robustness**
   - What we know: items.json stores light armor as "11+dex" string, heavy armor as integer. Medium armor not yet present.
   - What's unclear: Future medium armor items may need explicit type field (light/medium/heavy) instead of heuristic detection.
   - Recommendation: Add `"armor_type": "light"` field to armor items in items.json for explicit classification. Low priority for v1 (only leather and chain mail exist).

2. **Enemy ability scores for initiative**
   - What we know: monsters.json has full ability scores for each monster.
   - What's unclear: Scenario YAML enemies don't include ability scores — only ac, hp, attack_bonus, damage.
   - Recommendation: Use DEX modifier from monsters.json for initiative. If enemy_id matches a monster key, look up abilities. Default to DEX 10 (+0) if not found.

3. **Mage attack in v1**
   - What we know: D-04 gives Mage quarterstaff (melee weapon). No spell system in v1.
   - What's unclear: Mage attacks with STR (melee) which is their dump stat. Balance concern.
   - Recommendation: Accept as-is for v1. Mage uses quarterstaff with STR. Spell system is Phase 5+ (DEEP-01). This is consistent with "level 3 start" solo play balance.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | Core runtime | ✓ | 3.11.0 | — |
| PyYAML | Scenario loading | ✓ | 6.0.3 | — |
| Rich | Combat UI | ✓ | 15.0.0 | — |
| pytest | Testing | ✓ | 9.0.3 | — |

**Missing dependencies with no fallback:** None — all dependencies available.

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest 9.0.3 |
| Config file | none (pytest auto-discovery) |
| Quick run command | `python -m pytest tests/ -x -q` |
| Full suite command | `python -m pytest tests/ -v` |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| COMB-01 | Player attacks enemies in room | integration | `python -m pytest tests/test_combat.py::test_player_attack -x` | ❌ Wave 0 |
| COMB-02 | d20 + attack bonus vs AC | unit | `python -m pytest tests/test_combat.py::test_attack_resolution -x` | ❌ Wave 0 |
| COMB-03 | Damage on hit | unit | `python -m pytest tests/test_combat.py::test_damage_roll -x` | ❌ Wave 0 |
| COMB-04 | Enemy counter-attack | integration | `python -m pytest tests/test_combat.py::test_enemy_turn -x` | ❌ Wave 0 |
| COMB-05 | HP reduced, death at 0 | unit | `python -m pytest tests/test_combat.py::test_death_at_zero_hp -x` | ❌ Wave 0 |
| COMB-06 | Loot drops on death | unit | `python -m pytest tests/test_combat.py::test_loot_resolution -x` | ❌ Wave 0 |
| COMB-07 | Combat feedback display | manual | N/A — visual verification | N/A |
| COMB-08 | Max 2 enemies per encounter | integration | `python -m pytest tests/test_combat.py::test_max_two_enemies -x` | ❌ Wave 0 |

### Sampling Rate

- **Per task commit:** `python -m pytest tests/ -x -q`
- **Per wave merge:** `python -m pytest tests/ -v`
- **Phase gate:** Full suite green before `/gsd-verify-work`

### Wave 0 Gaps

- [ ] `tests/test_combat.py` — covers COMB-01 through COMB-08 (combat unit + integration tests)
- [ ] `tests/test_equipment.py` — covers AC calculation, weapon selection, starting equipment
- [ ] Framework install: `pip install pytest` — already available (9.0.3)

## Sources

### Primary (HIGH confidence)
- D&D SRD 5.2.1 (CC-BY 4.0) — Combat mechanics, armor rules, weapon stats, monster stat blocks
- Existing codebase `engine/rules_engine.py` — `attack_roll()`, `roll_dice()`, `get_modifier()` all verified implemented
- Existing codebase `engine/state_manager.py` — `PlayerState` dataclass verified with current fields
- Existing codebase `data/items.json` — Weapon and armor data verified (6 weapons, 3 armor, 2 potions)
- Existing codebase `data/monsters.json` — 6 monsters verified with ac, hp, attack_bonus, damage, cr fields
- Existing codebase `main.py` — `handle_attack()` stub verified at line 332

### Secondary (MEDIUM confidence)
- CONTEXT.md D-01 through D-16 — All decisions locked from user discussion session
- ARCHITECTURE.md combat system section — State machine pattern, component boundaries

### Tertiary (LOW confidence)
- Medium armor AC detection heuristic (A1) — No medium armor in current items.json, heuristic untested against actual data

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — All dependencies already installed and in use
- Architecture: HIGH — Existing patterns well-established, combat extends naturally
- Pitfalls: HIGH — All pitfalls identified from code analysis, not speculation
- D&D mechanics: HIGH — SRD 5.2.1 is authoritative source, well-documented

**Research date:** 2026-05-12
**Valid until:** 2026-06-12 (stable — D&D 5e SRD mechanics don't change)
