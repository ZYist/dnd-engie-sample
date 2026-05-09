# Domain Pitfalls: DND Text Adventure Engine

**Domain:** Python terminal-based D&D 5e text adventure engine
**Researched:** 2026-05-09

---

## Critical Pitfalls

### Pitfall 1: OGL vs CC-BY License Confusion

**What goes wrong:** Mixing SRD 5.1 (dual-licensed OGL 1.0a + CC-BY 4.0) and SRD 5.2 (CC-BY 4.0 only) content without tracking which license governs which data. Or worse, accidentally including Product Identity content (Beholder, Mind Flayer, Displacer Beast, Githyanki, Forgotten Realms names) thinking it is open game content.

**Why it happens:** The SRD documents interleave open content with Product Identity references. Monster names like "Beholder" and "Mind Flayer" feel generic but are trademarked Product Identity. The OGL has Section 15 attribution requirements that CC-BY does not, so mixing sources creates compliance headaches.

**Consequences:** Legal exposure. Even for a personal project, building habits of including non-licensed content means any future public release is already contaminated.

**Prevention:**
- Default to CC-BY 4.0 license for all SRD data. Avoid OGL 1.0a entirely -- it has Section 15 chain requirements and its legal standing after the 2023 controversy remains ambiguous.
- Maintain a definitive allowlist of monsters, spells, items, and classes that are confirmed in the SRD 5.1/5.2. Never add content from memory.
- Every data file in `data/` must cite its source license in a header comment or in `docs/sources.md`.
- Create a `scripts/validate_content.py` that cross-references all monster/spell/item names against the known SRD lists.

**Detection:** Any monster/spell/item name not in the SRD allowlist. Any reference to campaign setting names (Forgotten Realms, Greyhawk, Eberron). Any named NPC from published adventures.

**Phase:** Foundation phase. Content validation tooling must exist before any data files are populated.

---

### Pitfall 2: Product Identity Contamination in Scenarios

**What goes wrong:** Original scenarios inadvertently reference copyrighted D&D lore -- deity names (like specific Forgotten Realms gods), named NPCs from published modules, location names from campaign settings, or proprietary creature types.

**Why it happens:** D&D players absorb lore through years of play. Writing "original" scenarios while unconsciously referencing Mystra, Elminster, Waterdeep, or the Sword Coast is extremely common.

**Consequences:** Even if never published, it trains bad habits and creates cleanup debt if the project is ever shared.

**Prevention:**
- All scenario YAML files should use generic fantasy names or clearly original names.
- Create a blocklist of known Product Identity terms that a linter can check against.
- Reference only SRD 5.1/5.2 deity domains (e.g., "the god of war") rather than specific named deities unless confirmed in the SRD.

**Detection:** Named NPCs or locations that match any published D&D setting. Deity names not in the SRD.

**Phase:** Scenario authoring phase. Content guidelines must be established before first scenario is written.

---

### Pitfall 3: PyYAML Type Coercion Silently Corrupting Data

**What goes wrong:** YAML auto-converts values like `yes`/`no`/`on`/`off` to booleans, `010` to octal (integer 8), and `1.0` to float. A scenario room description containing "yes" as a string value becomes `True`. A room ID like `08` (for building 08) fails to parse as octal.

**Why it happens:** PyYAML's `safe_load()` still performs type coercion on scalars. Authors write YAML thinking values are strings, but PyYAML silently converts them.

**Consequences:** Game state silently corrupted. Room descriptions display "True" instead of "yes". Numeric-looking string IDs become integers, breaking lookup dictionaries.

**Prevention:**
- Always quote strings that could be ambiguous: `description: "yes, the door opens"` not `description: yes, the door opens`.
- Use `strictyaml` library instead of PyYAML for scenario loading. It disables auto-type coercion and requires explicit typing.
- If staying with PyYAML, write a post-load validation step that checks all string fields are actually strings.
- Never use bare `yes`/`no`/`true`/`false`/`on`/`off`/`null` as unquoted YAML values.

**Detection:** Unit tests that load each scenario YAML and assert field types. Any boolean or integer appearing where a string is expected.

**Phase:** Foundation phase. YAML loading infrastructure must handle this from the start.

---

### Pitfall 4: YAML Chinese Character Encoding Issues

