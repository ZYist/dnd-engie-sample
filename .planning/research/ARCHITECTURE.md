# Architecture Patterns: DND Text Adventure Engine

**Domain:** Python terminal-based DND text adventure engine
**Researched:** 2026-05-09
**Confidence:** HIGH (well-established patterns, validated against project requirements)

---

## Executive Summary

This document defines the architecture for a modular Python text adventure engine with D&D 5e mechanics. The architecture follows a layered approach with clear separation between the game loop, state management, command parsing, world model, combat system, and future AI integration points. The design prioritizes extensibility through interface contracts and the command pattern, enabling future LLM and RAG integration without refactoring core systems.

---

## Recommended Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        MAIN ENTRY POINT                         │
│                         main.py                                 │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                        GAME LOOP                                │
│                     game_loop.py                                │
│  ┌─────────┐  ┌─────────┐  ┌──────────┐  ┌─────────────────┐  │
│  │  Input   │→│  Parse   │→│ Execute  │→│     Render       │  │
│  │ (stdin)  │  │ (parser)│  │(executor)│  │(formatter/print)│  │
│  └─────────┘  └─────────┘  └──────────┘  └─────────────────┘  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                     CORE SERVICES LAYER                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐│
│  │   Parser     │  │  Executor   │  │    State Manager        ││
│  │  (commands)  │  │ (dispatch)  │  │ (player/world/game)     ││
│  └─────────────┘  └─────────────┘  └─────────────────────────┘│
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                    GAME SYSTEMS LAYER                           │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐  │
│  │  World   │ │ Combat   │ │  Rules   │ │  Save/Load       │  │
│  │  Model   │ │ System   │ │  Engine  │ │  Serializer      │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                   DATA / KNOWLEDGE LAYER                        │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐  │
│  │ YAML     │ │ JSON     │ │ AI DM    │ │ RAG Knowledge    │  │
│  │ Scenarios│ │ Rules    │ │ (mock)   │ │ (mock retriever) │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Boundaries

### 1. Main Entry Point (`main.py`)

**Responsibility:** Application bootstrap, main menu display, game session lifecycle.

**Communicates with:**
- `game_loop.py` — Creates and starts game sessions
- `save_load.py` — Loads saved games from menu
- `scenarios/` — Lists available scenarios for selection

**Interface:**
```python
def main():
    """Display main menu, handle new/load/random/exit."""
    pass

def start_new_game(scenario_path: str, player_class: str) -> None:
    """Initialize new game session."""
    pass

def load_saved_game(save_path: str) -> None:
    """Restore game from save file."""
    pass
```

---

### 2. Game Loop (`engine/game_loop.py`)

**Responsibility:** Core input-parse-execute-render cycle. Manages game session state.

**Communicates with:**
- `parser.py` — Sends raw input, receives parsed commands
- `executor.py` — Dispatches parsed commands for execution
- `state_manager.py` — Reads/writes game state
- `formatter.py` — Formats output for terminal display

**Pattern:** Classic game loop with turn-based processing.

```python
class GameLoop:
    def __init__(self, state: GameState, parser: CommandParser, executor: CommandExecutor):
        self.state = state
        self.parser = parser
        self.executor = executor
        self.running = True

    def run(self):
        """Main game loop: input → parse → execute → render."""
        while self.running:
            self.render_room_description()
            raw_input = self.get_player_input()
            command = self.parser.parse(raw_input, self.state)
            result = self.executor.execute(command, self.state)
            self.render_result(result)
            if result.should_end_game:
                self.running = False
```

**Key design decisions:**
- Turn-based: Each iteration is one player turn
- State passed explicitly to parser and executor (no global state)
- Result object carries both narrative text and state change instructions
- Game loop owns the "is game over?" check, not the executor

---

### 3. Command Parser (`engine/parser.py`)

**Responsibility:** Convert raw text input into structured Command objects.

