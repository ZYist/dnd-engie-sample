# Phase 4: Persistence & Save System - Context

**Gathered:** 2026-05-13
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase delivers save/load functionality for the DND text adventure engine. At the end of this phase, a player can save their game progress to numbered slots, load a previous save from the main menu, and the game handles corrupted or incompatible save files gracefully. Save files use versioned JSON with atomic writes. The save system persists player state and scenario reference; world state is rebuilt from YAML on load (enemies respawn, rooms reset).

</domain>

<decisions>
## Implementation Decisions

### Save/Load UX
- **D-01:** Save is **in-game only** — player types `save`/`保存` during gameplay. Load is **main menu only** — option 2 on the main menu. Clean separation: save during play, load when launching.
- **D-02:** Load screen shows **numbered slots with details** — slot number, character name, class, level, scenario title, current room name, timestamp. Player picks by slot number.
- **D-03:** Slot selection uses **confirm overwrite** — player picks slot 1-5. If slot has existing data, confirm before overwriting. Standard, safe.
- **D-04:** Feedback is **brief confirmation** — save shows `已保存到存档X`, load shows brief message then resumes in current room. No full state re-display.

### Save File Content
- **D-05:** Save contains **PlayerState + scenario reference only** — player attributes (hp, max_hp, abilities, inventory, gold, flags, ac, attack_bonus, class_name, level), scenario_id, current_room. WorldModel is rebuilt from YAML on load.
- **D-06:** **Enemies respawn on load** — no tracking of killed enemies in flags. World state resets to YAML defaults. Simple, no event system needed.
- **D-07:** Metadata includes **standard fields** — timestamp (ISO format), schema version (integer), player name, class_name, level, scenario title, current_room display name. Enough for load screen display.
- **D-08:** Ending state handled by **player.flags** — ending flags persist in save, loading a completed save replays ending text when conditions are checked.

### Error Handling
- **D-09:** Corrupted JSON shows **error message, treat as empty** — display `存档X损坏，无法读取` and list slot as empty. Player can overwrite with new save.
- **D-10:** Missing required fields use **default fallback** — fill missing fields with sensible defaults (hp=max_hp, empty inventory, gold=0, etc.). Player loses some progress but game works.
- **D-11:** Version mismatch uses **best-effort load** — attempt to load anyway, missing fields from newer schema get defaults. Works for additive changes.
- **D-12:** saves/ directory **auto-created on save** — create directory silently when saving if it doesn't exist.

### Save File Organization
- **D-13:** File naming is **save_N.json** — save_1.json through save_5.json in saves/ directory.
- **D-14:** **5 save slots** — fixed, simple, sufficient for solo play.
- **D-15:** Schema version uses **integer format** — 1, 2, 3. Increment on breaking changes. Easy to compare.
- **D-16:** File encoding is **utf-8-sig** (with BOM) — consistent with YAML scenario loading pattern from Phase 2.

### Agent's Discretion
- **Save slot display order:** Claude decides — show slots 1-5 in order, empty slots marked as `空存档位`.
- **Atomic write implementation:** Claude decides — write to temp file (save_N.json.tmp), then os.replace() to final name. Standard pattern.
- **Load screen input validation:** Claude decides — reject non-numeric input, reject slot numbers outside 1-5 range.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project Context
- `.planning/PROJECT.md` — Project vision, core value, constraints, key decisions
- `.planning/REQUIREMENTS.md` — 65 v1 requirements; Phase 4 covers SAVE-01..05 (5 total)
- `.planning/ROADMAP.md` — Phase 4 goal, success criteria, requirement mapping

### Prior Phase Context
- `.planning/phases/01-foundation-character-system/01-CONTEXT.md` — Phase 1 decisions (character creation, PlayerState dataclass, Standard Array)
- `.planning/phases/02-world-navigation-scenarios/02-CONTEXT.md` — Phase 2 decisions (YAML scenarios, command parser, flag-based endings)
- `.planning/phases/03-combat-system/03-CONTEXT.md` — Phase 3 decisions (combat state, equipment, loot)

### Existing Code
- `engine/state_manager.py` — PlayerState dataclass with to_dict() method (line 41-43), all fields ready for serialization
- `engine/world_model.py` — WorldModel, Room, RoomEnemy dataclasses; scenario_data dict available for rebuild
- `main.py` — handle_save() stub at line 565-567, handle_look() at line 235 for load display, main() at line 636 for menu option 2
- `engine/scenario_loader.py` — load_all_scenarios() for finding scenario by ID on load

### D&D Content
- SRD 5.2.1 under CC-BY 4.0 — Primary content source

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `PlayerState.to_dict()` — already implemented, returns asdict(self). Ready for JSON serialization.
- `PlayerState` dataclass — all fields (name, class_name, level, hp, max_hp, ac, attack_bonus, abilities, inventory, gold, current_room, flags) are JSON-serializable types.
- `load_all_scenarios()` in scenario_loader.py — can be used to find scenario by ID when loading.
- `WorldModel.__init__(scenario_data)` — rebuilds world from scenario dict. Used on load to reconstruct rooms.
- `COMMANDS` dict in main.py — save/保存 already registered, handler has 4-arg signature.
- `display_character_sheet()` — ready for load feedback display.

### Established Patterns
- 4-argument command handler signature — (console, player, args, world_model)
- Chinese-first UI with English aliases — save/保存, load/读取
- Rich Console for all output — use console.print() with markup
- JSON data loading with utf-8 encoding — existing pattern in load_classes(), load_items()
- Flag-based state tracking — player.flags dict for persistent state

### Integration Points
- `main.py:handle_save()` — currently stubbed, needs full implementation
- `main.py:main()` — option 2 (Load game) currently shows MSG_NOT_IMPLEMENTED, needs load flow
- `main.py:game_loop()` — save command integrates here, needs to capture full game state
- `engine/state_manager.py` — add from_dict() classmethod for deserialization
- New directory: `saves/` — auto-created, contains save_1.json through save_5.json

</code_context>

<specifics>
## Specific Ideas

No specific requirements beyond what's captured in decisions above — standard save/load UX with numbered slots, JSON files, and graceful error handling.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>

---

*Phase: 4-Persistence & Save System*
*Context gathered: 2026-05-13*
