# Requirements: DND Text Adventure Engine

**Defined:** 2026-05-09
**Core Value:** A playable, rules-driven DND text adventure engine where players can choose a scenario, explore rooms, fight enemies, make ability checks, and complete adventures — all through terminal text commands with D&D 5e SRD mechanics.

## v1 Requirements

### Core Engine

- [ ] **CORE-01**: main.py entry point displays main menu with options: new game, load save, random adventure, exit
- [ ] **CORE-02**: New game displays selectable scenario list (Blackstone Dungeon, Misty Forest, Wizard Tower)
- [ ] **CORE-03**: Game loop follows input-parse-execute-render cycle with command registry pattern
- [ ] **CORE-04**: All UI text is in Chinese (menus, prompts, narrative, error messages)
- [ ] **CORE-05**: Terminal output uses functional formatting (clean text, clear prompts, no fancy formatting)

### Player System

- [ ] **PLAY-01**: Player can choose from 3 classes: Fighter (战士), Ranger (游侠), Mage (法师)
- [ ] **PLAY-02**: Player attributes include: name, class_name, level, hp, max_hp, strength, dexterity, constitution, intelligence, wisdom, charisma, inventory, gold, current_room, flags
- [ ] **PLAY-03**: Player creation sets class-specific ability scores from D&D 5e SRD
- [ ] **PLAY-04**: Player can view character status (all attributes, HP, class, level)
- [ ] **PLAY-05**: Player can view inventory contents with item descriptions
- [ ] **PLAY-06**: Player starts at level 3 for solo play balance (HP buffer)

### Dice System

- [ ] **DICE-01**: roll_d20() returns random 1-20 with display
- [ ] **DICE-02**: roll_dice("1d6+2") parses standard dice notation and returns result
- [ ] **DICE-03**: ability_check(ability, dc) performs d20 + ability modifier vs DC
- [ ] **DICE-04**: attack_roll(attacker, target) performs d20 + attack bonus vs target AC
- [ ] **DICE-05**: Dice roll results are displayed to player with formula breakdown

### World Model

- [ ] **WRLD-01**: Scenarios load from YAML files in scenarios/ directory with utf-8-sig encoding
- [ ] **WRLD-02**: Each scenario contains: id, title, intro, level_range, estimated_minutes, starting_room, rooms, exits, objects, enemies, checks, ending conditions
- [ ] **WRLD-03**: Rooms have: id, name, description, exits (N/S/E/W), objects, enemies, checks
- [ ] **WRLD-04**: Player can move between rooms via compass directions (north/south/east/west)
- [ ] **WRLD-05**: Player can look at current room to see description, exits, objects, enemies
- [ ] **WRLD-06**: Player can explore current room to discover hidden details (requires ability check)
- [ ] **WRLD-07**: Exit validation at load time ensures all exits reference valid rooms

### Combat System

- [ ] **COMB-01**: Player can attack enemies in current room
- [ ] **COMB-02**: Combat uses d20 + attack bonus vs target AC to determine hit
- [ ] **COMB-03**: Hit deals damage based on weapon/spell (dice roll)
- [ ] **COMB-04**: Enemies counter-attack on their turn with same d20 mechanics
- [ ] **COMB-05**: HP is reduced by damage; at 0 HP, entity dies
- [ ] **COMB-06**: Enemy death drops items or gold into room
- [ ] **COMB-07**: Combat feedback shows each roll, hit/miss, damage dealt, remaining HP
- [ ] **COMB-08**: Solo play balance: max 2 enemies per encounter, scaled for single player

### Command System

- [ ] **CMD-01**: Command parser uses keyword matching with Chinese verb mapping
- [ ] **CMD-02**: Supported commands: status (状态), inventory (背包), look (查看), explore (探索), move (移动), attack (攻击), use (使用), rest (休息), help (帮助), save (保存), quit (退出)
- [ ] **CMD-03**: Parser handles synonyms (e.g., 北/north/北边 all map to move north)
- [ ] **CMD-04**: Parser provides clear error messages for unrecognized commands
- [ ] **CMD-05**: Help command lists all available commands with descriptions

### Scenario Content

- [ ] **SCEN-01**: "Blackstone Dungeon Escape" (黑石地牢逃脱) — combat and escape focused scenario
- [ ] **SCEN-02**: "Misty Forest Missing Case" (雾林失踪案) — investigation and perception checks focused
- [ ] **SCEN-03**: "Abandoned Wizard Tower" (废弃法师塔) — traps and magic items focused
- [ ] **SCEN-04**: Each scenario has multiple rooms, enemies, objects, ability checks, and ending conditions
- [ ] **SCEN-05**: Random adventure option selects a random scenario

