# Feature Landscape

**Domain:** Python terminal-based DND text adventure engine (solo play, Chinese UI)
**Researched:** 2026-05-09
**Sources:** Zork/Infocom design analysis, Fighting Fantasy gamebooks, ChoiceScript/Twine IF patterns, Ironsworn solo RPG, Evennia MUD engine, Python `cmd` module docs, roguelike design patterns, Open5e SRD content

## Table Stakes

Features users expect from a DND text adventure. Missing any of these makes the product feel incomplete or broken.

### Core Game Loop

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Room-based navigation with exits | Foundation of all text adventures since Colossal Cave. Players expect to move between described locations. | Low | Compass directions (N/S/E/W) or named exits. YAML rooms with `exits` dict already planned. |
| Room description on entry | Zork's "LOOK" is the most fundamental text adventure command. Rooms without descriptions feel empty. | Low | Show description on first visit, abbreviated on re-entry. Include visible items/exits. |
| Look / examine command | Players expect to inspect surroundings and objects. Infocom's parser supported `EXAMINE [object]` as core interaction. | Low | `look` for room, `examine <target>` for objects/items/NPCs. |
| Inventory management | Fighting Fantasy, Zork, every CRPG -- players must see what they carry. Weight/encumbrance optional for v1. | Low | `inventory` / `i` command. List items with brief descriptions. |
| Item pickup and use | Core interaction loop: find item, take item, use item at right place/time. Zork's trophy case mechanic. | Med | `take <item>`, `use <item>`, `drop <item>`. Items must have use effects defined in YAML. |
| Combat system | D&D without combat is not D&D. d20 + modifier vs AC is the core loop. | Med | Attack rolls, damage rolls, AC check, HP tracking. Turn-based. Enemy AI is "attack player." |
| Ability checks (d20) | D&D 5e's resolution mechanic. Players expect skill checks for non-combat challenges. | Low | `d20 + ability_mod vs DC`. Used for locked doors, traps, persuasion, etc. |
| Character status display | Players need to see HP, abilities, class, level. Every RPG shows this. | Low | `status` command. Formatted display of all character attributes. |
| Game save/load | Zork had SAVE/LOAD. Fighting Fantasy says "if at first you don't succeed, try again." Persistence is mandatory. | Med | JSON save files. Multiple save slots. Auto-save on major events optional. |
| Help system | Players will type `help` or `?`. Must list available commands with brief descriptions. | Low | `help` command. Python `cmd` module generates this from docstrings automatically. |
| Death/game over handling | Characters die. Players need clear feedback and a path to restart or reload. | Low | Clear death message. Option to reload last save or start new game. |
| Win condition / ending | Adventures need completion. Players need to know they won. | Low | Scenario-defined endings. Victory message with score/summary. |

### D&D 5e Mechanics (SRD)

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Character classes (Fighter, Ranger, Mage) | SRD defines these. Players choosing a class expect different abilities. | Med | Different hit dice, proficiencies, starting equipment, class features. |
| Six ability scores (STR/DEX/CON/INT/WIS/CHA) | The foundation of D&D. Every check references these. | Low | Modifiers = (score - 10) / 2, floored. Display on status screen. |
| Hit points and damage | HP is the universal resource in D&D. | Low | Max HP by class + CON modifier. Damage reduces HP. 0 HP = death. |
| Rest mechanics (short/long rest) | SRD defines short rest (recover some HP via hit dice) and long rest (full HP, spell slots). | Med | `rest` command. Long rest restores spell slots. Time-gated or room-gated. |
| Spell slots (for Mage) | Spellcasters in D&D have limited slots per day. Fireball costs a slot. | Med | Slot pool per level. Casting consumes slots. Long rest restores. |
| Death saving throws | SRD rule: at 0 HP, roll d20. Three failures = death, three successes = stabilization. | Low | Adds tension to near-death. Optional for v1 -- could just use 0 HP = death. |

