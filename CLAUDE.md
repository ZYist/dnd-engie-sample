<!-- GSD:project-start source:PROJECT.md -->
## Project

**DND Text Adventure Engine**

A Python terminal-based interactive DND-style text adventure engine. Players input text commands in the terminal, and the program responds with narrative, ability checks, combat results, and state changes. Scenarios are loaded from YAML files, rules from JSON files. The first version is a fully playable solo text adventure with mock AI DM and RAG interfaces ready for future LLM integration. Designed for a D&D player who wants a solo terminal adventure experience in Chinese.

**Core Value:** A playable, rules-driven DND text adventure engine where players can choose a scenario, explore rooms, fight enemies, make ability checks, and complete adventures — all through terminal text commands with D&D 5e SRD mechanics.

### Constraints

- **Copyright**: Only use explicitly open-licensed D&D/SRD materials. No PHB/DMG/MM content. Each source documented in docs/sources.md.
- **Language**: Chinese-only UI for v1
- **Dependencies**: Minimal — PyYAML for scenario loading, standard library for everything else
- **AI safety**: AI DM cannot modify game state directly; all mutations go through rules_engine.py
- **Architecture**: Modular design for future expansion into full AI tabletop tool
<!-- GSD:project-end -->

<!-- GSD:stack-start source:research/STACK.md -->
## Technology Stack

## Recommended Stack
### Python Version
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| Python | >= 3.10 | Runtime | Required by jsonschema 4.26+. Also gives us `match` statements, `X | Y` union types, and `dataclasses` with `slots=True`. 3.10 is the oldest version still receiving security updates as of 2026. |
### Core Dependencies (3 total)
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| PyYAML | 6.0.3 | YAML scenario loading | De facto standard for Python YAML. `yaml.safe_load()` handles our use case perfectly. Latest release Sep 2025, supports Python 3.8-3.14. Only dependency for YAML parsing. |
| Rich | 15.0.0 | Terminal output formatting | Drop-in `print()` replacement with color, tables, panels, markdown rendering. MIT license. Actively maintained by Will McGugan. Handles Chinese text (Unicode) natively. Latest release Apr 2026, requires Python >= 3.9. |
| prompt-toolkit | 3.0.52 | Terminal input handling | Provides auto-completion, history, key bindings, and -- critically -- **Unicode double-width character support** (essential for Chinese input). Pure Python, cross-platform (Windows included). Only dependencies are Pygments and wcwidth. Latest release Aug 2025, requires Python >= 3.8. |
### Why These 3 and Not Others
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
### D&D SRD Content
| Source | License | Version | What to Use |
|--------|---------|---------|-------------|
| SRD 5.2.1 | CC-BY 4.0 | Published May 01, 2025 | Primary source. Irrevocable license. Includes classes, species, spells, monsters, magic items, combat rules, ability checks. |
| SRD 5.1 | CC-BY 4.0 or OGL 1.0a | Available in both licenses | Use CC-BY 4.0 version for consistency. Same core content as 5.2 but with 5e wording. |
| Open5e API | OGL | api.open5e.com | REST API for SRD data. Useful for initial data extraction to populate our JSON files. Not a runtime dependency. |
### SRD 5.2.1 Content Available for Our Project
### License Compliance Strategy
### Data File Format
| File | Format | Content | Source |
|------|--------|---------|--------|
| `data/monsters.json` | JSON | Monster stat blocks (name, AC, HP, attacks, CR) | Extracted from SRD 5.2.1 via Open5e API |
| `data/items.json` | JSON | Weapons, armor, adventuring gear, magic items | SRD 5.2.1 equipment tables |
| `data/classes.json` | JSON | Class definitions (hit die, proficiencies, features) | SRD 5.2.1 class descriptions |
| `data/spells.json` | JSON | Spell definitions (level, range, duration, effect) | SRD 5.2.1 spell list |
| `data/random_tables.json` | JSON | Random encounter tables, loot tables, name generators | Original + SRD-inspired |
| `scenarios/*.yaml` | YAML | Room definitions, exits, objects, enemies, checks, endings | Original content |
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
# Python 3.10+ required
# Core dependencies (3 packages)
# Optional: JSON schema validation
# Optional: Development
## Dependency Minimalism Rationale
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
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

Conventions not yet established. Will populate as patterns emerge during development.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

Architecture not yet mapped. Follow existing patterns found in the codebase.
<!-- GSD:architecture-end -->

<!-- GSD:skills-start source:skills/ -->
## Project Skills

No project skills found. Add skills to any of: `.claude/skills/`, `.agents/skills/`, `.cursor/skills/`, `.github/skills/`, or `.codex/skills/` with a `SKILL.md` index file.
<!-- GSD:skills-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd-quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd-debug` for investigation and bug fixing
- `/gsd-execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd-profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