### Save System

- [ ] **SAVE-01**: Player can save game state to JSON file with versioned schema
- [ ] **SAVE-02**: Save uses atomic writes (write to temp, then rename) to prevent corruption
- [ ] **SAVE-03**: Player can load from saved game
- [ ] **SAVE-04**: Save file includes: player state, current room, scenario state, flags, timestamp
- [ ] **SAVE-05**: Multiple save slots supported

### Game Data

- [ ] **DATA-01**: data/monsters.json contains SRD 5.2.1 monsters with stat blocks (name, AC, HP, attacks, CR)
- [ ] **DATA-02**: data/items.json contains weapons, armor, potions, and misc items with properties
- [ ] **DATA-03**: data/classes.json contains Fighter, Ranger, Mage with hit dice, proficiencies, features
- [ ] **DATA-04**: data/spells.json contains SRD spells for Mage class (name, level, school, casting time, range, components, duration, description)
- [ ] **DATA-05**: data/random_tables.json contains random encounter and loot tables
- [ ] **DATA-06**: All data files use SRD 5.2.1 content only (CC-BY 4.0 compliant)

### AI DM Architecture

- [ ] **AIDM-01**: dm/dm_engine.py defines abstract DMEngine interface (ABC) with generate_narrative() method
- [ ] **AIDM-02**: dm/prompt_builder.py constructs context prompts from game state for AI consumption
- [ ] **AIDM-03**: dm/response_parser.py parses AI responses in JSON format
- [ ] **AIDM-04**: Mock DM implementation uses template-based narrative generation
- [ ] **AIDM-05**: AI DM can only produce narrative text — cannot modify HP, gold, inventory, or any game state
- [ ] **AIDM-06**: All game state mutations go through rules_engine.py exclusively
- [ ] **AIDM-07**: AI responses designed as JSON format for future programmatic parsing

### RAG Architecture

- [ ] **RAG-01**: knowledge/ingest.py reads local txt/md/json/yaml files
- [ ] **RAG-02**: knowledge/chunker.py splits documents into semantic chunks
- [ ] **RAG-03**: knowledge/retriever.py defines abstract Retriever interface with retrieve(query, top_k) method
- [ ] **RAG-04**: knowledge/vector_store.py defines abstract VectorStore interface
- [ ] **RAG-05**: Mock retriever uses keyword-based search (no real embeddings)
- [ ] **RAG-06**: knowledge/sources/ directory exists for future open-license text materials
- [ ] **RAG-07**: Interface design allows future swap to real vector database without refactoring

### Documentation

- [ ] **DOCS-01**: README.md explains installation, running, adding scenarios, adding monsters/items, importing rules, future LLM integration
- [ ] **DOCS-02**: docs/sources.md records all open-source references with license analysis
- [ ] **DOCS-03**: scripts/find_open_sources.py assists in recording available open knowledge sources
- [ ] **DOCS-04**: Each external source documented with: name, URL, license, allowed use, suitability

### Copyright Compliance

- [ ] **COPY-01**: Only D&D SRD 5.2.1 (CC-BY 4.0) content used — no PHB/DMG/MM content
- [ ] **COPY-02**: Product Identity monsters excluded (Beholder, Mind Flayer, Displacer Beast, etc.)
- [ ] **COPY-03**: Original scenarios — not copied from commercial adventure modules
- [ ] **COPY-04**: All game content (scenarios, NPC names, plot) is original creation
- [ ] **COPY-05**: CC-BY 4.0 attribution included in README

## v2 Requirements

### D&D Depth

- **DEEP-01**: Spell system with spell slots and casting for Mage class
- **DEEP-02**: Rest mechanics (short rest / long rest) with resource recovery
- **DEEP-03**: XP and leveling system with class feature unlocks
- **DEEP-04**: Loot and equipment upgrade system
- **DEEP-05**: Quest/flag tracking for multi-objective scenarios
- **DEEP-06**: Random encounter tables
- **DEEP-07**: Traps, locked doors, hidden rooms with ability checks
- **DEEP-08**: Multiple endings per scenario based on player choices

### AI Integration

- **AI-01**: Real LLM API integration for AI DM (swap mock for real implementation)
- **AI-02**: Real vector database for RAG (swap mock for real implementation)
- **AI-03**: D&D SRD knowledge base indexed in vector store
- **AI-04**: Context-aware narrative generation based on game state

### Polish

- **POL-01**: ANSI color formatting for terminal output
- **POL-02**: Dice roll ASCII art display
- **POL-03**: Adventure log recording player actions
- **POL-04**: Typewriter effect for narrative text
- **POL-05**: Mini-map display for explored rooms

## Out of Scope