**Communicates with:**
- `game_loop.py` — Receives raw input, returns Command
- `state_manager.py` — Reads context for ambiguous commands (e.g., which enemy to attack)

**Pattern:** Keyword matching with synonym resolution and context awareness.

```python
@dataclass
class Command:
    verb: str              # Canonical verb: "move", "attack", "look", etc.
    target: str | None     # Target noun: "north", "goblin", "sword", etc.
    raw_input: str         # Original input for error messages
    tokens: list[str]      # All parsed tokens

class CommandParser:
    def __init__(self):
        self.verb_aliases: dict[str, str] = {}  # "n" → "move", "grab" → "take"
        self.direction_aliases: dict[str, str] = {}  # "n" → "north"

    def parse(self, raw_input: str, state: GameState) -> Command:
        """Parse raw input into Command, using state for context."""
        tokens = raw_input.lower().strip().split()
        verb = self._resolve_verb(tokens[0])
        target = self._resolve_target(tokens[1:], state) if len(tokens) > 1 else None
        return Command(verb=verb, target=target, raw_input=raw_input, tokens=tokens)

    def register_verb(self, canonical: str, *aliases: str):
        """Register verb with synonyms."""
        for alias in [canonical] + list(aliases):
            self.verb_aliases[alias] = canonical
```

**Extensibility:** New verbs added via `register_verb()`. No core loop changes needed.

**Chinese language consideration:** Parser must handle Chinese command input. Use keyword mapping for Chinese verbs (e.g., "攻击" → "attack", "查看" → "look"). Tokenization differs from English — may need character-level or jieba-based splitting for robustness.

---

### 4. Command Executor (`engine/executor.py`)

**Responsibility:** Dispatch parsed commands to appropriate game systems. Central coordinator.

**Communicates with:**
- `parser.py` — Receives Command objects
- `state_manager.py` — Reads and writes game state
- `combat.py` — Dispatches combat commands
- `world_model.py` — Dispatches movement and exploration commands
- `rules_engine.py` — Validates actions before execution

**Pattern:** Command dispatch with validation gate.

```python
@dataclass
class CommandResult:
    narrative: str           # Text to display to player
    state_changes: dict      # Structured state mutations (applied by state_manager)
    should_end_game: bool    # Whether game should end
    error: str | None        # Error message if command failed

class CommandExecutor:
    def __init__(self, rules_engine: RulesEngine):
        self.rules_engine = rules_engine
        self.handlers: dict[str, Callable] = {}

    def register_handler(self, verb: str, handler: Callable):
        """Register handler for a verb."""
        self.handlers[verb] = handler

    def execute(self, command: Command, state: GameState) -> CommandResult:
        """Execute command: validate → dispatch → return result."""
        # 1. Validate action against rules
        validation = self.rules_engine.validate(command, state)
        if not validation.valid:
            return CommandResult(narrative=validation.reason, state_changes={}, ...)

        # 2. Dispatch to handler
        handler = self.handlers.get(command.verb, self._unknown_command)
        return handler(command, state)
```

**Critical design rule:** Executor returns `CommandResult` with structured `state_changes` dict. The `state_manager` applies changes, NOT the executor. This keeps state mutation centralized and auditable.

---

### 5. State Manager (`engine/state_manager.py`)

**Responsibility:** Single source of truth for all game state. All state mutations go through this component.

**Communicates with:**
- `executor.py` — Receives state change instructions
- `save_load.py` — Provides serializable state snapshot
- `combat.py` — Reads/writes combat-related state
- `world_model.py` — Reads current room, writes player location

**Pattern:** Centralized state container with structured mutation API.

