# Phase 1: Foundation & Character System - Context

**Gathered:** 2026-05-09
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase delivers the core engine skeleton and player character creation system. At the end of this phase, a player can launch the game, see a Chinese main menu, create a character by choosing a class and assigning ability scores, view their character status, and roll dice with visible formula breakdowns. No world exploration, combat, or scenarios yet — just the foundation.

</domain>

<decisions>
## Implementation Decisions

### Character Creation Flow
- **D-01:** Ability scores use **Standard Array** [15, 14, 13, 12, 10, 8]. Player assigns each score to an ability interactively (one at a time). Balanced, predictable, D&D 5e standard.
- **D-02:** Player **types their name** freely when prompted ("请输入你的角色名字："). Personal, simple.
- **D-03:** Class selection shows **name + 1-2 sentence description + key ability scores**. Enough to make an informed choice without overwhelming detail.
- **D-04:** Ability score assignment is **interactive and step-by-step**. Show each ability one by one, player picks from remaining scores. Clear process, no confusion.
- **D-05:** Player starts at **level 3** for solo play balance (HP buffer per research findings).

### Claude's Discretion
- **Main menu design:** Claude decides — simple numbered list with Chinese labels. No ASCII art needed for functional polish level.
- **Dice display style:** Claude decides — show full formula breakdown (e.g., "1d20+3 = 17") with result. Color coding for nat 20/1 if Rich library supports it easily.
- **Data file content scope for Phase 1:** Claude decides — include the 3 classes and basic items needed for character creation. Full monsters/spells can come in Phase 2.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project Context
- `.planning/PROJECT.md` — Project vision, core value, constraints, key decisions
- `.planning/REQUIREMENTS.md` — 65 v1 requirements; Phase 1 covers CORE-01..05, PLAY-01..06, DICE-01..05 (16 total)
- `.planning/ROADMAP.md` — Phase 1 goal, success criteria, requirement mapping

### Research Findings
- `.planning/research/STACK.md` — Python 3.10+, PyYAML 6.0.3, Rich 15.0.0, prompt-toolkit 3.0.52
- `.planning/research/ARCHITECTURE.md` — Component boundaries, build order, data flow
- `.planning/research/PITFALLS.md` — YAML encoding (utf-8-sig), PyYAML type coercion, Chinese terminal rendering
- `.planning/research/FEATURES.md` — Table stakes features, Python `cmd` module recommendation

### D&D Content
- SRD 5.2.1 under CC-BY 4.0 — Primary content source for classes, abilities, mechanics

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- None — greenfield project, no existing code

### Established Patterns
- Command registry pattern (from research) — use dict of handler functions, not monolithic if/elif
- Centralized StateManager with dataclasses (from research) — single source of truth
- Stateless RulesEngine (from research) — pure functions for calculations

### Integration Points
- main.py entry point → game loop → command system → state management
- data/classes.json → character creation → PlayerState dataclass

</code_context>

<specifics>
## Specific Ideas

No specific requirements beyond what's captured in decisions above — open to standard approaches for menu layout, dice formatting, and project structure.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>

---

*Phase: 1-Foundation & Character System*
*Context gathered: 2026-05-09*