| Feature | Reason |
|---------|--------|
| Real LLM API integration | v1 uses mock AI DM; interface designed for future swap |
| Real vector embeddings | v1 uses keyword-based mock retriever |
| Natural language understanding | v1 uses keyword matching; NLP is future work |
| Commercial D&D content | Only open-license SRD content; avoids copyright issues |
| Multiplayer | Single-player only |
| GUI/graphics | Terminal text only |
| English language support | Chinese only for v1 |
| Feats and multiclassing | Complexity not justified for v1 |
| Procedural dungeon generation | v1 uses hand-crafted scenarios |
| Shop/economy system | Not core to text adventure experience |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| CORE-01 | Phase 1 | Pending |
| CORE-02 | Phase 1 | Pending |
| CORE-03 | Phase 1 | Pending |
| CORE-04 | Phase 1 | Pending |
| CORE-05 | Phase 1 | Pending |
| PLAY-01 | Phase 1 | Pending |
| PLAY-02 | Phase 1 | Pending |
| PLAY-03 | Phase 1 | Pending |
| PLAY-04 | Phase 1 | Pending |
| PLAY-05 | Phase 1 | Pending |
| PLAY-06 | Phase 1 | Pending |
| DICE-01 | Phase 1 | Pending |
| DICE-02 | Phase 1 | Pending |
| DICE-03 | Phase 1 | Pending |
| DICE-04 | Phase 1 | Pending |
| DICE-05 | Phase 1 | Pending |
| WRLD-01 | Phase 2 | Pending |
| WRLD-02 | Phase 2 | Pending |
| WRLD-03 | Phase 2 | Pending |
| WRLD-04 | Phase 2 | Pending |
| WRLD-05 | Phase 2 | Pending |
| WRLD-06 | Phase 2 | Pending |
| WRLD-07 | Phase 2 | Pending |
| COMB-01 | Phase 3 | Pending |
| COMB-02 | Phase 3 | Pending |
| COMB-03 | Phase 3 | Pending |
| COMB-04 | Phase 3 | Pending |
| COMB-05 | Phase 3 | Pending |
| COMB-06 | Phase 3 | Pending |
| COMB-07 | Phase 3 | Pending |
| COMB-08 | Phase 3 | Pending |
| CMD-01 | Phase 2 | Pending |
| CMD-02 | Phase 2 | Pending |
| CMD-03 | Phase 2 | Pending |
| CMD-04 | Phase 2 | Pending |
| CMD-05 | Phase 2 | Pending |
| SCEN-01 | Phase 2 | Pending |
| SCEN-02 | Phase 2 | Pending |
| SCEN-03 | Phase 2 | Pending |
| SCEN-04 | Phase 2 | Pending |
| SCEN-05 | Phase 2 | Pending |
| SAVE-01 | Phase 4 | Pending |
| SAVE-02 | Phase 4 | Pending |
| SAVE-03 | Phase 4 | Pending |
| SAVE-04 | Phase 4 | Pending |
| SAVE-05 | Phase 4 | Pending |
| DATA-01 | Phase 2 | Pending |
| DATA-02 | Phase 2 | Pending |
| DATA-03 | Phase 2 | Pending |
| DATA-04 | Phase 2 | Pending |
| DATA-05 | Phase 2 | Pending |
| DATA-06 | Phase 2 | Pending |
| AIDM-01 | Phase 5 | Pending |
| AIDM-02 | Phase 5 | Pending |
| AIDM-03 | Phase 5 | Pending |
| AIDM-04 | Phase 5 | Pending |
| AIDM-05 | Phase 5 | Pending |
| AIDM-06 | Phase 5 | Pending |
| AIDM-07 | Phase 5 | Pending |
| RAG-01 | Phase 5 | Pending |
| RAG-02 | Phase 5 | Pending |
| RAG-03 | Phase 5 | Pending |
| RAG-04 | Phase 5 | Pending |
| RAG-05 | Phase 5 | Pending |
| RAG-06 | Phase 5 | Pending |
| RAG-07 | Phase 5 | Pending |
| DOCS-01 | Phase 6 | Pending |
| DOCS-02 | Phase 6 | Pending |
| DOCS-03 | Phase 6 | Pending |
| DOCS-04 | Phase 6 | Pending |
| COPY-01 | Phase 6 | Pending |
| COPY-02 | Phase 6 | Pending |
| COPY-03 | Phase 6 | Pending |
| COPY-04 | Phase 6 | Pending |
| COPY-05 | Phase 6 | Pending |

**Coverage:**
- v1 requirements: 65 total
- Mapped to phases: 65
- Unmapped: 0

---
*Requirements defined: 2026-05-09*
*Last updated: 2026-05-09 after roadmap creation*