```python
@dataclass
class PlayerState:
    name: str
    player_class: str  # "fighter", "ranger", "mage"
    level: int
    hp: int
    max_hp: int
    abilities: dict[str, int]  # {"str": 16, "dex": 14, ...}
    inventory: list[dict]      # [{"name": "sword", "quantity": 1, ...}]
    gold: int
    current_room: str          # Room ID
    flags: dict[str, Any]      # Scenario-specific flags

@dataclass
class WorldState:
    scenario_id: str
    rooms: dict[str, Room]     # room_id → Room object
    enemies: dict[str, Enemy]  # enemy_id → Enemy (alive ones)
    items: dict[str, Item]     # item_id → Item (unpicked ones)
    visited_rooms: set[str]

@dataclass
class GameState:
    player: PlayerState
    world: WorldState
    turn_count: int
    game_log: list[str]        # Recent narrative log

class StateManager:
    def __init__(self, state: GameState):
        self.state = state

    def apply_changes(self, changes: dict) -> None:
        """Apply structured state changes from CommandResult."""
        # Changes dict uses dot-notation keys: "player.hp" → -5, "world.rooms.torchlit_hall.explored" → True
        for key, value in changes.items():
            self._set_nested(key, value)

    def snapshot(self) -> dict:
        """Return serializable snapshot for save."""
        return asdict(self.state)
```

**Why centralized state mutation matters:**
1. AI DM cannot corrupt state (it only produces narrative text, not state changes)
2. Save/load is straightforward (one object to serialize)
3. Debugging is easier (all changes logged and auditable)
4. Rules engine can validate any proposed change before application

---

### 6. World Model (`engine/world_model.py`)

**Responsibility:** Room graph, movement, exploration, item interactions.

**Communicates with:**
- `state_manager.py` — Reads current room, writes player location
- `scenarios/*.yaml` — Loads room definitions
- `data/items.json` — References item definitions

**Pattern:** Directed graph with YAML-loaded nodes.

```python
@dataclass
class Exit:
    direction: str       # "north", "south", etc.
    target_room: str     # Room ID
    locked: bool = False
    required_item: str | None = None  # Key item ID
    description: str = ""

@dataclass
class Room:
    id: str
    name: str
    description: str
    exits: list[Exit]
    items: list[str]         # Item IDs present in room
    enemies: list[str]       # Enemy IDs present in room
    checks: list[dict]       # Ability checks available
    explored: bool = False
    flags: dict[str, Any]    # Room-specific state

class WorldModel:
    def __init__(self, rooms: dict[str, Room]):
        self.rooms = rooms

    def get_room(self, room_id: str) -> Room:
        """Get room by ID."""
        return self.rooms[room_id]

    def get_exits(self, room_id: str) -> list[Exit]:
        """Get available exits from room."""
        room = self.rooms[room_id]
        return [e for e in room.exits if not e.locked or self._can_unlock(e)]

    def move_player(self, direction: str, state: GameState) -> tuple[bool, str]:
        """Attempt to move player. Returns (success, narrative)."""
        room = self.rooms[state.player.current_room]
        exit = self._find_exit(room, direction)
        if not exit:
            return False, "There is no exit in that direction."
        if exit.locked and not self._can_unlock(exit, state):
            return False, "The way is locked."
        state.player.current_room = exit.target_room
        return True, self._describe_room(self.rooms[exit.target_room])
```

**YAML scenario format:**
```yaml
scenario:
  id: "blackstone_dungeon"
  name: "黑石地牢逃亡"
  starting_room: "entrance"

rooms:
  entrance:
    name: "地牢入口"
    description: "潮湿的石室，北面有一扇铁门。"
    exits:
      - direction: "north"
        target: "torchlit_hall"
    items: ["rusty_key"]
    enemies: []
    checks: []
```

**Graph structure:** Rooms are nodes, exits are directed edges. No need for NetworkX — simple dict lookup is sufficient for this scale. Room IDs are strings, enabling easy YAML authoring.

---

### 7. Combat System (`engine/combat.py`)

**Responsibility:** Turn-based D&D 5e combat mechanics. Initiative, attack rolls, damage, enemy AI.

**Communicates with:**
- `state_manager.py` — Reads player stats, writes HP changes
- `rules_engine.py` — Uses dice system, AC calculations
- `data/monsters.json` — Loads enemy definitions