### Command Parser

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Keyword command matching | Players type verbs. Parser must recognize common commands. | Low | The project already plans keyword matching. Support synonyms (get/take, look/examine). |
| Command aliases / shortcuts | Zork supported `N` for `NORTH`, `I` for `INVENTORY`, `L` for `LOOK`. | Low | Abbreviation table. Reduces typing friction significantly. |
| Error messages for unknown commands | "I don't understand that" is better than a crash. Zork's parser was witty about this. | Low | Catch-all handler in `cmd.default()`. Suggest similar commands. |
| Direction handling | Accept `north`, `n`, `go north`, `go n` as equivalent. | Low | Normalize direction input. Strip "go" prefix. Map aliases to canonical directions. |

## Differentiators

Features that set this product apart from generic text adventures. These create competitive advantage and replay value.

### Narrative and Storytelling

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| AI DM narrative suggestions | The project's key differentiator. Mock AI DM provides atmospheric descriptions, NPC dialogue, scene-setting. | Med | `dm_engine.py` generates narrative text. Cannot modify game state. Interface ready for LLM swap. |
| Multiple scenario paths / branching | ChoiceScript's core insight: stat-driven branching creates replay value. Different ability checks unlock different paths. | High | YAML scenarios with conditional exits/events based on player stats or flags. |
| Environmental storytelling | Descriptions change based on game state. Blood on the floor after combat. Broken lock after forced entry. | Med | Room descriptions with conditional fragments based on flags. |
| NPC dialogue system | Zork's thief and wizard were memorable because they acted autonomously. NPCs with personality. | Med | Simple dialogue tree in YAML. NPCs respond to keywords. Disposition tracking. |
| Quest/flag system | Ironsworn's vow system. Track objectives, update on completion. Players need to know what they're trying to do. | Med | `quest` command shows active objectives. Flags track progress. Scenario-defined. |
| Random encounter tables | Roguelike feature: unpredictable events keep exploration fresh. SRD has random tables. | Med | `random_tables.json` already planned. Roll on table when entering certain rooms or after time passes. |
| Multiple endings per scenario | Replay value. Different paths through the adventure lead to different conclusions. | Med | Scenario YAML defines multiple ending conditions based on flags/choices. |

### Character Progression

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Experience points and leveling | D&D's core progression loop. Kill monsters, gain XP, level up, get stronger. | Med | XP from combat and quest completion. Level-up increases HP, proficiency bonus, class features. |
| Class-specific abilities | Fighters get Action Surge, Rangers get Favored Enemy, Mages get spellcasting. Makes class choice meaningful. | High | Class feature table in `classes.json`. Unlock at specific levels. |
| Spell system for Mage | Mages need spells to feel like mages. Fireball, Cure Wounds, Magic Missile. | High | `spells.json` already planned. Spell slots, casting time, effects. Target resolution. |
| Loot and equipment upgrades | Finding a magic sword is exciting. Equipment affects combat stats. | Med | `items.json` with weapon/armor stats. Equipment slots (weapon, armor, accessory). |
| Skill proficiencies | D&D 5e's proficiency system. Trained skills get bonus to checks. | Med | Proficiency bonus by level. Apply to relevant ability checks. |

### Exploration and Discovery

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Hidden rooms / secret exits | Zork's hidden passages reward exploration. Not all exits are listed. | Med | `hidden` flag on exits. Requires perception check or specific item to discover. |
| Traps and hazards | Roguelike tension. Every door could be trapped. DEX saves, damage, status effects. | Med | Trap objects in YAML. Trigger on entry or interaction. Save to avoid. |
| Locked doors / keys | Classic adventure game puzzle. Find key, unlock door, access new area. | Low | `locked` flag on exits. Key items unlock. Can also force open with STR check. |
| Darkness / light mechanics | Zork's grue -- dark rooms are dangerous. Torches burn out. Creates resource tension. | Med | `dark` flag on rooms. Light source items. Torches with duration. |
| Containers and nested inventory | Chests, bags, boxes. Items inside items. Zork's trophy case. | Med | Container objects that hold other items. `open chest`, `put sword in bag`. |
| Timed events / countdowns | Ironsworn's progress tracks. The dungeon is flooding. The ritual completes in 10 turns. | High | Turn counter. Events trigger at specific counts. Creates urgency. |

