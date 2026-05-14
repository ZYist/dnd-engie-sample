# Roadmap: DND Text Adventure Engine

## Overview

A Python terminal-based DND text adventure engine built in 6 phases. Each phase delivers a playable vertical slice: from bare-bones character creation and dice rolling, through world exploration and combat, to save/load persistence and AI DM architecture. The journey goes from "launch and create a character" to "play a full adventure with combat, save your progress, and experience AI-generated narrative."

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Foundation & Character System** - Core engine, player creation, dice system, basic menus
- [x] **Phase 2: World, Navigation & Scenarios** - Room exploration, scenario loading, command parser, game data files
- [x] **Phase 3: Combat System** - D&D 5e combat with attack rolls, damage, enemy AI, loot drops
- [x] **Phase 4: Persistence & Save System** - Save/load with multiple slots, atomic writes, versioned schema
- [ ] **Phase 5: AI DM & RAG Architecture** - Mock AI DM narrative layer, RAG knowledge retrieval interfaces
- [ ] **Phase 6: Documentation & Copyright Compliance** - README, sources docs, SRD-only compliance verification

## Phase Details

### Phase 1: Foundation & Character System
**Goal**: Player can launch the game, create a character, roll dice, and interact with the core engine
**Mode:** mvp
**Depends on**: Nothing (first phase)
**Requirements**: CORE-01, CORE-02, CORE-03, CORE-04, CORE-05, PLAY-01, PLAY-02, PLAY-03, PLAY-04, PLAY-05, PLAY-06, DICE-01, DICE-02, DICE-03, DICE-04, DICE-05
**Success Criteria** (what must be TRUE):
  1. Player launches game and sees Chinese main menu with options: new game, load save, random adventure, exit
  2. Player creates a character by choosing class (Fighter/Ranger/Mage) with D&D 5e SRD ability scores at level 3
  3. Player views character status showing all attributes, HP, class, level, and inventory contents
  4. Player rolls dice with visible formula breakdown (e.g., "1d20+3 = 17")
  5. Player performs ability check (d20 + modifier vs DC) with clear pass/fail result displayed
**Plans**: 3 plans

Plans:
- [x] 01-01-PLAN.md -- Walking skeleton: Chinese main menu, project setup, requirements.txt
- [x] 01-02-PLAN.md -- Character creation: PlayerState, class data, ability score assignment, character sheet display
- [x] 01-03-PLAN.md -- Dice system + game loop: roll_d20, roll_dice, ability_check, attack_roll, command registry

**Note:** CORE-02 (scenario list) deferred to Phase 2 -- scenarios are Phase 2 content, and the scenarios/ directory is a Phase 2 deliverable.

### Phase 2: World, Navigation & Scenarios
**Goal**: Player can select a scenario, explore interconnected rooms, discover hidden details, and use all game commands
**Mode:** mvp
**Depends on**: Phase 1
**Requirements**: WRLD-01, WRLD-02, WRLD-03, WRLD-04, WRLD-05, WRLD-06, WRLD-07, CMD-01, CMD-02, CMD-03, CMD-04, CMD-05, SCEN-01, SCEN-02, SCEN-03, SCEN-04, SCEN-05, DATA-01, DATA-02, DATA-03, DATA-04, DATA-05, DATA-06
**Success Criteria** (what must be TRUE):
  1. Player selects from 3 scenarios (Blackstone Dungeon, Misty Forest, Wizard Tower) or picks random adventure
  2. Player navigates between rooms using compass directions and sees room descriptions with exits, objects, and enemies
  3. Player explores rooms to discover hidden details that require ability checks to reveal
  4. Player uses all commands (status, inventory, look, explore, move, attack, use, rest, help, save, quit) with Chinese synonyms recognized
  5. Player gets clear error messages for unrecognized commands and help listing all available commands
**Plans**: 3 plans

Plans:
**Wave 1**
- [x] 02-01-PLAN.md — Engine core: scenario loader, world model, command parser + Blackstone Dungeon scenario

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 02-02-PLAN.md — Game data: SRD monsters, items, spells, random tables, classes update

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 02-03-PLAN.md — Main.py integration: scenario selection, command handlers, remaining scenarios

### Phase 3: Combat System
**Goal**: Player can fight enemies using D&D 5e combat mechanics with full feedback
**Mode:** mvp
**Depends on**: Phase 2
**Requirements**: COMB-01, COMB-02, COMB-03, COMB-04, COMB-05, COMB-06, COMB-07, COMB-08
**Success Criteria** (what must be TRUE):
  1. Player attacks enemies with d20 + attack bonus vs AC, sees hit/miss result and damage dealt
  2. Enemies counter-attack on their turn using the same d20 mechanics
  3. Enemy death drops items or gold into the room, player can pick them up
  4. Combat feedback shows each roll, hit/miss, damage dealt, and remaining HP for both player and enemy
  5. Encounters are balanced for solo play with max 2 enemies per encounter