**Pattern:** State machine for combat phases.

```python
class CombatState(Enum):
    INITIATIVE = "initiative"
    PLAYER_TURN = "player_turn"
    ENEMY_TURN = "enemy_turn"
    RESOLVED = "resolved"

class CombatSystem:
    def __init__(self, rules_engine: RulesEngine):
        self.rules_engine = rules_engine
        self.state = CombatState.INITIATIVE
        self.turn_order: list[str] = []  # Entity IDs in initiative order
        self.current_turn_index: int = 0

    def start_combat(self, player: PlayerState, enemies: list[Enemy]) -> str:
        """Initialize combat, roll initiative."""
        self.state = CombatState.INITIATIVE
        # Roll initiative for all participants
        initiatives = self._roll_initiative(player, enemies)
        self.turn_order = sorted(initiatives, key=lambda x: x[1], reverse=True)
        self.state = CombatState.PLAYER_TURN
        return self._format_combat_start(initiatives)

    def player_attack(self, target_id: str, state: GameState) -> CommandResult:
        """Execute player's attack action."""
        attack_roll = self.rules_engine.attack_roll(state.player)
        target = state.world.enemies[target_id]
        if attack_roll >= target.ac:
            damage = self.rules_engine.roll_damage(state.player)
            target.hp -= damage
            narrative = f"你命中了{target.name}，造成{damage}点伤害！"
            if target.hp <= 0:
                narrative += f"\n{target.name}被击败了！"
                # Process death drops
                drops = self._process_death_drops(target, state)
                narrative += drops
        else:
            narrative = f"你的攻击未命中{target.name}。"
        return CommandResult(narrative=narrative, state_changes={...}, ...)

    def enemy_turn(self, state: GameState) -> CommandResult:
        """Execute enemy AI actions."""
        # Simple AI: attack player if in same room
        pass
```

**D&D 5e mechanics implemented:**
- Initiative: d20 + DEX modifier
- Attack roll: d20 + attack bonus vs AC
- Damage: weapon dice + modifier
- Saving throws: d20 + ability modifier vs DC
- Advantage/disadvantage: roll 2d20, take higher/lower

**Combat flow:**
1. Player enters room with enemy → combat initiates
2. Initiative rolled for all participants
3. Turns alternate: player acts, then enemies act
4. Combat ends when all enemies dead (victory) or player dead/escaped (defeat/escape)

---

### 8. Rules Engine (`engine/rules_engine.py`)

**Responsibility:** D&D 5e SRD mechanics. Dice rolling, ability checks, attack calculations, validation.

**Communicates with:**
- `combat.py` — Provides dice and calculation functions
- `executor.py` — Validates proposed actions
- `data/*.json` — Loads rule data (classes, spells, items)

**Pattern:** Pure functions for calculations, validation functions for action gating.

```python
class RulesEngine:
    def __init__(self, rule_data: dict):
        self.classes = rule_data["classes"]
        self.items = rule_data["items"]
        self.monsters = rule_data["monsters"]

    # --- Dice System ---
    def roll_d20(self) -> int:
        """Roll a d20."""
        return random.randint(1, 20)

    def roll_dice(self, expression: str) -> int:
        """Parse and roll dice expression like '2d6+4'."""
        # Use d20 library or custom parser
        pass

    def ability_check(self, ability: str, dc: int, player: PlayerState) -> tuple[bool, int]:
        """Make an ability check. Returns (success, roll_total)."""
        modifier = self._get_modifier(player.abilities[ability])
        roll = self.roll_d20()
        total = roll + modifier
        return (total >= dc, total)

    def attack_roll(self, attacker: PlayerState | Enemy) -> int:
        """Calculate attack roll total."""
        pass

    # --- Validation ---
    def validate(self, command: Command, state: GameState) -> ValidationResult:
        """Validate whether a command is legal in current state."""
        # Check: can player attack? (in combat, has weapon)
        # Check: can player move? (exit exists, not locked)
        # Check: can player use item? (item in inventory)
        pass
```