**What goes wrong:** Scenario YAML files with Chinese text fail to load or display garbled characters. Common on Windows where the default encoding is not UTF-8. Files saved with BOM (Byte Order Mark) cause PyYAML parsing errors.

**Why it happens:** Windows editors (Notepad, some IDEs) may save with BOM or system-default encoding (GBK/GB2312). PyYAML defaults to UTF-8 but does not handle BOM. Python's `open()` on Windows may default to the system codepage.

**Consequences:** All Chinese narrative text is unreadable. Scenarios fail to load with cryptic encoding errors.

**Prevention:**
- Always open YAML files with `encoding='utf-8-sig'` (strips BOM if present, handles plain UTF-8 otherwise).
- Use `allow_unicode=True` when dumping YAML.
- Set `PYTHONIOENCODING=utf-8` in the project's run scripts.
- Add a CI check that validates all YAML files are valid UTF-8.
- Document that all scenario files must be saved as UTF-8 (no BOM).

**Detection:** Load test with Chinese content on Windows. Any garbled output or `UnicodeDecodeError`.

**Phase:** Foundation phase. The YAML loader must handle encoding correctly from day one.

---

### Pitfall 5: YAML Schema Drift Across Scenarios

**What goes wrong:** Different scenario authors (or the same author over time) use inconsistent YAML structures. One scenario uses `exits: {north: "room_2"}` while another uses `exits: [{direction: "north", target: "room_2"}]`. Missing required fields cause runtime crashes.

**Why it happens:** YAML is schemaless. Without enforced validation, structural drift is inevitable as scenarios grow.

**Consequences:** The scenario loader becomes a mess of defensive `if key in dict` checks. New scenarios break the engine in unexpected ways. Authoring new scenarios requires reverse-engineering existing ones.

**Prevention:**
- Define a JSON Schema or Pydantic model for scenario structure BEFORE writing the first scenario.
- Validate every scenario file at load time. Fail fast with clear error messages.
- Provide a scenario template file as a starting point.
- Consider `yamale` or `pydantic` for schema validation.

**Detection:** Scenario loader has more than 3 defensive key-existence checks. New scenarios fail in production but not in the author's local test.

**Phase:** Foundation phase. Schema must be defined before scenario authoring begins.

---

### Pitfall 6: Game State Serialization Crashes Corrupt Save Files

**What goes wrong:** A crash or exception mid-write produces a truncated save file. On next load, the save is corrupted and the player's progress is lost. Alternatively, using Python `pickle` for saves creates security vulnerabilities and version sensitivity.

**Why it happens:** Writing directly to the save file without atomic operations. No backup of previous save. No versioning to handle schema changes.

**Consequences:** Player loses all progress. Trust in the save system is destroyed. If using pickle, a malicious save file could execute arbitrary code.

**Prevention:**
- Write saves to a temporary file first, then use `os.replace()` (atomic on most filesystems) to swap it into place.
- Keep one backup of the previous save (`.sav.bak`).
- Use JSON for save format, not pickle. JSON is human-readable, safe, and cross-version compatible.
- Include a schema version number in every save file. Write migration functions for old versions.
- Add a CRC32 or hashlib checksum to detect corruption at load time.

**Detection:** Any save file that fails to load. Any `json.JSONDecodeError` on load. Save file size of 0 bytes.

**Phase:** Implementation phase when save/load is built. Must be atomic from the start, not retrofitted.

---

### Pitfall 7: Save Schema Version Breaks Old Saves

**What goes wrong:** After adding a new field to the player state (e.g., `spell_slots`), old save files lack this field. Loading them crashes with `KeyError` or silently produces a broken player object.

**Why it happens:** No versioning in save files. No migration path for schema changes. Developer assumes save format is stable.

**Consequences:** Every code change that modifies player state risks breaking all existing saves. Players lose progress on game updates.

**Prevention:**
- Every save file includes `{"version": 1, "data": {...}}`.
- Write migration functions: `migrate_v1_to_v2(data)`, `migrate_v2_to_v3(data)`, etc.
- New fields must have sensible defaults when loading old saves.
- Test migration paths with real save files from each version.

**Detection:** Any `KeyError` or `AttributeError` when loading a save after a code change. Player stats missing or zeroed after load.

**Phase:** Implementation phase. Versioning must be designed when save system is first built.

---

### Pitfall 8: Monolithic Game Loop Becomes Unmaintainable

