# Phase 4: Persistence & Save System - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-13
**Phase:** 4-Persistence & Save System
**Areas discussed:** Save/Load UX, Save file content, Error handling, Save file organization

---

## Save/Load UX

| Option | Description | Selected |
|--------|-------------|----------|
| Main menu only | Save in-game, load only from main menu. Clean separation. | ✓ |
| In-game load too | Player can type 'load' during gameplay to swap save files. | |
| Save in-game, load at menu | Save during play, load when launching. | |

**User's choice:** Main menu only
**Notes:** Save command writes file in-game. Load only from main menu option 2.

| Option | Description | Selected |
|--------|-------------|----------|
| Numbered slots with details | Slot number, character name, class, level, scenario title, current room, timestamp | ✓ |
| Numbered slots minimal | Slot number, character name, timestamp | |
| Named saves | Player types a save name | |

**User's choice:** Numbered slots with details
**Notes:** Full details displayed on load screen for identification.

| Option | Description | Selected |
|--------|-------------|----------|
| Confirm overwrite | Player picks slot 1-5, confirm if slot has data | ✓ |
| Auto-pick empty slot | Auto-save to next empty slot, prompt if full | |
| No confirmation | Player picks slot, no confirmation | |

**User's choice:** Confirm overwrite
**Notes:** Standard overwrite confirmation flow.

| Option | Description | Selected |
|--------|-------------|----------|
| Brief confirmation | '已保存到存档X' on save, brief msg on load | ✓ |
| Full state display | Show full character status + room description after load | |
| Save brief + Load full | Save shows brief msg, load shows character sheet + room + last actions | |

**User's choice:** Brief confirmation
**Notes:** Simple feedback, return to game quickly.

---

## Save file content

| Option | Description | Selected |
|--------|-------------|----------|
| Player + scenario ref only | PlayerState + scenario_id + current_room + flags. WorldModel rebuilt from YAML. | ✓ |
| Full world snapshot | Player + per-room combat_state + revealed_objects. Merge saved state into WorldModel. | |
| Event log replay | Player + list of events. Replay events onto fresh WorldModel. | |

**User's choice:** Player + scenario ref only
**Notes:** Simplest approach. World resets on load.

| Option | Description | Selected |
|--------|-------------|----------|
| Enemies respawn on load | No tracking of killed enemies. World resets to YAML defaults. | ✓ |
| Track killed in flags | Store killed enemy IDs in player.flags. Skip on load. | |
| Track killed + revealed | Track both killed enemies and revealed objects. | |

**User's choice:** Enemies respawn on load
**Notes:** Simplest approach, no event tracking needed.

| Option | Description | Selected |
|--------|-------------|----------|
| Standard metadata | timestamp, schema version, player name, class, level, scenario title, current room | ✓ |
| Rich metadata | All above + play time, save count, room display name | |
| Minimal metadata | Just timestamp, version, player name | |

**User's choice:** Standard metadata
**Notes:** Enough for load screen display.

| Option | Description | Selected |
|--------|-------------|----------|
| Flags handle it | Ending flags in player.flags, loading replays ending text | ✓ |
| Track completion separately | Save includes 'completed' boolean | |
| Both approaches | Flags + scenario_completed field | |

**User's choice:** Flags handle it
**Notes:** Ending flags persist naturally in player.flags.

---

## Error handling

| Option | Description | Selected |
|--------|-------------|----------|
| Show error, treat as empty | '存档X损坏，无法读取', slot listed as empty | ✓ |
| Show details, offer delete | Error with details, offer to delete file | |
| Silent skip | Skip corrupted slots in load screen | |

**User's choice:** Show error, treat as empty
**Notes:** Player sees error, can overwrite slot.

| Option | Description | Selected |
|--------|-------------|----------|
| Default fallback | Fill missing fields with defaults (hp=max_hp, empty inventory) | ✓ |
| Treat as corrupt | Show '存档X数据不完整', treat as empty | |
| Partial load with warning | Load available data, warn about missing fields | |

**User's choice:** Default fallback
**Notes:** Player loses some progress but game works.

| Option | Description | Selected |
|--------|-------------|----------|
| Best-effort load | Load anyway, missing fields get defaults | ✓ |
| Reject incompatible | Show '存档版本不兼容', treat as empty | |
| Warn and load | Show warning, load with defaults | |

**User's choice:** Best-effort load
**Notes:** Works for additive schema changes.

| Option | Description | Selected |
|--------|-------------|----------|
| Auto-create on save | Create saves/ directory when saving | ✓ |
| Auto-create on startup | Create on game launch | |
| Error on missing | Show error if directory missing | |

**User's choice:** Auto-create on save
**Notes:** Standard pattern for save systems.

---

## Save file organization

| Option | Description | Selected |
|--------|-------------|----------|
| save_N.json | save_1.json through save_5.json | ✓ |
| slot_N.json | slot_1.json through slot_5.json | |
| save_name_date.json | save_战士_20260513.json | |

**User's choice:** save_N.json
**Notes:** Simple, standard naming.

| Option | Description | Selected |
|--------|-------------|----------|
| 5 slots | Fixed 5 slots | ✓ |
| 3 slots | Fixed 3 slots | |
| 10 slots | Fixed 10 slots | |

**User's choice:** 5 slots
**Notes:** Fixed, simple, sufficient for solo play.

| Option | Description | Selected |
|--------|-------------|----------|
| Integer version | 1, 2, 3. Increment on breaking changes. | ✓ |
| Semantic versioning | 1.0.0, 1.1.0, 2.0.0 | |
| Date-based | 20260513 | |

**User's choice:** Integer version
**Notes:** Easy to compare programmatically.

| Option | Description | Selected |
|--------|-------------|----------|
| utf-8-sig (with BOM) | Consistent with YAML scenario loading from Phase 2 | ✓ |
| utf-8 (no BOM) | Standard utf-8, cleaner for JSON | |

**User's choice:** utf-8-sig (with BOM)
**Notes:** Consistent with existing codebase patterns.

---

## Agent's Discretion

- Save slot display order: show slots 1-5 in order, empty slots marked as `空存档位`
- Atomic write implementation: write to temp file (save_N.json.tmp), then os.replace()
- Load screen input validation: reject non-numeric input, reject slot numbers outside 1-5

## Deferred Ideas

None — discussion stayed within phase scope
