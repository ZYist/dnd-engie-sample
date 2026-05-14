# Phase 5: AI DM & RAG Architecture - Context

**Gathered:** 2026-05-13
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase delivers an AI DM narrative layer and RAG knowledge retrieval architecture for the DND text adventure engine. At the end of this phase, the game produces narrative text after player actions using mock/template-based generation, has abstract interfaces ready for future LLM/vector DB swap, and a mock RAG retriever returns relevant lore chunks from a keyword-searchable knowledge base. The AI DM cannot modify game state — all mutations go through rules_engine.py.

</domain>

<decisions>
## Implementation Decisions

### DM触发时机 (DM Trigger Timing)
- **D-01:** 每次操作后触发DM叙述 — 排除纯系统命令 (status, inventory, help, quit, roll, check, save)
- **D-02:** 叙述先行 — DM叙述在前，系统输出在后。先营造氛围再展示系统信息
- **D-03:** game_loop统一调用 — DM在game_loop中调用，不嵌入各个handler。解耦架构

### 叙述响应格式 (Narrative Response Format)
- **D-04:** JSON格式返回 — 只有narrative字段，符合AIDM-07要求
- **D-05:** 降级到默认文本 — DM生成失败时返回默认叙述，游戏永不因DM失败中断
- **D-06:** 基本信息prompt — prompt_builder只收集基本游戏状态，mock阶段足够

### Mock DM模板 (Mock DM Templates)
- **D-07:** 外部模板文件 — 模板放在dm/templates/目录下的文件中，运行时加载。方便修改
- **D-08:** 按命令类型分 — 每个命令类型（attack/move/explore/use等）都有对应的模板
- **D-09:** 多变体随机选择 — 每个场景有多个模板变体，随机选一个。避免重复感
- **D-10:** YAML带条件逻辑 — 模板是YAML格式，包含叙述文本+条件（如HP低于30%时显示不同文本）

### RAG知识内容 (RAG Knowledge Content)
- **D-11:** 仅SRD规则内容 — knowledge/sources/只包含从SRD提取的D&D规则（法术、怪物、职业等）
- **D-12:** 按主题分块 — 每个法术一块、每个怪物一块、每个职业一块。语义完整
- **D-13:** 关键词 + 可扩展接口 — Mock使用关键词匹配，接口设计为未来可替换为向量检索

### Claude's Discretion
- DM engine模块结构：Claude decides — dm_engine.py, prompt_builder.py, response_parser.py, mock_dm.py
- RAG模块结构：Claude decides — ingest.py, chunker.py, retriever.py, vector_store.py
- 模板文件命名：Claude decides — 按命令类型命名（attack.yaml, move.yaml, explore.yaml等）

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project Context
- `.planning/PROJECT.md` — Project vision, core value, constraints, key decisions
- `.planning/REQUIREMENTS.md` — 65 v1 requirements; Phase 5 covers AIDM-01..07, RAG-01..07 (14 total)
- `.planning/ROADMAP.md` — Phase 5 goal, success criteria, requirement mapping

### Prior Phase Context
- `.planning/phases/01-foundation-character-system/01-CONTEXT.md` — Phase 1 decisions (character creation, PlayerState)
- `.planning/phases/02-world-navigation-scenarios/02-CONTEXT.md` — Phase 2 decisions (YAML scenarios, command parser)
- `.planning/phases/03-combat-system/03-CONTEXT.md` — Phase 3 decisions (combat state, equipment, loot)
- `.planning/phases/04-persistence-save-system/04-CONTEXT.md` — Phase 4 decisions (save/load, PlayerState.to_dict())

### Existing Code
- `engine/rules_engine.py` — Pure functions: roll_d20, roll_dice, ability_check, attack_roll
- `engine/state_manager.py` — PlayerState dataclass with to_dict() method
- `engine/world_model.py` — WorldModel, Room, RoomEnemy dataclasses
- `main.py` — Game loop, command registry, all handlers with 4-arg signature

### D&D Content
- SRD 5.2.1 under CC-BY 4.0 — Primary content source for knowledge base

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `PlayerState.to_dict()` — ready for JSON serialization, can feed DM prompt context
- `WorldModel` — has current_room, scenario_data, all rooms accessible for DM context
- `COMMANDS` dict in main.py — command type detection for template selection
- `load_classes()`, `load_items()`, `load_monsters()` — existing JSON loading patterns for knowledge base

### Established Patterns
- 4-argument command handler signature — (console, player, args, world_model)
- Chinese-first UI with English aliases
- Rich Console for all output — use console.print() with markup
- Pure function rules engine — DM cannot mutate state
- Flag-based state tracking — player.flags dict for persistent state
- JSON data loading with utf-8 encoding — existing pattern

### Integration Points
- `main.py:game_loop()` — DM call site after each command execution
- New directory: `dm/` — DM engine, prompt builder, response parser, mock DM
- New directory: `dm/templates/` — YAML template files per command type
- New directory: `knowledge/` — ingest, chunker, retriever, vector_store
- New directory: `knowledge/sources/` — SRD rule content files

</code_context>

<specifics>
## Specific Ideas

No specific requirements beyond what's captured in decisions above — standard mock AI DM architecture with template-based narrative generation and keyword-based RAG retrieval.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>

---

*Phase: 5-AI DM & RAG Architecture*
*Context gathered: 2026-05-13*