**What goes wrong:** The main game loop is a single `while True` with deeply nested `if/elif` chains handling every command. Adding a new command requires understanding the entire 500-line function. State mutations happen anywhere and everywhere.

**Why it happens:** It starts simple -- "just a few commands" -- and grows organically. Each new feature adds another branch to the conditional tree.

**Consequences:** The game loop becomes the bottleneck for all development. Bugs are hard to isolate. Testing individual commands requires running the full game.

**Prevention:**
- Use a command registry pattern: `commands = {"look": handle_look, "attack": handle_attack, ...}`.
- Each command handler is a separate function that receives the game state and returns a result.
- The game loop becomes: parse input -> lookup command -> call handler -> display result.
- State mutations go through `rules_engine.py` only (already in the project design).

**Detection:** Game loop function exceeds 100 lines. Any `if/elif` chain with more than 8 branches. State mutations happening outside `rules_engine.py`.

**Phase:** Foundation phase. Command pattern must be established before implementing commands.

---

### Pitfall 9: Command Parser Brittleness (Too Rigid)

**What goes wrong:** Parser requires exact command syntax. Player types "pick up the sword" but parser only recognizes "take sword". Player types "inv" but parser only recognizes "inventory". Every typo produces "I don't understand" with no helpful feedback.

**Why it happens:** Keyword matching with exact string comparison. No synonym support. No fuzzy matching. No error messages that suggest valid commands.

**Consequences:** Players quit in frustration. The game feels hostile rather than helpful. New players don't know what commands are valid.

**Prevention:**
- Implement tiered parsing: exact match -> synonym expansion -> prefix match -> helpful error.
- Maintain a synonym dictionary: `{"grab": "take", "pick up": "take", "inv": "inventory", "i": "inventory", "n": "move north"}`.
- Strip articles and filler words: "look at the door" -> "look door".
- On parse failure, show the closest valid command: "Did you mean 'inventory'?".
- The project's keyword matching approach is fine for v1, but build it as a registry with synonyms from the start.

**Detection:** Playtesting reveals more than 20% of inputs produce "I don't understand". Players frequently type commands that are semantically correct but syntactically wrong.

**Phase:** Foundation phase. Parser architecture must support synonyms from the start, even if v1 has a small synonym list.

---

### Pitfall 10: Command Parser Brittleness (Too Loose)

**What goes wrong:** Overly permissive matching causes unintended actions. Player types "light the torch" and the parser matches "light" to the "light" (illumination) command instead of "light" (ignite). Fuzzy matching confuses "attack" with "attach".

**Why it happens:** Fuzzy matching or overly broad keyword matching without context awareness. No disambiguation step.

**Consequences:** Frustrating wrong actions. Player trust in the parser erodes. The game feels unpredictable.

**Prevention:**
- When multiple matches are possible, ask for clarification: "Did you mean 'light the torch' (ignite) or something else?".
- Prefer longer matches over shorter ones: "pick up" matches before "pick".
- Use verb-object structure: first word is the verb, rest is the target.
- Log ambiguous parses to refine the synonym dictionary.

**Detection:** Players report wrong actions being taken. Logs show multiple command candidates for single inputs.

**Phase:** Implementation phase. Disambiguation logic can be added after basic commands work.

---

### Pitfall 11: AI DM State Desynchronization

**What goes wrong:** The AI DM (even mock interface) produces narrative that contradicts game state. It describes a room as empty when enemies are present. It narrates the player picking up an item that doesn't exist in the game data. When the real LLM is integrated, hallucinated mechanics (invented spells, wrong damage values) corrupt player expectations.

**Why it happens:** The AI DM operates on narrative context, not game state. Without strict separation, narrative output leaks into state changes. LLMs confidently produce plausible-sounding but incorrect D&D rules.

**Consequences:** Players lose trust in the game's consistency. If AI can modify state, hallucinated mechanics corrupt the save file. Even without state modification, contradictory narrative breaks immersion.

**Prevention:**
- The project's design of `rules_engine.py` as sole state mutator is the correct architecture. Enforce it strictly.
- AI DM response parser must validate that any referenced entities (rooms, items, NPCs) exist in the current game state before presenting narrative.
- Include a "narrative guard" that strips any mechanical claims from AI output (damage values, spell effects, ability check DCs).
- Log all AI DM outputs for review. Flag any that reference non-existent entities.
- The mock AI DM must use the same interface contract as the real one, so these guards are tested early.

