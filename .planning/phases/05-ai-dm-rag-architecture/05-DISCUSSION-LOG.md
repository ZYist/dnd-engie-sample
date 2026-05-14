# Phase 5: AI DM & RAG Architecture - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-13
**Phase:** 5-AI DM & RAG Architecture
**Areas discussed:** DM触发时机, 叙述响应格式, Mock DM模板, RAG知识内容

---

## DM触发时机

| Option | Description | Selected |
|--------|-------------|----------|
| 每次操作后触发 | DM叙述在前，系统输出在后。排除纯系统命令 | ✓ |
| 仅在关键事件触发 | 只在战斗、探索、对话等场景触发 | |
| 用户主动调用 | 玩家输入特定命令才触发DM | |

**User's choice:** 每次操作后触发
**Notes:** 排除纯系统命令: status, inventory, help, quit, roll, check, save。叙述先行：先营造氛围再展示系统信息。game_loop统一调用，不嵌入各个handler。

---

## 叙述响应格式

| Option | Description | Selected |
|--------|-------------|----------|
| JSON格式 | 只有narrative字段，符合AIDM-07 | ✓ |
| 纯文本格式 | 直接返回叙述字符串 | |
| 结构化JSON | 包含narrative, mood, sound_effect等多字段 | |

**User's choice:** JSON格式（只有narrative字段）
**Notes:** 降级到默认文本：DM生成失败时返回默认叙述，游戏永不因DM失败中断。基本信息prompt：prompt_builder只收集基本游戏状态，mock阶段足够。

---

## Mock DM模板

| Option | Description | Selected |
|--------|-------------|----------|
| 外部模板文件 | dm/templates/目录下的文件，运行时加载 | ✓ |
| Python代码内嵌 | 模板直接写在mock_dm.py里作为字符串常量 | |
| 两者结合 | 常用模板内嵌，复杂模板外置 | |

**User's choice:** 外部模板文件
**Notes:** 按命令类型分（attack/move/explore/use等），每个场景有多个模板变体随机选择，YAML格式带条件逻辑。

### 模板触发分类

| Option | Description | Selected |
|--------|-------------|----------|
| 按命令类型分 | 每个命令类型有对应模板 | ✓ |
| 按游戏状态分 | 战斗中/探索中/对话中等 | |
| 按结果类型分 | 成功/失败/中性 | |

**User's choice:** 按命令类型分

### 随机性

| Option | Description | Selected |
|--------|-------------|----------|
| 多变体随机选择 | 每个场景有多个模板变体，随机选一个 | ✓ |
| 单模板固定 | 每个场景只有一个固定模板 | |
| 固定+随机词汇 | 核心模板固定，加入少量随机词汇替换 | |

**User's choice:** 多变体随机选择

### 模板格式

| Option | Description | Selected |
|--------|-------------|----------|
| YAML带条件逻辑 | 包含叙述文本+条件（如HP低于30%时显示不同文本） | ✓ |
| 纯文本+占位符 | 使用{变量}占位符，由mock_dm.py替换 | |
| JSON格式 | 与AIDM-07的JSON响应格式对齐 | |

**User's choice:** YAML带条件逻辑

---

## RAG知识内容

| Option | Description | Selected |
|--------|-------------|----------|
| 仅SRD规则内容 | 只包含从SRD提取的D&D规则 | ✓ |
| SRD + 自编世界观 | SRD规则 + 黑石地牢、雾林、法师塔的背景故事 | |
| 空目录+接口 | 先放空目录和接口，内容后续填充 | |

**User's choice:** 仅SRD规则内容

### 分块策略

| Option | Description | Selected |
|--------|-------------|----------|
| 按主题分块 | 每个法术一块、每个怪物一块、每个职业一块 | ✓ |
| 固定大小分块 | 按固定字符数分块（如每500字符一块） | |
| 整个文件为一块 | 每个文件作为一个chunk | |

**User's choice:** 按主题分块

### 检索方式

| Option | Description | Selected |
|--------|-------------|----------|
| 关键词 + 可扩展接口 | 关键词匹配，接口设计为可替换 | ✓ |
| 关键词匹配 | 不使用向量，最简单 | |
| 文本相似度 | TF-IDF或BM25等算法 | |

**User's choice:** 关键词 + 可扩展接口

---

## Claude's Discretion

- DM engine模块结构 (dm_engine.py, prompt_builder.py, response_parser.py, mock_dm.py)
- RAG模块结构 (ingest.py, chunker.py, retriever.py, vector_store.py)
- 模板文件命名 (按命令类型命名: attack.yaml, move.yaml, explore.yaml等)

## Deferred Ideas

None — discussion stayed within phase scope