### Terminal UX Polish

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| ANSI color for emphasis | Red for damage, green for healing, yellow for gold. Visual parsing aid. | Low | Use ANSI escape codes directly (no library needed). Optional toggle for terminals that don't support it. |
| Formatted status bars | HP bar: `[████████░░] 8/10`. Visual health representation. | Low | ASCII art bars. Pure string formatting. |
| Typewriter text effect | Slow reveal of narrative text. Creates atmosphere. | Low | `time.sleep()` between characters. Toggleable for fast readers. |
| Command history (up arrow) | Python `cmd` with readline gives this for free on Unix. Windows needs pyreadline3. | Low | Built into `cmd` module with readline. Cross-platform: use `pyreadline3` on Windows. |
| Colored dice roll display | Show the roll: `[d20: 14] + [STR: 3] = [17] vs DC 15 -> SUCCESS`. Satisfying feedback. | Low | ANSI colors. Step-by-step display of the calculation. |
| Adventure log / journal | Record of significant events. Players can review what happened. | Med | Append events to a log list. `log` command to review. Persist in save file. |
| Mini-map / room connections | Show connected rooms as simple ASCII diagram. Helps navigation. | Med | BFS from current room, display connections. Update as rooms are discovered. |

## Anti-Features

Features to deliberately NOT build. These either violate project constraints, add unnecessary complexity, or fight the medium.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| Real LLM API calls in v1 | Out of scope per PROJECT.md. Adds API keys, latency, cost, unpredictability. | Mock AI DM with pre-written narrative templates. Interface designed for future LLM swap. |
| Natural language understanding | Out of scope. NLP is hard, error-prone, and overkill for a defined command set. | Keyword matching with synonym table. Expand parser incrementally. |
| Real vector embeddings / RAG | Out of scope. Adds heavy dependencies (sentence-transformers, faiss, etc.). | Mock retriever with keyword-based search. Interface for future vector DB. |
| English language support | Out of scope per PROJECT.md. Bilingual support doubles all text work. | Chinese-only. All strings in one language file or inline. |
| Multiplayer / networking | Out of scope. Fundamentally different architecture (see Evennia's complexity). | Single-player. Design state as serializable for save/load, not network sync. |
| GUI / graphical interface | Out of scope. Terminal is the medium. | Terminal text only. Use ANSI colors at most. |
| Real-time combat | Text adventures are turn-based by nature. Real-time requires threading, timers, input polling. | Turn-based combat. Player acts, then enemy acts. Clean and predictable. |
| Procedural dungeon generation | Adds significant complexity. The project focuses on authored scenarios. | Hand-crafted YAML scenarios. Random tables for encounters within authored rooms. |
| Complex inventory weight system | D&D's encumbrance (STR x 15 lbs) adds bookkeeping without fun in a text format. | Simple item count limit or no limit. Focus on meaningful items, not weight tracking. |
| PvP or competitive mechanics | Single-player game. No opponents to compete against. | Cooperative (player vs scenario) design only. |
| In-game economy / shops | Adds merchant NPCs, pricing, buying/selling logic. Low narrative value for v1. | Fixed loot drops. Gold as score/quest metric, not currency. |
| Feat system (ASI/feats at level 4+) | SRD feats add complexity. Many are combat-focused and hard to implement in text. | Class features only for v1. Feats are a future expansion. |
| Multiclassing | Exponential complexity. Every class combination needs rules. | Single class per character for v1. |
| Detailed spell component tracking | Material components (bat guano for Fireball) add bookkeeping, not fun. | Ignore material components. Track spell slots only. |
| Exhaustion system | 6 levels of increasingly harsh penalties. Complex to track, rarely fun. | Skip for v1. Use simple "wounded" status if needed. |

## Feature Dependencies

```
Room Navigation --> Look/Examine --> Item Discovery
                                     |
                                     v
                              Item Pickup/Use --> Containers
                                     |
                                     v
Character Creation --> Ability Scores --> Ability Checks --> Traps/Locks
        |                     |
        v                     v
    Class Selection --> Combat System --> Loot/Equipment
        |                     |               |
        v                     v               v
   Spell System --------> Rest Mechanics --> Leveling
        |
        v
   AI DM Narrative --> Quest/Flags --> Multiple Endings

Save/Load (independent, but needed by everything)
Help System (independent, auto-generated)
Status Display (independent, reads from character state)
```

### Critical Path Dependencies

1. **Character creation** must exist before anything else (defines player state)
2. **Room navigation** must exist before exploration features
3. **Ability scores** must exist before ability checks
4. **Ability checks** must exist before traps, locks, skill challenges
5. **Combat system** must exist before loot, leveling, class abilities
6. **Spell system** depends on combat and rest mechanics
7. **Save/load** can be built independently but must serialize all state
8. **AI DM** depends on game state being readable (cannot modify state)
9. **Quest/flag system** depends on room/object interaction
10. **Multiple endings** depend on quest/flag system

## MVP Recommendation

### Phase 1: Playable Core (Must Ship)

Prioritize these to get a playable game:

1. **Character creation** -- class selection, name, ability scores
2. **Room navigation** -- move between rooms, see descriptions
3. **Look/examine** -- inspect rooms and objects
4. **Inventory** -- take, drop, use items
5. **Combat** -- attack, damage, HP, enemy death
6. **Ability checks** -- d20 + modifier vs DC
7. **Status display** -- character sheet
8. **Help system** -- command list
9. **Save/load** -- JSON persistence
10. **One complete scenario** -- from start to ending

### Phase 2: D&D Depth

Add after core is playable:

1. **Spell system** -- spell slots, spells, casting
2. **Rest mechanics** -- short/long rest, resource recovery
3. **Leveling** -- XP, level up, HP increase, class features
4. **Loot/equipment** -- weapon/armor stats, equipment slots
5. **Quest tracking** -- objectives, flags, completion
6. **Multiple endings** -- branching scenario paths
7. **Random encounters** -- encounter tables
8. **Traps and locked doors** -- exploration hazards

### Phase 3: Polish and Atmosphere

Enhance the experience:

1. **AI DM narrative** -- atmospheric descriptions, NPC dialogue
2. **ANSI colors** -- damage, healing, gold, emphasis
3. **Dice roll display** -- formatted roll breakdowns
4. **Adventure log** -- event history
5. **Typewriter effect** -- narrative atmosphere
6. **Hidden rooms** -- secret exploration rewards
7. **Mini-map** -- ASCII room connections
8. **Additional scenarios** -- 2nd and 3rd adventures

### Defer to Future Versions

- Feats and multiclassing
- Complex encumbrance
- Real LLM integration
- Real RAG/vector search
- Procedural generation
- English language support
- Shop/economy system

## Sources

| Source | What It Informs | Confidence |
|--------|----------------|------------|
| Zork Wikipedia article | Classic text adventure features, parser design, combat, inventory, puzzles | HIGH |
| Fighting Fantasy Wikipedia | Gamebook mechanics: skill/stamina/luck, combat, inventory, numbered sections | HIGH |
| ChoiceScript documentation | Choice-based IF: branching, stat tracking, conditional logic, scene management | HIGH |
| Ironsworn Wikipedia | Solo RPG: vows, progress tracks, momentum, oracles, assets | HIGH |
| Evennia documentation | MUD architecture: command parser, room system, object system, scripting | HIGH |
| Python `cmd` module docs | Command interpreter: dispatch, help generation, tab completion, hooks | HIGH |
| Python `shelve` module docs | Persistence: dict-like storage, writeback mode, limitations | HIGH |
| Roguelike Wikipedia | Procedural generation, permadeath, turn-based, item identification, resource management | HIGH |
| Open5e API | SRD content categories: monsters, spells, classes, species, equipment, conditions | HIGH |
| Infocom parser history | Multi-word parsing, pronouns, prepositions, witty error messages | MEDIUM (historical) |