**Detection:** AI narrative references entities not in game state. AI output contains mechanical claims (damage, DCs, HP values). Player reports contradictions between narrative and displayed stats.

**Phase:** Architecture phase. The AI DM interface contract and narrative guards must be designed before implementation.

---

### Pitfall 12: RAG Retrieval Returns Irrelevant Chunks

**What goes wrong:** The RAG retriever returns rule text that is semantically related but contextually useless. Player asks about combat, retriever returns a chunk about combat in a different context (e.g., naval combat rules). Chunks are too large, mixing multiple topics, so the relevant rule is buried in noise.

**Why it happens:** Naive keyword or embedding retrieval does not understand game context. Fixed-size chunking splits rules mid-paragraph. No relevance scoring or re-ranking.

**Consequences:** AI DM produces responses based on irrelevant rules. Context window fills with noise, pushing out actually relevant information. Response quality degrades.

**Prevention:**
- Design chunk boundaries around semantic units (individual rules, spells, monster stat blocks), not fixed token counts.
- Include metadata tags on chunks: `{"type": "spell", "name": "fireball", "level": 3}`.
- Implement a relevance threshold: if no chunk scores above threshold, return "no relevant rule found" rather than the best-of-bad-options.
- The mock retriever must simulate these behaviors so the interface is tested with realistic failure modes.

**Detection:** Retrieved chunks contain keywords but not the actual answer. AI DM cites rules that don't apply to the current situation. Context window is full but answers are still wrong.

**Phase:** Architecture phase. Chunking strategy and retrieval interface must be designed with quality thresholds.

---

### Pitfall 13: RAG Context Window Overflow

**What goes wrong:** Too many retrieved chunks stuffed into the LLM context window. The "lost in the middle" phenomenon causes the model to ignore relevant chunks buried between irrelevant ones. Latency and cost increase while quality decreases.

**Why it happens:** "More context = better" intuition. No cap on retrieved chunks. No prioritization of recent/relevant context.

**Consequences:** Slower responses. Higher API costs. Worse answers despite more input. The model fixates on the first and last chunks, ignoring middle content.

**Prevention:**
- Hard cap on retrieved chunks (e.g., max 5 chunks per query).
- Prioritize by relevance score, not retrieval order.
- Place most relevant chunks at the beginning and end of the context.
- For the mock interface, design the contract with a `max_chunks` parameter.

**Detection:** Response quality decreases as more chunks are added. API latency exceeds acceptable thresholds. Model ignores clearly relevant information that was included.

**Phase:** Architecture phase. Context management strategy must be part of the RAG interface design.

---

### Pitfall 14: Combat System Balance at Low Levels

**What goes wrong:** At levels 1-3, a single critical hit from a goblin can instantly kill a player character. Combat feels arbitrary rather than strategic. Players die to bad luck, not bad decisions.

**Why it happens:** D&D 5e's low-level combat is inherently swingy. A goblin's scimitar does 1d6+2 damage (3-8). A level 1 wizard with 6 HP can die in one hit. The SRD rules are designed for party play, not solo.

**Consequences:** Players die repeatedly and quit. The game feels unfair. Rest mechanics don't help if you die before you can rest.

**Prevention:**
- Start players at level 3 instead of level 1. This provides enough HP buffer to survive bad luck.
- Implement a "fudge" mechanism for the first few sessions: if a single hit would kill from full HP, reduce it to 1 HP instead.
- Scale enemy encounters for solo play: use fewer enemies, lower CR, or reduce enemy HP.
- Provide clear combat feedback: "The goblin hits you for 7 damage. You have 2 HP remaining." so players can make informed decisions about fleeing.

**Detection:** Playtester death rate exceeds 50% in the first 30 minutes. Players report feeling helpless in combat.

**Phase:** Implementation phase when combat system is built. Balance tuning is ongoing.

---

### Pitfall 15: Action Economy Imbalance in Solo Play

**What goes wrong:** D&D 5e assumes a party of 3-5 adventurers. A solo player faces the same number of enemies but has only one action per turn. Multiple enemies get 3-4 attacks per round vs the player's 1. Encounters designed for parties are unwinnable solo.

**Why it happens:** Directly porting SRD encounter difficulty guidelines without adjusting for party size. The CR system is calibrated for 4-player parties.

