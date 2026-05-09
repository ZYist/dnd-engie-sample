# DND Text Adventure Engine

## What This Is

A Python terminal-based interactive DND-style text adventure engine. Players input text commands in the terminal, and the program responds with narrative, ability checks, combat results, and state changes. Scenarios are loaded from YAML files, rules from JSON files. The first version is a fully playable solo text adventure with mock AI DM and RAG interfaces ready for future LLM integration. Designed for a D&D player who wants a solo terminal adventure experience in Chinese.

## Core Value

A playable, rules-driven DND text adventure engine where players can choose a scenario, explore rooms, fight enemies, make ability checks, and complete adventures — all through terminal text commands with D&D 5e SRD mechanics.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Python main.py entry point with main menu (new game, load save, random adventure, exit)
- [ ] 3 selectable scenarios: Blackstone Dungeon Escape, Misty Forest Missing Case, Abandoned Wizard Tower
- [ ] YAML-based scenario definitions in scenarios/ directory with rooms, exits, objects, enemies, checks, endings
- [ ] Player classes: Fighter, Ranger, Mage with D&D 5e ability scores
- [ ] Player attributes: name, class, level, HP, max_HP, 6 abilities, inventory, gold, current_room, flags
- [ ] d20 dice system: roll_d20(), roll_dice("1d6+2"), ability_check(), attack_roll()
- [ ] Simple combat system: attack, counter-attack, AC hit判断, HP reduction, enemy death drops
- [ ] Command parser with keyword matching: status, inventory, look, explore, move N/S/E/W, attack, use item, rest, help, save, quit
- [ ] dm/ directory with AI DM architecture: dm_engine.py, prompt_builder.py, response_parser.py
- [ ] knowledge/ directory with RAG architecture: ingest.py, chunker.py, retriever.py, vector_store.py
- [ ] Mock RAG retriever with interface design for future real vector DB replacement
- [ ] AI DM design: narrative suggestions only, cannot modify HP/gold/inventory, all state changes via rules_engine
- [ ] data/ directory: monsters.json, items.json, classes.json, spells.json, random_tables.json
- [ ] knowledge/sources/ directory for open-license text materials
- [ ] scripts/find_open_sources.py for recording available open knowledge sources
- [ ] README.md with install, run, add scenarios, add monsters/items, import rules, future LLM integration
- [ ] docs/sources.md recording all open-source references with license analysis
- [ ] Chinese language UI (menus, prompts, narrative text)
- [ ] Copyright compliance: only D&D SRD 5.1/5.2, Open5e, CC-BY/OGL/MIT sources

### Out of Scope

- Real LLM API integration — v1 uses mock AI DM, interface designed for future swap
- Real vector embeddings — v1 uses keyword-based mock retriever
- Natural language understanding — v1 uses keyword matching for command parsing
- Commercial D&D content — only open-license SRD content, original scenarios
- Multiplayer — single-player only
- GUI/graphics — terminal text only
- English language support — Chinese only for v1

## Context

- **Target user**: D&D player (solo use), familiar with D&D 5e mechanics
- **Language**: All UI text in Chinese
- **Terminal polish**: Functional — clean text output, clear prompts, no fancy formatting
- **Tech stack**: Python 3, PyYAML, standard library (minimal dependencies)
- **D&D rules basis**: SRD 5.1 (OGL 1.0a) and SRD 5.2 (CC-BY 4.0) as primary open sources
- **Scenarios are original**: Not copied from commercial modules

## Constraints

- **Copyright**: Only use explicitly open-licensed D&D/SRD materials. No PHB/DMG/MM content. Each source documented in docs/sources.md.
- **Language**: Chinese-only UI for v1
- **Dependencies**: Minimal — PyYAML for scenario loading, standard library for everything else
- **AI safety**: AI DM cannot modify game state directly; all mutations go through rules_engine.py
- **Architecture**: Modular design for future expansion into full AI tabletop tool

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| YAML for scenarios | Human-readable, easy to author new adventures | — Pending |
| JSON for rule data | Standard format, easy to extend | — Pending |
| Keyword matching for v1 | Simple, works for limited command set, NLP is future work | — Pending |
| Mock AI DM with JSON interface | Enables future LLM swap without refactoring core game loop | — Pending |
| Chinese-only UI | Target user is Chinese-speaking D&D player | — Pending |
| Original scenarios (not SRD adventures) | Avoids copyright issues, creative freedom | — Pending |
| rules_engine.py as sole state mutator | Prevents AI from corrupting game state | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-05-09 after initialization*