**Design principle:** Rules engine is stateless — it takes inputs and returns outputs. It does NOT modify game state. This makes it testable and auditable.

---

### 9. Save/Load System (`engine/save_load.py`)

**Responsibility:** Serialize/deserialize game state to/from JSON files.

**Communicates with:**
- `state_manager.py` — Takes snapshots, restores state

**Pattern:** JSON serialization with versioned schema.

```python
class SaveManager:
    SAVE_DIR = "saves/"
    SAVE_VERSION = 1

    def save_game(self, state: GameState, slot_name: str) -> str:
        """Save game state to JSON file."""
        save_data = {
            "version": self.SAVE_VERSION,
            "timestamp": datetime.now().isoformat(),
            "state": self._serialize_state(state)
        }
        filepath = os.path.join(self.SAVE_DIR, f"{slot_name}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)
        return filepath

    def load_game(self, slot_name: str) -> GameState:
        """Load game state from JSON file."""
        filepath = os.path.join(self.SAVE_DIR, f"{slot_name}.json")
        with open(filepath, "r", encoding="utf-8") as f:
            save_data = json.load(f)
        # Version migration if needed
        if save_data["version"] < self.SAVE_VERSION:
            save_data = self._migrate(save_data)
        return self._deserialize_state(save_data["state"])

    def _serialize_state(self, state: GameState) -> dict:
        """Convert GameState to JSON-serializable dict."""
        return {
            "player": asdict(state.player),
            "world": self._serialize_world(state.world),
            "turn_count": state.turn_count,
            "game_log": state.game_log[-50:]  # Keep last 50 entries
        }
```

**Why JSON over pickle:**
- Human-readable (players can inspect/modify saves)
- Safe (no arbitrary code execution risk)
- Portable across Python versions
- Version migration is straightforward

**Version migration pattern:** Include version number in save files. When loading, check version and apply migration functions if schema changed.

---

### 10. AI DM Interface (`dm/dm_engine.py`, `dm/prompt_builder.py`, `dm/response_parser.py`)

**Responsibility:** Interface for AI-generated narrative. v1 uses mock implementation; architecture ready for LLM swap.

**Communicates with:**
- `executor.py` — Receives context about current game situation
- `state_manager.py` — Reads state for prompt construction (READ ONLY)
- `knowledge/retriever.py` — Retrieves relevant lore/rules for context

**Pattern:** Strategy pattern with mock/real implementations.

```python
# dm/dm_engine.py
class DMEngine(ABC):
    """Abstract interface for AI DM."""

    @abstractmethod
    def generate_narrative(self, context: DMContext) -> DMResponse:
        """Generate narrative text for current situation."""
        pass

    @abstractmethod
    def generate_combat_narrative(self, combat_context: CombatContext) -> str:
        """Generate flavor text for combat actions."""
        pass

@dataclass
class DMContext:
    """Context provided to AI DM for narrative generation."""
    current_room: Room
    player_state: PlayerState  # Read-only copy
    recent_events: list[str]   # Last N game log entries
    relevant_knowledge: list[str]  # From RAG retriever
    command: Command           # What player just did
    command_result: CommandResult  # Result of the action

@dataclass
class DMResponse:
    """Response from AI DM."""
    narrative: str             # Narrative text to display
    suggestions: list[str]     # Suggested actions (displayed as hints)
    # NOTE: No state changes! DM cannot modify game state.

# dm/mock_dm.py
class MockDMEngine(DMEngine):
    """v1 mock implementation with template-based narrative."""

    def generate_narrative(self, context: DMContext) -> DMResponse:
        # Use templates with variable substitution
        template = self._select_template(context.command.verb, context.current_room)
        narrative = template.format(
            room_name=context.current_room.name,
            player_name=context.player_state.name,
            # ...
        )
        return DMResponse(narrative=narrative, suggestions=[])
```

