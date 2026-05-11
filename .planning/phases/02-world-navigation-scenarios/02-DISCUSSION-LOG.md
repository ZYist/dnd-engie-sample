# Phase 2: World, Navigation & Scenarios - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-11
**Phase:** 2-World, Navigation & Scenarios
**Areas discussed:** YAML scenario structure, Look vs Explore behavior, Command parser design, Data file scope

---

## YAML Scenario Structure

### Enemy/Object References

| Option | Description | Selected |
|--------|-------------|----------|
| Inline definitions | Each room defines its enemies/objects directly in YAML. Self-contained scenarios, easy to author. Duplicates OK for 3 scenarios. | ✓ |
| ID references to data/ files | Rooms reference monster/item IDs from data/monsters.json, data/items.json. DRY but requires loading multiple files. | |
| Hybrid — IDs for stats, inline for flavor | Reference data/ files for combat stats, but override description/behavior inline per room. | |

**User's choice:** Inline definitions
**Notes:** Self-contained scenarios are easier to author and maintain for 3 scenarios.

### Room Structure

| Option | Description | Selected |
|--------|-------------|----------|
| Flat rooms list | rooms: [{id: entrance, name: ..., description: ..., exits: {north: hallway}, objects: [...], enemies: [...], checks: [...]}]. Simple, readable. | ✓ |
| Nested with separate sections | rooms: {entrance: {name:..., ...}}, exits: {entrance: {north: hallway}}, objects: {entrance: [...]}. Normalized but harder to author. | |

**User's choice:** Flat rooms list
**Notes:** Simple and readable, easy to author scenario files.

### Endings

| Option | Description | Selected |
|--------|-------------|----------|
| Flag-based triggers | endings: [{condition: 'flag:escaped_dungeon', text: '...'}]. Player actions set flags, engine checks after each action. | ✓ |
| Room-enter triggers | endings: [{condition: 'enter:exit_room', text: '...'}]. Reaching a specific room ends the scenario. | |
| Both — flag OR room triggers | Support both condition types. More flexible, slightly more complex. | |

**User's choice:** Flag-based triggers
**Notes:** Player actions set flags, engine checks after each action. Clean separation of concerns.

### Scenario Metadata

| Option | Description | Selected |
|--------|-------------|----------|
| Full metadata | id, title, intro (Chinese narrative text), level_range, estimated_minutes, starting_room, author, tags. Rich info for scenario selection menu. | ✓ |
| Minimal metadata | id, title, intro, starting_room. Just enough to load and play. | |

**User's choice:** Full metadata
**Notes:** Rich metadata supports better scenario selection menu display.

---

## Look vs Explore Behavior

### Look vs Explore Content

| Option | Description | Selected |
|--------|-------------|----------|
| look=visible, explore=hidden | look shows room name, description, visible exits, visible objects, visible enemies. explore triggers ability check to find hidden objects/details. | ✓ |
| look=always full, explore=re-check | look always shows everything (including hidden). explore re-examines for things missed. Simpler but less D&D feel. | |

**User's choice:** look=visible, explore=hidden
**Notes:** Clear D&D-faithful separation between observing and actively searching.

### Explore Ability

| Option | Description | Selected |
|--------|-------------|----------|
| Per-room specified in YAML | Each room defines which ability for its explore check (e.g., Perception/Wisdom for traps, Investigation/Intelligence for hidden items). Most D&D-faithful. | ✓ |
| Always Wisdom (Perception) | Simple. One ability for all exploration. Matches D&D 5e Perception standard. | |
| Player chooses ability | Player picks which ability to use for explore. Most flexible but may confuse new players. | |

**User's choice:** Per-room specified in YAML
**Notes:** Most D&D-faithful. Different rooms can require different abilities.

### Explore Failure

| Option | Description | Selected |
|--------|-------------|----------|
| Generic 'nothing found' | '你仔细搜索了一番，但没有发现任何异常。' Player can try again (re-rolls each time). | ✓ |
| Hint that something exists | '你隐约感觉到这里有些不对劲...'暗示有隐藏内容。More engaging but less realistic. | |
| One attempt only | Can only explore once per room. Failed = hidden content locked. More tense, but may frustrate. | |

**User's choice:** Generic 'nothing found'
**Notes:** Simple, no state tracking. Player can retry freely.

### Repeat Explore

| Option | Description | Selected |
|--------|-------------|----------|
| Unlimited retries | Player can explore again after failure. Each attempt re-rolls. Simple, no state tracking needed. | ✓ |
| Once per visit | Can explore once when entering room. Must leave and re-enter to try again. Light state tracking. | |

**User's choice:** Unlimited retries
**Notes:** Simplest implementation, no state tracking needed.

---

## Command Parser Design

### Synonym Depth

