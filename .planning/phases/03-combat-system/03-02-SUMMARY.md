---
phase: 03-combat-system
plan: 02
subsystem: combat
tags: [combat, d20, loot, potions, opportunity-attacks, rich, pytest]

# Dependency graph
requires:
  - phase: 03-combat-system
    provides: "CombatSystem state machine with initiative and player attack (Plan 01)"
provides:
  - "Enemy turn resolution: each enemy independently attacks player with d20 + attack bonus"
  - "Loot drops: gold + items from monster loot_tables on enemy death"
  - "Opportunity attacks: fleeing triggers free attacks from living enemies"
  - "Potion use in combat: heal 2d4+2 with dice roll feedback"
  - "Combat status display: HP/AC for player and all enemies"
affects: [Phase 4 save/load, Phase 5 AI DM combat awareness]

# Tech tracking
tech-stack:
  added: [pytest]
  patterns: [enemy-turn-loop, loot-table-resolution, opportunity-attack-on-flee]

key-files:
  created:
    - engine/combat.py
    - engine/rules_engine.py
    - engine/state_manager.py
    - engine/formatter.py
    - tests/test_combat.py
    - tests/test_rules_engine.py
    - tests/test_state_manager.py
  modified:
    - main.py

key-decisions:
  - "calculate_ac: check heavy armor (stealth_disadvantage) before medium armor (AC >= 14) to avoid misclassification"
  - "Removed duplicate execute_player_attack call in handle_attack (Rule 1 bug fix)"

patterns-established:
  - "Enemy turn loop: iterate combatants, skip player and dead enemies, attack_roll vs player AC"
  - "Loot resolution: pure function resolve_loot(monster_data) returns (gold, item_ids)"
  - "Opportunity attack: single attack roll per living enemy, no recursive triggers"

requirements-completed: [COMB-04, COMB-06, COMB-07]

# Metrics
duration: 44s
completed: 2026-05-13
---

# Phase 3 Plan 02: Complete Combat Loop Summary

**Enemy counter-attacks, loot drops, potion use, opportunity attacks, and combat status UI — full combat system operational**

## Performance

- **Duration:** 44s
- **Started:** 2026-05-13T08:37:05Z
- **Completed:** 2026-05-13T08:37:49Z
- **Tasks:** 2
- **Files modified:** 8

## Accomplishments

- Enemy turns: each enemy independently attacks player with d20 + attack bonus vs AC
- Loot system: gold + random item drops from monster loot_tables on death
- Opportunity attacks: fleeing triggers free attack from each living enemy
- Potion use: "use 药水" heals 2d4+2 HP, potion removed from inventory
- Combat status UI: HP/AC displayed for player and all enemies after each round
- 17 combat tests covering AC, attacks, damage, loot, enemy turns, opportunity attacks

## Task Commits

Each task was committed atomically:

1. **Task 1: Enemy turns + loot resolution + opportunity attacks** - `3b731b3` (feat)
2. **Task 2: Full combat loop + potion use + combat UI** - `666c305` (feat)

## Files Created/Modified

- `engine/combat.py` - CombatSystem with execute_enemy_turns, execute_opportunity_attacks
- `engine/rules_engine.py` - Pure functions: resolve_loot, calculate_ac, damage_roll, attack_roll
- `engine/state_manager.py` - PlayerState dataclass with ac, attack_bonus, inventory
- `engine/formatter.py` - display_combat_status with HP/AC for all combatants
- `main.py` - Full combat loop, potion use, opportunity attacks on flee
- `tests/test_combat.py` - 17 combat system tests
- `tests/test_rules_engine.py` - Rules engine unit tests
- `tests/test_state_manager.py` - PlayerState unit tests

## Decisions Made

- **calculate_ac heavy armor fix:** Original code checked medium armor (AC >= 14) before heavy armor (stealth_disadvantage), causing heavy armor to fall through to the default case. Fixed by reordering: check heavy armor first.
- **Duplicate attack removal:** handle_attack had duplicate execute_player_attack calls causing double damage. Removed the duplicate block.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed calculate_ac heavy armor detection**
- **Found during:** Task 1 (test execution)
- **Issue:** Heavy armor (chain_mail, AC 16, stealth_disadvantage) returned AC 10 instead of 16 because the medium armor branch (`ac >= 14`) caught it first and the inner `stealth_disadvantage not in properties` check caused it to fall through to `10 + dex_mod`
- **Fix:** Reordered elif branches: check heavy armor (`stealth_disadvantage` in properties) before medium armor (`ac >= 14`)
- **Files modified:** engine/rules_engine.py
- **Verification:** test_calculate_ac_heavy_armor passes, full suite 88/88 green
- **Committed in:** 3b731b3 (Task 1 commit)

**2. [Rule 1 - Bug] Removed duplicate execute_player_attack in handle_attack**
- **Found during:** Task 2 (code review)
- **Issue:** handle_attack called execute_player_attack twice in succession, causing double damage application and duplicate feedback output
- **Fix:** Removed the duplicate block (lines 470-474 in original)
- **Files modified:** main.py
- **Verification:** Combat flow works correctly with single attack per round
- **Committed in:** 666c305 (Task 2 commit)

---

**Total deviations:** 2 auto-fixed (2 Rule 1 bugs)
**Impact on plan:** Both fixes essential for correctness. No scope creep.

## Issues Encountered

None — all tests pass after fixes.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Combat system fully operational: attack, enemy turns, loot, potions, opportunity attacks
- Ready for Phase 4 (save/load) which needs to serialize combat state
- 88 tests passing (17 new combat tests + 71 existing)

## Self-Check: PASSED

- All 7 key files verified on disk
- All 3 commits found in git log (3b731b3, 666c305, 6f4dcf3)
- 88 tests passing (17 new + 71 existing)

---
*Phase: 03-combat-system*
*Completed: 2026-05-13*