**Critical constraint:** AI DM produces `DMResponse` with only narrative text and suggestions. It CANNOT produce state changes. All mutations go through `rules_engine.py` → `state_manager.py`. This prevents LLM hallucinations from corrupting game state.

**Future LLM swap:** Replace `MockDMEngine` with `LLMDMEngine` that calls OpenAI/Claude API. Interface stays identical.

---

### 11. RAG Knowledge System (`knowledge/ingest.py`, `knowledge/chunker.py`, `knowledge/retriever.py`, `knowledge/vector_store.py`)

**Responsibility:** Retrieve relevant D&D lore, rules, and context for AI DM prompts.

**Communicates with:**
- `dm/prompt_builder.py` — Provides retrieved context for prompts
- `knowledge/sources/` — Raw source text files

**Pattern:** Interface-based retriever with mock/real implementations.

```python
# knowledge/retriever.py
class Retriever(ABC):
    """Abstract interface for knowledge retrieval."""

    @abstractmethod
    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievalResult]:
        """Retrieve relevant knowledge chunks."""
        pass

@dataclass
class RetrievalResult:
    content: str       # The retrieved text chunk
    source: str        # Source document name
    score: float       # Relevance score (0-1)
    metadata: dict     # Additional metadata

# knowledge/mock_retriever.py
class MockRetriever(Retriever):
    """v1 mock implementation with keyword-based retrieval."""

    def __init__(self, chunks: list[dict]):
        self.chunks = chunks  # Pre-loaded chunks from ingest

    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievalResult]:
        # Simple keyword matching
        scored = []
        for chunk in self.chunks:
            score = self._keyword_score(query, chunk["content"])
            if score > 0:
                scored.append(RetrievalResult(
                    content=chunk["content"],
                    source=chunk["source"],
                    score=score,
                    metadata=chunk.get("metadata", {})
                ))
        return sorted(scored, key=lambda x: x.score, reverse=True)[:top_k]

# knowledge/chunker.py
class DocumentChunker:
    """Chunk strategy: semantic sections, not fixed-size."""

    def chunk_document(self, filepath: str) -> list[dict]:
        """Split document into semantic chunks."""
        # Strategy: split by headers (## or ###), preserve section context
        # Each chunk includes: content, source, section_header, metadata
        pass

# knowledge/ingest.py
class KnowledgeIngester:
    """Ingest source documents into retrievable chunks."""

    def ingest_directory(self, source_dir: str) -> list[dict]:
        """Process all files in source directory."""
        pass
```

**Chunking strategy for D&D content:**
- Split by semantic sections (headers), not fixed token count
- Preserve section hierarchy (chapter → section → subsection)
- Include metadata: source document, section type (rule/lore/monster/item)
- Chunk size: ~500-1000 tokens per chunk (balances context vs. precision)

**Future vector store swap:** Replace `MockRetriever` with ChromaDB/FAISS-backed retriever. Interface stays identical.

---

## Data Flow

### Primary Game Loop Flow

```
Player Input (stdin)
       │
       ▼
  CommandParser.parse(raw_input, state) → Command
       │
       ▼
  RulesEngine.validate(command, state) → ValidationResult
       │
       ▼ (if valid)
  CommandExecutor.execute(command, state) → CommandResult
       │
       ├──► WorldModel (for movement/exploration)
       ├──► CombatSystem (for combat actions)
       └──► RulesEngine (for ability checks)
       │
       ▼
  StateManager.apply_changes(CommandResult.state_changes)
       │
       ▼
  DMEngine.generate_narrative(context) → DMResponse
       │
       ▼
  Formatter.render(CommandResult + DMResponse) → Terminal Output
```

### AI DM Integration Flow (Future)

