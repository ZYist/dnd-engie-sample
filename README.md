# DND 文字冒险引擎

一个基于 Python 终端的交互式 DND 文字冒险引擎。玩家通过输入文本命令进行冒险，引擎响应以叙事、属性检定、战斗结果和状态变化。场景从 YAML 文件加载，规则基于 D&D 5e SRD。

## 特性

- **角色创建** — 选择职业（战士、游侠、法师），使用标准数组分配六项属性
- **场景探索** — 在房间之间导航，搜索隐藏物品，触发剧情事件
- **回合制战斗** — 先攻掷骰、攻击检定、伤害计算、借机攻击、战利品掉落
- **属性检定** — d20 + 调整值 vs DC，支持六种属性
- **存档系统** — 5 个存档位，支持覆盖确认
- **骰子引擎** — 支持 NdS、NdS+M、NdS-M 格式
- **中文界面** — 全中文 UI，命令支持中英文同义词

## 快速开始

### 环境要求

- Python >= 3.10

### 安装

```bash
# 克隆或下载项目后，安装依赖
pip install -r requirements.txt
```

### 运行

```bash
python main.py
```

主菜单提供四个选项：
1. **新游戏** — 选择场景并创建角色
2. **读取存档** — 从已有存档继续冒险
3. **随机冒险** — 随机选择一个场景
4. **退出**

## 游戏命令

| 命令 | 中文别名 | 说明 |
|------|----------|------|
| `status` | 状态 / 属性 | 查看角色状态表 |
| `inventory` | 背包 / 物品 | 查看背包物品 |
| `look` | 查看 / 看 / 观察 | 查看当前房间 |
| `explore` | 探索 / 搜索 / 调查 | 搜索房间发现隐藏内容 |
| `move <方向>` | 移动 / 走 / 去 | 向指定方向移动（北/南/东/西） |
| `attack` | 攻击 / 打 | 攻击房间内的敌人 |
| `use <物品>` | 使用 / 用 | 使用背包中的物品（如药水） |
| `rest` | 休息 / 休整 | 休息恢复 |
| `save` | 保存 / 存档 | 保存游戏进度 |
| `roll <表达式>` | 掷骰 | 掷骰子（如 `roll 2d6+4`） |
| `check <属性> <DC>` | 检定 | 进行属性检定（如 `check 力量 10`） |
| `help` | 帮助 / 指令 | 显示帮助信息 |
| `quit` | 退出 / 结束 | 退出游戏 |

## 项目结构

```
dnd_engie/
├── main.py                  # 入口文件，主菜单与游戏循环
├── requirements.txt         # Python 依赖
├── engine/                  # 核心引擎模块
│   ├── combat.py            # 战斗系统（先攻、回合、借机攻击）
│   ├── command_parser.py    # 命令解析与同义词匹配
│   ├── formatter.py         # 终端格式化输出（Rich）
│   ├── rules_engine.py      # 规则引擎（骰子、检定、攻击、伤害、AC、战利品）
│   ├── save_manager.py      # 存档管理
│   ├── scenario_loader.py   # YAML 场景加载
│   ├── state_manager.py     # 玩家状态（属性、HP、背包）
│   └── world_model.py       # 世界模型（房间图、导航）
├── data/                    # 游戏数据（JSON）
│   ├── classes.json         # 职业定义（战士、游侠、法师）
│   ├── items.json           # 物品定义（武器、护甲、药水等）
│   ├── monsters.json        # 怪物数据
│   ├── random_tables.json   # 随机表
│   └── spells.json          # 法术数据
├── scenarios/               # 场景文件（YAML）
│   ├── blackstone_dungeon.yaml
│   ├── misty_forest.yaml
│   └── wizard_tower.yaml
├── saves/                   # 存档目录
├── tests/                   # 单元测试
├── dm/                      # AI DM 模块（预留）
└── knowledge/               # 知识库（预留 RAG）
```

## 场景格式

场景使用 YAML 文件定义，包含以下结构：

```yaml
title: "场景标题"
intro: "场景介绍文本"
starting_room: "起始房间ID"
rooms:
  - id: "room_1"
    name: "房间名称"
    description: "房间描述"
    exits:
      北: "room_2"
      南: "room_3"
    objects:
      - id: "chest"
        name: "木箱"
        description: "一个老旧的木箱"
    enemies:
      - id: "goblin_1"
        name: "地精"
        ac: 13
        hp: 7
        attack_bonus: 3
        damage: "1d6+1"
    checks:
      - ability: "wisdom"
        dc: 12
        description: "你仔细搜索房间..."
        reveal_objects: ["hidden_key"]
endings:
  - condition: "flag:escaped"
    text: "你成功逃出了地牢！"
```

## 扩展开发

### 添加新场景

在 `scenarios/` 目录下创建新的 YAML 文件，引擎会自动加载。

### 添加新职业

编辑 `data/classes.json`，添加职业定义：

```json
{
  "paladin": {
    "name": "圣武士",
    "hit_die": 10,
    "proficiency_bonus": 2
  }
}
```

### 添加新物品

编辑 `data/items.json`，添加物品定义：

```json
{
  "magic_sword": {
    "name": "魔法剑",
    "type": "weapon",
    "damage": "1d8",
    "properties": ["melee"]
  }
}
```

### 添加新怪物

编辑 `data/monsters.json`，添加怪物数据：

```json
{
  "dragon": {
    "name": "红龙",
    "ac": 19,
    "hp": 100,
    "attack_bonus": 10,
    "damage": "2d10+5",
    "loot_tables": {
      "gold": [50, 100],
      "items": [
        {"id": "magic_ring", "chance": 50}
      ]
    }
  }
}
```

## 运行测试

```bash
pytest
```

## 技术栈

| 技术 | 用途 |
|------|------|
| Python >= 3.10 | 运行时 |
| PyYAML 6.0.3 | YAML 场景文件加载 |
| Rich 15.0.0 | 终端彩色输出 |
| prompt-toolkit 3.0.52 | 终端输入处理 |

## D&D SRD 许可

本项目仅使用 D&D SRD 5.2.1（CC-BY 4.0 许可）中的开放内容。不包含 PHB/DMG/MM 等受版权保护的内容。

## 未来规划

- AI DM 集成（LLM 驱动的动态叙事）
- RAG 知识库（规则查询与上下文检索）
- 更多职业与法术系统
- 休息与长休机制
- 多玩家支持