**Consequences:** Combat is mathematically unwinnable. Players must flee from "medium" difficulty encounters.

**Prevention:**
- Never pit a solo player against more than 2 enemies simultaneously (unless enemies are very low CR).
- Adjust encounter math: for solo play, treat the player as a party of 2 for CR calculations.
- Give the player bonus actions or reactions to compensate for action economy.
- Design encounters with environmental advantages (chokepoints, cover, traps the player can trigger).

**Detection:** Player cannot defeat encounters rated "medium" or "hard" by SRD guidelines. Combat consistently results in TPK (total party kill = player death).

**Phase:** Implementation phase. Encounter scaling must account for solo play from the start.

---

### Pitfall 16: Rest Mechanics Abuse

**What goes wrong:** Players rest after every encounter, fully healing and resetting all resources. Combat has no attrition. The "adventuring day" resource management that D&D 5e is balanced around disappears entirely.

**Why it happens:** Nothing prevents resting. In a text adventure, there is no time pressure unless explicitly coded. Players optimize for safety by resting constantly.

**Consequences:** Spellcasters dominate because they can use their最强 spells every encounter. Hit Dice and hit dice healing become meaningless. The game has no resource tension.

**Prevention:**
- Implement rest restrictions: cannot rest while enemies are nearby. Random encounter chance while resting. Limited uses of "short rest" per day.
- Design scenarios with time pressure: the ritual completes in 10 turns, the poison spreads, the dungeon floods.
- Make resting a strategic decision, not a free reset.

**Detection:** Player rests after every single encounter. Spellcasters never run out of spell slots. Combat difficulty feels trivial.

**Phase:** Implementation phase when rest mechanics are designed.

---

### Pitfall 17: Blocking I/O Prevents Future Extensibility

**What goes wrong:** The game loop uses `input()` which blocks the entire thread. Later, adding async LLM calls, timers, animations, or network features requires rewriting the entire game loop.

**Why it happens:** `input()` is the simplest way to get user input. It works fine for v1. The problem only appears when you try to add concurrent operations.

**Consequences:** Adding LLM integration (which involves network calls with latency) requires a major refactor. The UI freezes during API calls.

**Prevention:**
- For v1, `input()` is acceptable. But design the game loop so the input-gathering step is a separate function that can be swapped out.
- Wrap input in a function: `def get_player_input() -> str` that can later be replaced with an async version.
- Keep the game loop body (parse -> execute -> display) separate from input/output concerns.

**Detection:** Any plan to add async features. Any desire to show "thinking..." during LLM calls.

**Phase:** Foundation phase. Architecture must separate game logic from I/O, even if v1 uses blocking I/O.

---

### Pitfall 18: Mutable Global State Makes Testing Impossible

**What goes wrong:** Player state, world state, and game flags are stored in global variables or module-level singletons. Tests cannot run in isolation because they share state. Changing one test breaks another.

**Why it happens:** Globals are the simplest way to share state between command handlers. "Just import the player object."

**Consequences:** Test suite is flaky. Tests must run in a specific order. Adding new tests risks breaking existing ones. Refactoring is terrifying because state dependencies are invisible.

**Prevention:**
- Pass game state as an explicit parameter to every function: `def handle_attack(game_state, target)`.
- Use a `GameState` dataclass that is created fresh for each test.
- No module-level mutable state. Configuration is fine as module-level constants.

**Detection:** Tests fail when run in random order (`pytest --randomly`). Any `global` keyword in game logic code. Importing mutable state from another module.

**Phase:** Foundation phase. State management architecture must be clean from the start.

---

## Moderate Pitfalls

### Pitfall 19: Monster Stat Block Errors in JSON

**What goes wrong:** `monsters.json` contains incorrect stat blocks. A goblin's AC is listed as 15 instead of 15 (leather armor + shield = 15, but base is 11). HP values don't match the SRD. Attack bonuses are wrong.

**Why it happens:** Manual transcription from the SRD. Copy-paste errors. Confusion between different editions.

**Consequences:** Combat feels wrong to experienced D&D players. Balance is off. Trust in the rules engine is damaged.

**Prevention:**
- Cross-reference every stat block against the official SRD document.
- Write validation tests that check known values: "A goblin has AC 15, HP 2d6 (7 average), +4 to hit with scimitar".
- Consider using Open5e API as a data source instead of manual entry.

**Detection:** Playtesters who know D&D notice wrong numbers. Stat block validation tests fail.