```
Game Context (room, player, recent events)
       │
       ▼
  Retriever.retrieve(query) → Relevant knowledge chunks
       │
       ▼
  PromptBuilder.build_prompt(context, knowledge) → LLM Prompt
       │
       ▼
  LLM API call → Raw response
       │
       ▼
  ResponseParser.parse(raw_response) → DMResponse
       │
       ▼ (narrative only, no state changes)
  Formatter.render(DMResponse) → Terminal Output
```

### Save/Load Flow

```
SAVE:
  StateManager.snapshot() → dict
       │
       ▼
  SaveManager.save_game(state, slot) → JSON file

LOAD:
  SaveManager.load_game(slot) → dict
       │
       ▼
  StateManager.restore(dict) → GameState
       │
       ▼
  GameLoop resumes with restored state
```

---

## Module Dependency Graph

```
main.py
  ├── engine/game_loop.py
  │     ├── engine/parser.py
  │     ├── engine/executor.py
  │     │     ├── engine/rules_engine.py
  │     │     ├── engine/combat.py
  │     │     │     └── engine/rules_engine.py
  │     │     └── engine/world_model.py
  │     ├── engine/state_manager.py
  │     └── engine/formatter.py
  ├── engine/save_load.py
  │     └── engine/state_manager.py
  ├── dm/dm_engine.py (interface)
  ├── dm/mock_dm.py (implementation)
  │     ├── dm/prompt_builder.py
  │     └── knowledge/retriever.py (interface)
  ├── knowledge/mock_retriever.py (implementation)
  │     └── knowledge/chunker.py
  └── data/*.json (rule data)
  └── scenarios/*.yaml (world data)
```

**Dependency rules:**
- Dependencies flow downward only (no circular dependencies)
- Interfaces (ABCs) define contracts between layers
- Mock implementations replace real ones via dependency injection
- `rules_engine.py` is the ONLY component that validates state mutations
- `state_manager.py` is the ONLY component that applies state mutations

---

## Suggested Build Order

Based on dependency analysis, components should be built in this order:

### Phase 1: Core Foundation (no dependencies)
1. **`engine/rules_engine.py`** — Dice system, ability checks, attack calculations
2. **`data/*.json`** — Rule data files (classes, items, monsters)
3. **`engine/state_manager.py`** — GameState dataclasses and mutation API

### Phase 2: World Model (depends on Phase 1)
4. **`engine/world_model.py`** — Room graph, movement, exploration
5. **`scenarios/*.yaml`** — First scenario definition

### Phase 3: Command System (depends on Phase 1-2)
6. **`engine/parser.py`** — Command parsing with keyword matching
7. **`engine/executor.py`** — Command dispatch and validation

### Phase 4: Game Loop (depends on Phase 1-3)
8. **`engine/formatter.py`** — Terminal output formatting
9. **`engine/game_loop.py`** — Core input-parse-execute-render cycle
10. **`main.py`** — Entry point with main menu

### Phase 5: Combat (depends on Phase 1-4)
11. **`engine/combat.py`** — Turn-based combat system
12. **Integration** — Wire combat into executor and game loop

### Phase 6: Persistence (depends on Phase 1-4)
13. **`engine/save_load.py`** — JSON serialization/deserialization

### Phase 7: AI DM Architecture (depends on Phase 1-6, can be mock)
14. **`dm/dm_engine.py`** — Abstract interface
15. **`dm/mock_dm.py`** — Template-based mock implementation
16. **`dm/prompt_builder.py`** — Prompt construction (for future LLM)

### Phase 8: RAG Architecture (depends on Phase 7)
17. **`knowledge/chunker.py`** — Document chunking
18. **`knowledge/retriever.py`** — Abstract interface
19. **`knowledge/mock_retriever.py`** — Keyword-based mock
20. **`knowledge/ingest.py`** — Document ingestion pipeline

### Phase 9: Content & Polish
21. **Additional scenarios** — Misty Forest, Wizard Tower
22. **Chinese language polish** — All UI text, error messages, narrative
23. **`scripts/find_open_sources.py`** — Source discovery tool
24. **`docs/sources.md`** — License documentation

---

