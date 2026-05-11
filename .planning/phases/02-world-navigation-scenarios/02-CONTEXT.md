# Phase 2: World, Navigation & Scenarios - Context

**Gathered:** 2026-05-11
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase delivers the world exploration system: YAML scenario loading, room model with exits/objects/enemies, compass-based navigation, look/explore commands, full command parser with Chinese synonyms, all game data files (monsters, items, spells, random tables), and 3 playable scenarios. At the end of this phase, a player can select a scenario, navigate rooms, discover hidden details, and use all game commands. No combat resolution yet (attack stubs only) — that's Phase 3.

</domain>

<decisions>
## Implementation Decisions

### YAML Scenario Structure
- **D-01:** Inline definitions — enemies and objects defined directly in each room's YAML. Self-contained scenarios, easy to author. Acceptable duplication for 3 scenarios.
- **D-02:** Flat rooms list structure — `rooms: [{id: entrance, name: ..., description: ..., exits: {north: hallway}, objects: [...], enemies: [...], checks: [...]}]`. Simple, readable, author-friendly.
- **D-03:** Flag-based ending condition triggers — `endings: [{condition: 'flag:escaped_dungeon', text: '...'}]`. Player actions set flags, engine checks after each action.
- **D-04:** Full scenario metadata — id, title, intro (Chinese narrative), level_range, estimated_minutes, starting_room, author, tags. Rich info for scenario selection menu.

### Look vs Explore Behavior
- **D-05:** `look` (查看) shows visible content only — room name, description, visible exits, visible objects, visible enemies. `explore` (探索) triggers ability check to find hidden objects/details. Clear D&D-faithful separation.
- **D-06:** Per-room ability specified in YAML for explore checks — each room defines which ability (e.g., Wisdom/Perception for traps, Intelligence/Investigation for hidden items). Most D&D-faithful approach.
- **D-07:** Generic "nothing found" message on explore failure — "你仔细搜索了一番，但没有发现任何异常。" Player can try again.
- **D-08:** Unlimited explore retries — player can explore again after failure, each attempt re-rolls. No state tracking needed.

### Command Parser Design
- **D-09:** Curated synonym list — 2-3 synonyms per command (e.g., 查看/看/look). Cover common ways players might type. Easy to maintain.
- **D-10:** Accept multiple direction forms — `北`/`north`/`北边`/`go north`/`去北边` all work. Direction parsed from both standalone and verb+direction forms.
- **D-11:** Suggest closest match on unrecognized commands — "未知命令: 看看。你是不是想输入「查看」？" Friendly, helps Chinese input variations.
- **D-12:** Full command set for Phase 2 — add look/查看, explore/探索, move/移动, attack/攻击, use/使用, rest/休息, save/保存 to existing status, inventory, roll, check, help, quit. Attack/use/rest are stubs that print "尚未实现" for now.

### Data File Scope
- **D-13:** All 6 data files created in Phase 2 — monsters.json, items.json, classes.json (update), spells.json, random_tables.json. All SRD 5.2.1 content.
- **D-14:** Scenario-sufficient scale — 5-8 monsters, 10-15 items, 6-8 spells, 3-4 random tables. Enough to support the 3 scenarios. Can expand later.
- **D-15:** Add spell list to Mage class in classes.json — Mage gets a spells list referencing spells.json. Sets up Phase 3 spellcasting.
- **D-16:** Random tables include encounter tables (by scenario) and loot tables (by enemy CR). Supports "random adventure" feature and combat rewards.

### Claude's Discretion
- **Room exit validation:** Claude decides — validate at load time that all exit targets exist (per WRLD-07). Log warnings for broken exits, don't crash.
- **Scenario selection menu:** Claude decides — numbered list showing title + intro snippet. Simple, consistent with main menu style.
- **Hidden content visibility:** Claude decides — hidden objects/details marked with a flag in YAML. After successful explore, they become visible in subsequent look commands.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project Context
- `.planning/PROJECT.md` — Project vision, core value, constraints, key decisions
- `.planning/REQUIREMENTS.md` — 65 v1 requirements; Phase 2 covers WRLD-01..07, CMD-01..05, SCEN-01..05, DATA-01..06 (23 total)
- `.planning/ROADMAP.md` — Phase 2 goal, success criteria, requirement mapping

### Prior Phase Context
- `.planning/phases/01-foundation-character-system/01-CONTEXT.md` — Phase 1 decisions (character creation flow, Standard Array, level 3 start)

### Research Findings
- `.planning/research/STACK.md` — Python 3.10+, PyYAML 6.0.3, Rich 15.0.0, prompt-toolkit 3.0.52
- `.planning/research/ARCHITECTURE.md` — Component boundaries, build order, data flow
- `.planning/research/PITFALLS.md` — YAML encoding (utf-8-sig), PyYAML type coercion, Chinese terminal rendering
- `.planning/research/FEATURES.md` — Table stakes features, Python `cmd` module recommendation

### Existing Code
- `main.py` — Entry point, main menu, character creation, game loop, command registry
- `engine/rules_engine.py` — Pure functions: roll_d20, roll_dice, ability_check, attack_roll
- `engine/state_manager.py` — PlayerState dataclass with current_room and flags fields
- `engine/formatter.py` — Rich display functions, ABILITY_NAMES_CN mapping
- `data/classes.json` — Fighter, Ranger, Mage class definitions

### D&D Content
- SRD 5.2.1 under CC-BY 4.0 — Primary content source for monsters, items, spells

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `PlayerState` dataclass — already has `current_room: str` and `flags: dict` fields ready for room tracking and flag-based endings
- `COMMANDS` dict in main.py — command registry pattern ready for new commands
- `ABILITY_NAMES_CN` in formatter.py — ability name mapping ready for explore checks
- `ability_check()` in rules_engine.py — ready for explore skill checks
- `data/classes.json` — existing class data, just needs spells field for Mage

### Established Patterns
- Command registry pattern — dict mapping verb strings to handler functions
- Handler signature — `handler(console, player, args)` returning None or "quit"
- Rich Console for all output — use `console.print()` with markup
- Chinese-first with English aliases — each command has CN + EN variant

### Integration Points
- `main.py:COMMANDS` dict — add new command handlers here
- `main.py:game_loop()` — command parsing and dispatch already works
- `main.py:main()` — scenario selection menu goes here (options 1 and 3)
- `data/classes.json` — update Mage class with spells list
- New files: `scenarios/*.yaml`, `data/monsters.json`, `data/items.json`, `data/spells.json`, `data/random_tables.json`

</code_context>

<specifics>
## Specific Ideas

No specific requirements beyond what's captured in decisions above — open to standard approaches for YAML structure, room descriptions, and scenario narrative style.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>

---

*Phase: 2-World, Navigation & Scenarios*
*Context gathered: 2026-05-11*