**Phase:** Data population phase.

---

### Pitfall 20: Inventory System Edge Cases

**What goes wrong:** Player picks up the same item twice (duplicate entries). Dropping an item removes all instances instead of one. Using a consumable doesn't reduce quantity. Inventory has no weight/size limit so players hoard everything.

**Why it happens:** Inventory is stored as a flat list without quantity tracking. No validation on add/remove operations.

**Consequences:** Duplicate items clutter inventory. Consumable economy is broken. No meaningful inventory management decisions.

**Prevention:**
- Use a dict-based inventory: `{"sword": 1, "health_potion": 3}`.
- Define max inventory slots or weight limit.
- Every add/remove operation goes through `rules_engine.py` with validation.

**Detection:** Player has 47 swords in inventory. Using a potion doesn't reduce the count.

**Phase:** Implementation phase.

---

### Pitfall 21: Room Navigation State Inconsistency

**What goes wrong:** Player moves to a room, but `current_room` is not updated. Room descriptions repeat every time (no "visited" tracking). One-way exits create soft-locks where players cannot progress.

**Why it happens:** Room state tracking is separate from room definition. No visited flag. Exit definitions are not validated for consistency.

**Consequences:** Players get stuck. Navigation feels broken. Repeated descriptions break immersion.

**Prevention:**
- Track visited rooms in player state: `visited_rooms: set[str]`.
- Validate all scenario exits at load time: every exit target must exist.
- For one-way exits, provide a hint: "The door closes behind you."

**Detection:** Player reports being stuck. Exit validation fails at load time. Same room description shown repeatedly.

**Phase:** Implementation phase. Exit validation at scenario load time.

---

### Pitfall 22: Ability Check DC Scaling Mismatch

**What goes wrong:** Difficulty Class values in scenarios don't match D&D 5e guidelines. A "medium" task has DC 20 instead of 15. Players with +5 modifiers fail 75% of checks they should pass 50% of the time.

**Why it happens:** DC values are chosen arbitrarily by scenario authors without reference to the SRD difficulty table.

**Consequences:** Checks feel arbitrary. Players cannot make informed decisions about when to attempt checks.

**Prevention:**
- Define DC constants in `rules_engine.py`: `TRIVIAL=5, EASY=10, MEDIUM=15, HARD=20, VERY_HARD=25, NEARLY_IMPOSSIBLE=30`.
- Scenario authors reference these by name, not number.
- Display the difficulty to the player before the roll: "This is a DC 15 Strength check."

**Detection:** Players fail "easy" checks more than 25% of the time. DCs in scenarios don't follow the 5/10/15/20/25/30 pattern.

**Phase:** Foundation phase. DC constants must be defined before scenarios are authored.

---

### Pitfall 23: Spell Slot Tracking Not Implemented

**What goes wrong:** The Mage class can cast spells infinitely because spell slots are not tracked. Or spell slots are tracked but not reset on long rest. Or the wrong number of slots is granted per level.

**Why it happens:** Spell slots are per-level tables that are easy to get wrong. The SRD spell slot table is complex (multi-classing, pact magic, etc.).

**Consequences:** Mage is overpowered (infinite spells) or underpowered (no spells after first encounter).

**Prevention:**
- Implement the SRD spell slot table exactly. Validate against the SRD document.
- Track used vs. available slots separately: `spell_slots: {1: {"max": 2, "used": 0}}`.
- Reset on long rest. Partial reset on short rest (for Warlock).

**Detection:** Mage casts more spells per day than the SRD allows. Spell slots don't reset after rest.

**Phase:** Implementation phase when class features are implemented.

---

### Pitfall 24: Error Messages in Chinese Are Unhelpful

**What goes wrong:** Error messages are direct translations of English error strings, producing awkward or incomprehensible Chinese. Or error messages are in English because the developer forgot to translate.

**Why it happens:** Error messages are an afterthought. Machine translation produces unnatural Chinese. Mixed language in the codebase.

**Consequences:** Chinese-speaking players cannot understand what went wrong. The game feels like a translation rather than a native experience.

**Prevention:**
- Define all user-facing strings in a central localization file (`strings.py` or `strings.yaml`).
- Have a native Chinese speaker review all strings.
- Error messages should explain what happened AND what the player can do: "Command not recognized. Type 'help' for a list of commands." in natural Chinese.