## Anti-Patterns to Avoid

### 1. Global State
**What:** Using module-level variables or singletons for game state.
**Why bad:** Makes testing impossible, creates hidden dependencies, breaks save/load.
**Instead:** Pass state explicitly through function parameters and constructor injection.

### 2. AI DM with State Mutation Authority
**What:** Allowing the AI/LLM to directly modify HP, inventory, or world state.
**Why bad:** LLMs hallucinate. A hallucinated HP change could kill the player or break game balance.
**Instead:** AI DM produces narrative text ONLY. All state changes go through `rules_engine.py` validation.

### 3. God Class Game Loop
**What:** Putting all game logic (parsing, execution, rendering, state management) in the game loop.
**Why bad:** Unmaintainable, untestable, impossible to extend.
**Instead:** Game loop is a thin coordinator. Each system has a single responsibility.

### 4. Hardcoded Room Connections
**What:** Defining room exits in Python code instead of data files.
**Why bad:** Adding new scenarios requires code changes. Non-programmers can't author content.
**Instead:** All world data in YAML files. Engine is data-driven.

### 5. Pickle for Save Files
**What:** Using Python pickle for game serialization.
**Why bad:** Security risk (arbitrary code execution), version fragility, not human-readable.
**Instead:** Use JSON with explicit serialization/deserialization and version numbers.

### 6. Synchronous LLM Calls in Game Loop
**What:** Calling LLM API directly in the main game loop thread.
**Why bad:** Blocks game while waiting for API response (could be 5-30 seconds).
**Instead:** Use async/await or threading for LLM calls. Show "thinking..." indicator.

---

## Scalability Considerations

| Concern | At 3 Scenarios (v1) | At 20 Scenarios | At 100+ Scenarios |
|---------|---------------------|-----------------|-------------------|
| Room loading | Load all on start | Load all on start (still small) | Lazy load per room |
| State size | ~KB | ~KB | ~KB-MB |
| Save files | Single JSON | Single JSON | Single JSON with compression |
| Rule data | All in memory | All in memory | Consider lazy loading |
| Knowledge base | Mock keyword search | Mock keyword search | Real vector DB needed |
| AI DM | Mock templates | Mock templates | Real LLM with caching |

---

## Testing Strategy

### Unit Tests (per component)
- `test_rules_engine.py` — Dice rolling, ability checks, attack calculations
- `test_parser.py` — Command parsing, synonym resolution, Chinese input
- `test_world_model.py` — Room navigation, exit locking, item pickup
- `test_combat.py` — Initiative, attack resolution, enemy AI
- `test_state_manager.py` — State mutations, snapshot/restore
- `test_save_load.py` — Serialization, version migration

### Integration Tests
- `test_game_loop.py` — Full input-parse-execute-render cycle
- `test_scenario_loading.py` — YAML loading and validation
- `test_combat_integration.py` — Full combat encounter from start to finish

### Mock Strategy
- Mock `DMEngine` returns deterministic narrative (no LLM calls in tests)
- Mock `Retriever` returns empty results (no file I/O in tests)
- Test with real YAML scenarios (integration tests)

---

## Sources

- **Game Programming Patterns** by Robert Nystrom — Command pattern, game loop, state machine patterns
- **Evennia** — Python MUD engine architecture, room graph design, Django ORM persistence
- **Microsoft TextWorld** — Python text adventure framework, state management patterns
- **D&D 5e SRD** — Rules mechanics reference (OGL 1.0a, CC-BY 4.0)
- **Python `cmd` module** — Standard library command processing pattern
- **LangChain RAG patterns** — Retriever interface design, chunking strategies
- **Pydantic** — Data validation and serialization patterns
- **Community patterns** — AI Dungeon architecture analysis, LLM game master design patterns

---

*Research confidence: HIGH — All patterns are well-established in the Python game development ecosystem. Architecture directly maps to project requirements in PROJECT.md. Build order reflects actual dependency chains.*
