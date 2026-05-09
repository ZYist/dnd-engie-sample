# Technology Stack

**Project:** DND Text Adventure Engine
**Researched:** 2026-05-09

## Recommended Stack

### Python Version

| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| Python | >= 3.10 | Runtime | Required by jsonschema 4.26+. Also gives us `match` statements, `X | Y` union types, and `dataclasses` with `slots=True`. 3.10 is the oldest version still receiving security updates as of 2026. |

**Confidence:** HIGH -- verified via PyPI classifiers for jsonschema 4.26.0.

### Core Dependencies (3 total)

| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| PyYAML | 6.0.3 | YAML scenario loading | De facto standard for Python YAML. `yaml.safe_load()` handles our use case perfectly. Latest release Sep 2025, supports Python 3.8-3.14. Only dependency for YAML parsing. |
| Rich | 15.0.0 | Terminal output formatting | Drop-in `print()` replacement with color, tables, panels, markdown rendering. MIT license. Actively maintained by Will McGugan. Handles Chinese text (Unicode) natively. Latest release Apr 2026, requires Python >= 3.9. |
| prompt-toolkit | 3.0.52 | Terminal input handling | Provides auto-completion, history, key bindings, and -- critically -- **Unicode double-width character support** (essential for Chinese input). Pure Python, cross-platform (Windows included). Only dependencies are Pygments and wcwidth. Latest release Aug 2025, requires Python >= 3.8. |

**Confidence:** HIGH -- all versions verified via PyPI.

### Why These 3 and Not Others

**PyYAML over ruamel.yaml:** We load YAML read-only (scenario files). We never need to round-trip YAML with comment preservation. PyYAML is simpler, faster, and more widely understood. `yaml.safe_load()` is the security-safe choice.

**PyYAML over strictyaml:** strictyaml enforces schemas, which sounds useful but adds complexity. Our scenario files have variable structure (rooms, enemies, checks, endings). We validate structure in Python code, not in the YAML parser.

**Rich over curses:** curses is lower-level and requires manual cursor management. Rich gives us styled output with zero effort. The project does not need real-time cursor-based UI -- it's a turn-based text adventure.

**Rich over Textual:** Textual is a full TUI framework with widgets and CSS-like styling. Overkill for a text adventure that outputs narrative text and reads commands. Rich's `Console`, `Table`, and `Panel` are sufficient.

**prompt-toolkit over input():** Plain `input()` works but gives no auto-completion, no history, and no Unicode handling. prompt-toolkit adds command history (up arrow), tab completion for commands, and proper Chinese character handling. Worth the single dependency.

**prompt-toolkit over readline:** readline is Unix-only. On Windows, we'd need `pyreadline3` anyway. prompt-toolkit is cross-platform and more capable.

### Standard Library (Zero Dependencies)

| Module | Purpose | Notes |
|--------|---------|-------|
| `json` | Rule data loading, save/load game state, DM interface serialization | Human-readable, debuggable, portable. Use `json.load()` / `json.dump()` with `ensure_ascii=False` for Chinese text. |
| `dataclasses` | Player, Enemy, Room, GameState, Item data models | `@dataclass` with `asdict()` for serialization. Use `slots=True` (Python 3.10+) for memory efficiency. |
| `random` | d20 dice system | `random.randint(1, 20)` for d20, `random.randint(1, n)` for other dice. Use `random.seed()` for reproducible testing. |
| `pathlib` | File path handling | `Path` objects for scenario/save/data directory navigation. Cross-platform. |
| `logging` | Debug and diagnostic output | Configure with `logging.basicConfig()`. Useful for DM engine and rules engine debugging. |
| `abc` | Abstract base classes for DM and RAG interfaces | `ABC` + `@abstractmethod` for `DMEngine` and `Retriever` protocols. Enables future LLM/vector DB swap. |
| `copy` | Deep copy game state for save snapshots | `copy.deepcopy()` for snapshotting mutable state before save. |
| `enum` | Command types, damage types, ability scores | `class Command(Enum)` for type-safe command matching. |
| `re` | Command parsing (keyword extraction) | Simple regex for extracting keywords from player input. |
| `datetime` | Save file timestamps | `datetime.now().isoformat()` for save metadata. |

**Confidence:** HIGH -- all standard library, no version concerns.

### D&D SRD Content

| Source | License | Version | What to Use |
|--------|---------|---------|-------------|
| SRD 5.2.1 | CC-BY 4.0 | Published May 01, 2025 | Primary source. Irrevocable license. Includes classes, species, spells, monsters, magic items, combat rules, ability checks. |
| SRD 5.1 | CC-BY 4.0 or OGL 1.0a | Available in both licenses | Use CC-BY 4.0 version for consistency. Same core content as 5.2 but with 5e wording. |
| Open5e API | OGL | api.open5e.com | REST API for SRD data. Useful for initial data extraction to populate our JSON files. Not a runtime dependency. |

**Confidence:** HIGH -- verified via dndbeyond.com/resources/1781-systems-reference-document-srd (May 2025 publication).

### SRD 5.2.1 Content Available for Our Project

**Classes (12):** Barbarian, Bard, Cleric, Druid, Fighter, Monk, Paladin, Ranger, Rogue, Sorcerer, Warlock, Wizard. We use Fighter, Ranger, Mage (mapped to Wizard).

**Species:** Human, Elf, Dwarf, Halfling, Goliath, Orc, and more.

**Ability Scores (6):** Strength, Dexterity, Constitution, Intelligence, Wisdom, Charisma.

**Combat Mechanics:** AC (Armor Class), HP (Hit Points), attack rolls (d20 + modifier vs AC), damage rolls, initiative, saving throws.