**Detection:** Any English text appearing in the game UI. Any error message that doesn't make sense when read aloud in Chinese.

**Phase:** Foundation phase. Localization infrastructure from the start.

---

## Minor Pitfalls

### Pitfall 25: `yaml.load()` Instead of `yaml.safe_load()`

**What goes wrong:** Using `yaml.load()` without a `Loader` argument allows arbitrary Python code execution through YAML tags. A malicious scenario file could execute arbitrary code.

**Why it happens:** `yaml.load()` is the default, and many tutorials use it. `safe_load()` requires knowing to use it.

**Consequences:** Security vulnerability. A crafted YAML file could delete files, exfiltrate data, or worse.

**Prevention:**
- Always use `yaml.safe_load()`. Ban `yaml.load()` via linter rule.
- If custom tags are needed, use `yaml.SafeLoader` with explicitly registered constructors.

**Detection:** Any `yaml.load()` call in the codebase without an explicit `Loader` argument.

**Phase:** Foundation phase. Linter rule from day one.

---

### Pitfall 26: No Graceful Handling of Missing Dependencies

**What goes wrong:** `PyYAML` is not installed. The game crashes with a `ModuleNotFoundError` and no helpful message.

**Why it happens:** Dependencies are assumed to be installed. No version pinning.

**Consequences:** First-time setup is frustrating. Users give up before playing.

**Prevention:**
- Check for PyYAML at startup with a helpful error message: "Please install PyYAML: pip install pyyaml".
- Provide a `requirements.txt` with pinned versions.
- Consider bundling a `setup.py` or `pyproject.toml`.

**Detection:** First-time user reports a crash on startup.

**Phase:** Foundation phase.

---

### Pitfall 27: Scenario File Paths Hardcoded to Developer's Machine

**What goes wrong:** Scenario paths are absolute: `C:\Users\developer\scenarios\dungeon.yaml`. Fails on any other machine.

**Why it happens:** Hardcoded paths during development. No path abstraction.

**Consequences:** Game only works on the developer's machine.

**Prevention:**
- Use `pathlib.Path` with relative paths from the project root.
- Resolve scenario directory from a config or from the project structure.

**Detection:** Game fails on any machine other than the developer's.

**Phase:** Foundation phase.

---

## Phase-Specific Warnings

| Phase Topic | Likely Pitfall | Mitigation |
|-------------|---------------|------------|
| Foundation / Project Setup | YAML encoding, schema drift, `yaml.load()` security | Schema definition, `utf-8-sig`, `safe_load()`, linter rules |
| YAML Scenario Loading | Type coercion, missing fields, encoding | `strictyaml` or validation layer, schema tests |
| Command Parser | Too rigid, no synonyms, bad error messages | Synonym registry, tiered parsing, helpful errors |
| Player State / Data Model | Global state, serialization bugs, no versioning | Dataclass + explicit params, JSON saves, version field |
| Combat System | Low-level swinginess, action economy, rest abuse | Start at level 3, solo scaling, rest restrictions |
| AI DM Interface | State desync, hallucinated mechanics, narrative contradictions | `rules_engine.py` as sole mutator, narrative guards |
| RAG Architecture | Irrelevant chunks, context overflow, bad chunking | Semantic chunking, relevance thresholds, chunk caps |
| D&D Content / Licensing | Product Identity contamination, OGL confusion | CC-BY only, SRD allowlist, content validation tooling |
| Save/Load System | Corruption, no versioning, pickle security | Atomic writes, JSON format, version field, checksums |
| Chinese UI | Unnatural translations, mixed language, encoding | Centralized strings, native review, `utf-8-sig` |

---

## Sources

- D&D SRD 5.1 license information: https://www.dndbeyond.com/resources/1781-systems-reference-document-srd
- Creative Commons CC-BY 4.0: https://creativecommons.org/licenses/by/4.0/
- PyYAML documentation: https://pyyaml.org/wiki/PyYAMLDocumentation
- strictyaml documentation: https://hitchdev.com/strictyaml/
- D&D 5e SRD content listings: https://media.wizards.com/2016/downloads/DND/SRD-OGL_V5.1.pdf
- Open5e API (SRD data): https://open5e.com/
- Python encoding best practices: https://docs.python.org/3/library/codecs.html
- Atomic file writes: https://docs.python.org/3/library/os.html#os.replace