**Plans**: 2 plans

Plans:
**Wave 1**
- [x] 03-01-PLAN.md — Combat attack loop: combat module, AC/attack/damage calculations, starting equipment, player attacks enemy

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 03-02-PLAN.md — Full combat: enemy counter-attacks, loot drops, opportunity attacks, potion use, combat UI

### Phase 4: Persistence & Save System
**Goal**: Player can save and load game progress across multiple slots with data-driven game content
**Mode:** mvp
**Depends on**: Phase 3
**Requirements**: SAVE-01, SAVE-02, SAVE-03, SAVE-04, SAVE-05
**Success Criteria** (what must be TRUE):
  1. Player saves game and later resumes from exact state (current room, HP, inventory, flags, scenario progress)
  2. Multiple save slots work independently without overwriting each other
  3. Save files use versioned JSON schema with atomic writes (temp file then rename)
  4. Load game option on main menu lists available saves with timestamps
  5. Corrupted or missing save files produce clear error messages without crashing
**Plans**: 2 plans

Plans:
**Wave 1**
- [x] 04-01-PLAN.md — Save system: save_manager.py, PlayerState.from_dict(), handle_save() with slot selection

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 04-02-PLAN.md — Load system: load_game(), menu option 2 load flow, error handling

### Phase 5: AI DM & RAG Architecture
**Goal**: Game has AI DM narrative layer and RAG knowledge retrieval interfaces ready for future LLM integration
**Mode:** mvp
**Depends on**: Phase 4
**Requirements**: AIDM-01, AIDM-02, AIDM-03, AIDM-04, AIDM-05, AIDM-06, AIDM-07, RAG-01, RAG-02, RAG-03, RAG-04, RAG-05, RAG-06, RAG-07
**Success Criteria** (what must be TRUE):
  1. AI DM produces narrative text after player actions using mock/template-based generation
  2. AI DM cannot modify HP, gold, inventory, or any game state -- all mutations go through rules_engine.py
  3. RAG mock retriever returns relevant lore chunks from knowledge base using keyword search
  4. All AI DM and RAG interfaces are abstract (ABC) with mock implementations, ready for future real LLM/vector DB swap
  5. knowledge/sources/ directory exists and is ready for future open-license text materials
**Plans**: 3 plans

Plans:
**Wave 1**
- [ ] 05-01-PLAN.md — DM engine core: DMEngine ABC, PromptBuilder, ResponseParser, MockDM, YAML templates
- [ ] 05-03-PLAN.md — RAG architecture: Retriever/VectorStore ABCs, Ingest, Chunker, MockRetriever, sources directory

**Wave 2** *(blocked on Wave 1 completion)*
- [ ] 05-02-PLAN.md — Game loop integration: wire DM into game_loop, narrative-first output, SYSTEM_COMMANDS exclusion

### Phase 6: Documentation & Copyright Compliance
**Goal**: Project is fully documented and verified copyright-compliant for SRD 5.2.1 content
**Mode:** mvp
**Depends on**: Phase 5
**Requirements**: DOCS-01, DOCS-02, DOCS-03, DOCS-04, COPY-01, COPY-02, COPY-03, COPY-04, COPY-05
**Success Criteria** (what must be TRUE):
  1. README.md explains installation, running, adding scenarios, adding monsters/items, importing rules, future LLM integration
  2. docs/sources.md lists all open-source references with license analysis and allowed use
  3. scripts/find_open_sources.py runs and assists in recording available open knowledge sources
  4. Only SRD 5.2.1 (CC-BY 4.0) content is used -- no Product Identity monsters (Beholder, Mind Flayer, etc.)
  5. All scenarios, NPC names, and plot content are original creations with CC-BY 4.0 attribution in README
**Plans**: TBD

Plans:
- [ ] 06-01: TBD
- [ ] 06-02: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4 -> 5 -> 6

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Foundation & Character System | 3/3 | Complete | 2026-05-09 |
| 2. World, Navigation & Scenarios | 3/3 | Complete | 2026-05-11 |
| 3. Combat System | 2/2 | Complete | 2026-05-13 |
| 4. Persistence & Save System | 2/2 | Complete | 2026-05-13 |
| 5. AI DM & RAG Architecture | 0/3 | Not started | - |
| 6. Documentation & Copyright Compliance | 0/2 | Not started | - |