**Spells:** SRD 5.2.1 includes 20+ additional spells beyond 5.1. We cherry-pick for Mage class.

**Monsters:** 17 new in 5.2 including Goblin Boss, Troll Limb, Vampire Familiar. Plus all 5.1 classics (Goblin, Skeleton, Dragon, etc.).

**What's NOT in SRD:** Beholder, Mind Flayer, specific named characters (Strahd, Tiamat), Forgotten Realms content. We don't need these -- our scenarios are original.

### License Compliance Strategy

1. **Use SRD 5.2.1 under CC-BY 4.0** as primary source. Simplest license -- just attribute.
2. **Document every SRD reference** in `docs/sources.md` with license text.
3. **Include CC-BY 4.0 attribution** in README and in-game credits.
4. **Do NOT use:** PHB-only content, DMG-specific content, MM-specific monsters not in SRD, Forgotten Realms lore.
5. **Original scenarios:** Our 3 adventures are original content, not SRD adventures.

**Confidence:** HIGH -- CC-BY 4.0 is well-understood and irrevocable.

### Data File Format

| File | Format | Content | Source |
|------|--------|---------|--------|
| `data/monsters.json` | JSON | Monster stat blocks (name, AC, HP, attacks, CR) | Extracted from SRD 5.2.1 via Open5e API |
| `data/items.json` | JSON | Weapons, armor, adventuring gear, magic items | SRD 5.2.1 equipment tables |
| `data/classes.json` | JSON | Class definitions (hit die, proficiencies, features) | SRD 5.2.1 class descriptions |
| `data/spells.json` | JSON | Spell definitions (level, range, duration, effect) | SRD 5.2.1 spell list |
| `data/random_tables.json` | JSON | Random encounter tables, loot tables, name generators | Original + SRD-inspired |
| `scenarios/*.yaml` | YAML | Room definitions, exits, objects, enemies, checks, endings | Original content |

**Confidence:** HIGH -- straightforward data modeling.

## Alternatives Considered

| Category | Recommended | Alternative | Why Not |
|----------|-------------|-------------|---------|
| YAML parser | PyYAML 6.0.3 | ruamel.yaml | No round-tripping needed. PyYAML is simpler and faster. |
| YAML parser | PyYAML 6.0.3 | strictyaml | Adds schema validation complexity. We validate in Python. |
| Terminal output | Rich 15.0.0 | curses | Too low-level. Manual cursor management for no benefit. |
| Terminal output | Rich 15.0.0 | Textual | Full TUI framework. Overkill for turn-based text output. |
| Terminal output | Rich 15.0.0 | print() | No colors, no tables, no formatting. Rich is a drop-in replacement. |
| Terminal input | prompt-toolkit 3.0.52 | input() | No history, no completion, no Unicode handling. |
| Terminal input | prompt-toolkit 3.0.52 | readline | Unix-only. Need pyreadline3 on Windows. prompt-toolkit is cross-platform. |
| Serialization | json (stdlib) | pickle | Security risk (arbitrary code execution). JSON is human-readable and debuggable. |
| Serialization | json (stdlib) | msgpack | Binary format. Not human-readable. No benefit for save files. |
| Validation | jsonschema 4.26.0 | (skip validation) | Recommended but optional. Validates JSON data files on load. Adds one dependency. |
| Testing | pytest | unittest | pytest is more concise and has better fixtures. Standard for Python projects. |

## Installation

```bash
# Python 3.10+ required
python --version  # Verify >= 3.10

# Core dependencies (3 packages)
pip install PyYAML==6.0.3 rich==15.0.0 prompt-toolkit==3.0.52

# Optional: JSON schema validation
pip install jsonschema==4.26.0

# Optional: Development
pip install pytest==8.* black==25.* ruff==0.*
```

## Dependency Minimalism Rationale

The PROJECT.md specifies "minimal dependencies." Our stack has exactly 3 runtime dependencies:

1. **PyYAML** -- unavoidable for YAML parsing (no stdlib YAML)
2. **Rich** -- justified: drop-in `print()` replacement, massive DX improvement, handles Chinese text
3. **prompt-toolkit** -- justified: Chinese input support, command history, tab completion

Everything else uses the standard library. This is genuinely minimal -- a text adventure engine with YAML loading, colored output, and proper input handling needs at least these three.

**What we explicitly avoid:**
- No web framework (not a web app)
- No database (JSON files are sufficient)
- No ORM (no database)
- No async framework (turn-based, no concurrency needed)
- No LLM libraries (mock interface only in v1)
- No vector DB libraries (mock retriever only in v1)

## Sources

| Source | URL | Confidence | What We Got |
|--------|-----|------------|-------------|
| PyYAML on PyPI | https://pypi.org/project/PyYAML/ | HIGH | Version 6.0.3, Python >=3.8 |
| Rich on PyPI | https://pypi.org/project/rich/ | HIGH | Version 15.0.0, Python >=3.9, MIT license |
| prompt-toolkit on PyPI | https://pypi.org/project/prompt-toolkit/ | HIGH | Version 3.0.52, Python >=3.8, Unicode support |
| jsonschema on PyPI | https://pypi.org/project/jsonschema/ | HIGH | Version 4.26.0, Python >=3.10 |
| D&D SRD 5.2.1 | https://www.dndbeyond.com/resources/1781-systems-reference-document-srd | HIGH | CC-BY 4.0, published May 2025, full content list |
| Open5e | https://open5e.com | HIGH | REST API for SRD data, OGL licensed |
| PyYAML docs | https://pyyaml.org/wiki/PyYAMLDocumentation | HIGH | safe_load security guidance |