| Option | Description | Selected |
|--------|-------------|----------|
| Curated synonym list | 2-3 synonyms per command (e.g., 查看/看/look). Cover common ways players might type. Easy to maintain. | ✓ |
| Extensive fuzzy matching | 5+ synonyms per command plus partial matching. Catches more input but harder to maintain and may cause false matches. | |
| Minimal — one CN + one EN | One Chinese term + English equivalent per command. Simple but may frustrate Chinese players who try variants. | |

**User's choice:** Curated synonym list
**Notes:** 2-3 synonyms per command balances coverage and maintainability.

### Direction Input

| Option | Description | Selected |
|--------|-------------|----------|
| Accept multiple forms | '北'/'north'/'北边' all work. Also 'go north'/'去北边'. Direction parsed from both standalone and verb+direction forms. | ✓ |
| Direction-only shorthand | '北' alone moves north. No 'go' prefix needed. Simplest for text adventure. | |
| Always require verb | 'move north'/'移动 北'. Explicit but more typing. | |

**User's choice:** Accept multiple forms
**Notes:** Most flexible for Chinese players. Handles multiple input styles.

### Error Messages

| Option | Description | Selected |
|--------|-------------|----------|
| Suggest closest match | '未知命令: 看看。你是不是想输入「查看」？输入 help 查看所有命令。' Friendly, helps Chinese input variations. | ✓ |
| Simple error + help hint | '未知命令: 看看。输入 help 查看可用命令。' Clean, minimal. | |
| List all commands on error | Show full command list every time. Helpful but noisy for repeat mistakes. | |

**User's choice:** Suggest closest match
**Notes:** Friendly, helps Chinese players who try different input variations.

### New Commands

| Option | Description | Selected |
|--------|-------------|----------|
| Full set per ROADMAP | look/查看, explore/探索, move/移动, attack/攻击, use/使用, rest/休息, save/保存. Attack/use/rest stubs for Phase 3-4. All have Chinese synonyms. | ✓ |
| Phase 2 essentials only | look, explore, move, help expansion. Skip attack/use/rest until their phases. Simpler scope. | |

**User's choice:** Full set per ROADMAP
**Notes:** Add all commands with stubs. Attack/use/rest print "尚未实现" for now.

---

## Data File Scope

### Data Files

| Option | Description | Selected |
|--------|-------------|----------|
| All 6 per REQUIREMENTS | monsters.json, items.json, classes.json (update), spells.json, random_tables.json. All SRD 5.2.1 content. Needed for scenarios. | ✓ |
| Monsters + items only | Just what scenarios directly reference. Spells and random tables deferred. Minimal viable data. | |
| Monsters + items + spells | Core combat data. Random tables deferred. Mage needs spells for scenarios. | |

**User's choice:** All 6 per REQUIREMENTS
**Notes:** Complete data layer for scenarios. All SRD 5.2.1 content.

### Data Scale

| Option | Description | Selected |
|--------|-------------|----------|
| Scenario-sufficient | 5-8 monsters, 10-15 items, 6-8 spells, 3-4 random tables. Enough to support the 3 scenarios. Can expand later. | ✓ |
| Full SRD set | 30+ monsters, 50+ items, all SRD spells. Comprehensive but large effort for Phase 2. | |
| Minimal — 3 of each | Just enough for one scenario each. Absolute minimum viable. | |

**User's choice:** Scenario-sufficient
**Notes:** Enough to support the 3 scenarios. Can expand later.

### Mage Spells

| Option | Description | Selected |
|--------|-------------|----------|
| Add spell list to Mage | Mage class gets a spells list in classes.json referencing spells.json. Scenarios can reference spell effects. Sets up Phase 3 spellcasting. | ✓ |
| Defer spells to Phase 3 | Keep Mage simple in Phase 2. Spells and spellcasting come in Phase 3 combat. Less work now. | |

**User's choice:** Add spell list to Mage
**Notes:** Sets up Phase 3 spellcasting. Mage class gets proper spell references.

### Random Tables

| Option | Description | Selected |
|--------|-------------|----------|
| Encounter + loot tables | Random encounter tables (by scenario), loot tables (by CR), name generators. Supports 'random adventure' feature. | ✓ |
| Loot tables only | Just item drop tables per enemy. Simpler, focused on combat rewards. | |
| Encounter tables only | Random encounter tables per scenario. Supports exploration variety. | |

**User's choice:** Encounter + loot tables
**Notes:** Supports both "random adventure" feature and combat rewards.

---

## Claude's Discretion

- Room exit validation: validate at load time, log warnings for broken exits, don't crash
- Scenario selection menu: numbered list showing title + intro snippet
- Hidden content visibility: hidden objects marked with flag in YAML, become visible after successful explore

## Deferred Ideas

None — discussion stayed within phase scope
