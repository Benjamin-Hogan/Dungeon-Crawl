# MULTIVERSE RPG - DESIGN DOCUMENT
**Version 1.0 - North Star Document**

---

## VISION STATEMENT

A text-based RPG where every playthrough creates ripples across a persistent multiverse. Players create unique characters that determine their story's genre and style, then adventure through heavily-branching narratives with full RPG mechanics. Past choices echo into future runs, building a personal mythology across genres.

---

## CORE PILLARS

### 1. Character-Driven Genre Selection
**Your character IS the story type.**
- Swashbuckling Half-Orc → Pirate Adventure
- Tech-Savvy Elf Netrunner → Cyberpunk Conspiracy
- Grizzled Human Ranger → Wilderness Survival Horror

### 2. Full RPG Mechanics
**Not just story choices - actual gameplay.**
- D&D-style stats (STR, DEX, CON, INT, WIS, CHA)
- Skill checks with dice rolls
- Turn-based combat system
- Equipment and inventory management
- Natural language action parsing

### 3. Heavy Branching Narrative
**Choices matter structurally.**
- Major decisions change story direction
- Multiple endings per story
- Skill checks create organic branching (succeed/fail paths)
- Player input drives action selection

### 4. Persistent Multiverse
**Every run leaves its mark.**
- Past characters become NPCs
- Major events referenced in future runs
- World changes persist (destroyed cities stay destroyed)
- Unlocks new story variants over time

---

## PLAYER EXPERIENCE

### First Time Player Journey

**1. Launch Game**
```
WELCOME TO THE MULTIVERSE
═══════════════════════════
This is your first adventure.
Each choice you make will ripple
across infinite realities...

[BEGIN CHARACTER CREATION]
```

**2. Character Creation (5 minutes)**
- Choose Race (10 options: Human, Elf, Dwarf, Half-Orc, etc.)
- Choose Class (10 options: Fighter, Rogue, Wizard, Swashbuckler, Netrunner, etc.)
- Choose Background (10 options: Pirate, Soldier, Criminal, Hacker, etc.)
- Roll/Assign Stats (6 attributes)
- Pick Starting Equipment (3-5 items)
- Name Your Character

**3. Story Matching**
System evaluates: Race + Class + Background → Genre
```
Calculating story path...
Your character's nature calls to:
▸ THE CURSE OF THE BLOOD PEARL
  A pirate adventure on the high seas
```

**4. Gameplay Loop (30-90 min per run)**
```
┌─────────────────────────────────┬──────────────────┐
│ [Story text appears here]       │  GRAK            │
│                                  │  Half-Orc Pirate │
│ The tavern reeks of rum and     │                  │
│ desperation. A hooded figure     │  HP: 45/45       │
│ watches you from the corner.     │  AC: 14          │
│                                  │                  │
│ What do you do?                  │  STR: 16 (+3)    │
│                                  │  DEX: 12 (+1)    │
│ [Approach the figure]            │  CON: 14 (+2)    │
│ [Order a drink]                  │                  │
│ [Look for exits]                 │  EQUIPMENT       │
│                                  │  • Cutlass       │
│ > I want to intimidate them      │  • Leather Vest  │
│                                  │                  │
│ Rolling Intimidation (CHA+3)...  │  GOLD: 50        │
│ 🎲 d20: 14 + 3 = 17             │                  │
│ DC 15 - Success!                 │                  │
└─────────────────────────────────┴──────────────────┘
```

**5. Run Ends**
- Character death, or
- Story completion (success/failure)
- Major events recorded to multiverse

**6. Between Runs**
```
ADVENTURE COMPLETE
════════════════════
Grak's tale is told...

The multiverse remembers:
▸ You defeated the Pirate King
▸ Port Royale fell to chaos
▸ The Blood Pearl was destroyed

These echoes will shape future adventures.

[START NEW ADVENTURE]
```

**7. Subsequent Playthroughs**
- Create different character → different genre
- See references to previous characters
- Encounter past decisions as world state
- Unlock special storylines based on history

---

## TECHNICAL ARCHITECTURE

### Tech Stack (All Free)

| Component | Technology | Why |
|-----------|------------|-----|
| Frontend | HTML/CSS/JavaScript | Universal, easy to prototype |
| Backend | Python 3.10+ | Clean, great libraries |
| Database | SQLite | Zero-config, perfect for single-player |
| Story Format | YAML | Human-readable, easy to author |
| Packaging | Electron (optional) | Desktop app wrapper |

### System Architecture

```
┌─────────────────────────────────────────────────┐
│                   GAME CLIENT                    │
│  ┌──────────────┐          ┌─────────────────┐ │
│  │  UI Layer    │◄────────►│  Input Handler  │ │
│  │  (HTML/CSS)  │          │  (Text Parser)  │ │
│  └──────┬───────┘          └────────┬────────┘ │
│         │                           │          │
│         ▼                           ▼          │
│  ┌─────────────────────────────────────────┐  │
│  │         GAME ENGINE (Python)            │  │
│  │  ┌──────────┐  ┌──────────┐  ┌────────┐│  │
│  │  │  Story   │  │   RPG    │  │ Multi- ││  │
│  │  │  Engine  │  │ Mechanics│  │ verse  ││  │
│  │  └──────────┘  └──────────┘  └────────┘│  │
│  └─────────────────────────────────────────┘  │
│                      │                         │
│                      ▼                         │
│  ┌─────────────────────────────────────────┐  │
│  │           DATA LAYER                    │  │
│  │  ┌──────────┐  ┌──────────┐  ┌────────┐│  │
│  │  │  Story   │  │Character │  │ SQLite ││  │
│  │  │  YAML    │  │Templates │  │   DB   ││  │
│  │  │  Files   │  │  (YAML)  │  │        ││  │
│  │  └──────────┘  └──────────┘  └────────┘│  │
│  └─────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

---

## DATA STRUCTURES

### Character Data (YAML)

```yaml
character:
  name: "Grak"
  race: "half_orc"
  class: "swashbuckler"
  background: "pirate"
  
  # Core attributes
  stats:
    strength: 16      # +3 modifier
    dexterity: 12     # +1 modifier
    constitution: 14  # +2 modifier
    intelligence: 8   # -1 modifier
    wisdom: 10        # +0 modifier
    charisma: 13      # +1 modifier
  
  # Combat stats
  combat:
    hp: 45
    max_hp: 45
    ac: 14
    initiative_bonus: 1
  
  # Skills (with proficiency bonuses)
  skills:
    athletics: 5        # STR + proficiency
    acrobatics: 3       # DEX + proficiency
    intimidation: 4     # CHA + proficiency
    persuasion: 3       # CHA + proficiency
    sleight_of_hand: 1  # DEX only
    perception: 2       # WIS + proficiency
    stealth: 1          # DEX only
    investigation: -1   # INT only
  
  # Inventory system
  inventory:
    - item: "cutlass"
      type: "weapon"
      damage: "1d8+3"
      properties: ["finesse", "versatile"]
      equipped: true
      
    - item: "leather_vest"
      type: "armor"
      ac_bonus: 2
      equipped: true
      
    - item: "rope"
      type: "utility"
      quantity: 1
      
    - item: "healing_potion"
      type: "consumable"
      quantity: 2
      effect: "restore_2d4_hp"
  
  currency:
    gold: 50
    
  # Story tracking
  story_flags:
    met_pirate_king: false
    betrayed_guild: false
```

### Story Template (YAML)

```yaml
story:
  id: "pirate_adventure_01"
  title: "The Curse of the Blood Pearl"
  genre: "fantasy_swashbuckling"
  estimated_length: "45-60 minutes"
  
  # Character requirements
  trigger_conditions:
    required_tags:
      - "pirate"
      - "swashbuckler"
      - "sailor"
    stat_minimums:
      dexterity: 10
      charisma: 8
  
  # Opening scene
  scenes:
    - id: "opening_tavern"
      title: "The Rusty Anchor"
      
      # Main narrative text
      text: |
        The salty air of Port Royale fills your lungs as you push
        through the doors of the Rusty Anchor. The tavern reeks of
        rum and desperation. Hardened sailors eye you suspiciously.
        
        A hooded figure sits alone in the corner, nursing a drink.
        
      # Multiverse integration
      multiverse_checks:
        - condition: "pirate_king_dead"
          reference_text: |
            You notice wanted posters on the wall - but the Pirate
            King's face has been crossed out. His reign ended in
            another life, another world.
      
      # Available actions
      options:
        - id: "approach_figure"
          text: "Approach the hooded figure"
          goto: "meet_mysterious_contact"
          
        - id: "talk_bartender"
          text: "Talk to the bartender"
          goto: "bartender_conversation"
          skill_check:
            skills: ["persuasion", "intimidation"]
            dc: 12
            on_success: "bartender_helpful"
            on_failure: "bartender_dismissive"
          
        - id: "examine_room"
          text: "Look around carefully"
          goto: "room_examination"
          skill_check:
            skills: ["perception", "investigation"]
            dc: 15
            on_success: "notice_trap"
            on_failure: "miss_details"
          
        - id: "order_drink"
          text: "Order a drink and wait"
          cost:
            gold: 5
          goto: "wait_for_contact"
      
      # Natural language handler
      natural_language:
        keywords:
          talk: ["talk", "speak", "ask", "chat", "conversation"]
          examine: ["look", "search", "examine", "inspect", "investigate"]
          approach: ["approach", "walk", "go to", "meet"]
          intimidate: ["intimidate", "threaten", "menace", "scare"]
        
        # Map keywords to actions/skills
        mappings:
          - keywords: ["talk", "bartender"]
            maps_to: "talk_bartender"
            
          - keywords: ["approach", "figure", "hooded"]
            maps_to: "approach_figure"
            
          - keywords: ["look", "around", "room"]
            maps_to: "examine_room"

    - id: "meet_mysterious_contact"
      title: "A Dangerous Proposition"
      
      text: |
        You slide into the seat across from the hooded figure.
        They lower their hood to reveal a scarred face.
        
        "You're the one they call {character.name}," they rasp.
        "I have a job. Dangerous. Profitable. The Blood Pearl."
        
      options:
        - id: "accept_job"
          text: "I'm listening. Tell me more."
          goto: "job_details"
          state_changes:
            quest_accepted: true
          
        - id: "demand_more_gold"
          text: "I don't work cheap."
          skill_check:
            skills: ["intimidation", "persuasion"]
            dc: 14
            on_success: "negotiate_success"
            on_failure: "negotiate_failure"
          
        - id: "refuse_job"
          text: "I'm not interested."
          goto: "tavern_fight"
          
    # Combat encounter example
    - id: "tavern_fight"
      title: "Bar Brawl!"
      
      text: |
        The figure's eyes narrow. "Wrong answer."
        They signal to three thugs across the room.
        Roll initiative!
        
      combat:
        enemies:
          - name: "Tavern Thug"
            count: 3
            hp: 15
            ac: 12
            attack_bonus: 3
            damage: "1d6+1"
            
        on_victory: "fight_victory"
        on_defeat: "character_death"
        
        victory_rewards:
          gold: 30
          item: "mysterious_letter"

  # Multiverse impact tracking
  multiverse_impacts:
    - event: "defeated_pirate_king"
      description: "The Pirate King fell to {character.name}"
      ripple_type: "major"
      
    - event: "destroyed_blood_pearl"
      description: "The cursed Blood Pearl was destroyed"
      ripple_type: "world_change"
      affects:
        - "pirate_power_structure"
        - "curse_lifted"
```

### Character Templates (YAML)

```yaml
# races.yaml
races:
  human:
    name: "Human"
    stat_bonuses:
      all_stats: 1
    description: "Versatile and ambitious"
    
  half_orc:
    name: "Half-Orc"
    stat_bonuses:
      strength: 2
      constitution: 1
    abilities:
      - "relentless_endurance"  # Once per rest, drop to 1 HP instead of 0
    description: "Strong and intimidating"
    
  elf:
    name: "Elf"
    stat_bonuses:
      dexterity: 2
      intelligence: 1
    abilities:
      - "darkvision"
      - "keen_senses"  # Advantage on perception
    description: "Graceful and perceptive"

# classes.yaml
classes:
  swashbuckler:
    name: "Swashbuckler"
    description: "Daring duelist and charming rogue"
    primary_stats: ["dexterity", "charisma"]
    starting_hp: 8
    hp_per_level: "1d8"
    
    skill_proficiencies:
      - "acrobatics"
      - "athletics"
      - "intimidation"
      - "persuasion"
      - "sleight_of_hand"
    
    starting_equipment:
      - "rapier"
      - "leather_armor"
      - "thieves_tools"
      
    class_features:
      - name: "Fancy Footwork"
        description: "Can disengage as bonus action after attacking"
        
      - name: "Rakish Audacity"
        description: "Add CHA modifier to initiative"
  
  netrunner:
    name: "Netrunner"
    description: "Elite hacker in the digital realm"
    primary_stats: ["intelligence", "dexterity"]
    starting_hp: 6
    hp_per_level: "1d6"
    
    skill_proficiencies:
      - "hacking"
      - "technology"
      - "stealth"
      - "investigation"
    
    starting_equipment:
      - "cyberdeck"
      - "light_armor"
      - "neural_interface"
      
    class_features:
      - name: "Jack In"
        description: "Can access networked systems"
        
      - name: "ICE Breaker"
        description: "Advantage on hacking checks"

# backgrounds.yaml
backgrounds:
  pirate:
    name: "Pirate"
    description: "Sailed the seven seas, lived by your own code"
    skill_proficiencies:
      - "athletics"
      - "perception"
    
    starting_equipment:
      - "rope"
      - "lucky_coin"
    
    story_tags:
      - "pirate"
      - "sailor"
      - "criminal"
    
    special_feature:
      name: "Sea Legs"
      description: "Advantage on checks aboard ships"
  
  hacker:
    name: "Hacker"
    description: "Lived in the digital underground"
    skill_proficiencies:
      - "technology"
      - "stealth"
    
    starting_equipment:
      - "encrypted_drive"
      - "fake_id"
    
    story_tags:
      - "hacker"
      - "criminal"
      - "tech_savvy"
    
    special_feature:
      name: "Dark Web Contacts"
      description: "Can acquire illegal tech"
```

### Multiverse Database Schema

```yaml
# Stored in SQLite, but documented in YAML

multiverse_state:
  # Run history
  runs:
    - run_id: 1
      character_name: "Grak"
      race: "half_orc"
      class: "swashbuckler"
      story_id: "pirate_adventure_01"
      outcome: "success"
      playtime_minutes: 47
      timestamp: "2024-12-05T14:30:00Z"
      
      major_events:
        - "defeated_pirate_king"
        - "destroyed_blood_pearl"
        - "betrayed_merchant_guild"
      
      ending_reached: "legendary_captain"
  
  # Persistent world changes
  world_state:
    port_royale_destroyed: false
    pirate_king_dead: true
    blood_pearl_exists: false
    merchant_guild_hostile: true
  
  # Content unlocks
  unlocked_stories:
    - "pirate_revenge_arc"      # Unlocked by defeating pirate king
    - "cursed_legacy"           # Unlocked by destroying pearl
  
  # Legacy characters (can appear as NPCs)
  legacy_characters:
    - name: "Grak"
      last_seen: "pirate_adventure_01"
      status: "alive"
      reputation: "legendary"
      can_appear_in:
        - "pirate_adventure_02"
        - "fantasy_crossover"
```

---

## CORE SYSTEMS SPECIFICATION

### System 1: RPG Mechanics Engine

**Responsibilities:**
- Dice rolling (d20, damage dice, etc.)
- Skill check resolution
- Combat turn processing
- HP/AC calculations
- Inventory management

**Key Functions:**
```python
class RPGEngine:
    def roll_dice(notation: str) -> dict
    def skill_check(character, skill, dc) -> dict
    def combat_round(character, enemy) -> dict
    def apply_damage(character, amount) -> None
    def use_item(character, item_id) -> dict
```

**Design Principles:**
- D&D 5e-inspired rules (familiar to players)
- Clear success/failure states
- Combat should be tactical but fast
- All rolls shown to player (transparency builds trust)

---

### System 2: Story Engine

**Responsibilities:**
- Load and parse YAML story files
- Track current scene and story state
- Filter available options based on requirements
- Handle scene transitions
- Inject multiverse references

**Key Functions:**
```python
class StoryEngine:
    def load_story(story_id: str) -> Story
    def get_current_scene() -> Scene
    def get_available_options(character, scene) -> list
    def process_choice(choice_id) -> SceneTransition
    def check_multiverse_conditions() -> list
```

**Design Principles:**
- Stories are data, not code (YAML-driven)
- Scenes are atomic units
- State changes are explicit and trackable
- Multiverse integration is opt-in per scene

---

### System 3: Natural Language Parser

**Responsibilities:**
- Parse free-form player input
- Match input to available skills/actions
- Provide fuzzy matching for typos
- Suggest corrections when ambiguous

**Key Functions:**
```python
class ActionParser:
    def parse_input(text: str, available_skills) -> list
    def match_keywords(text, keyword_dict) -> str
    def fuzzy_match(word, options) -> str
    def suggest_action(text, scene) -> str
```

**Design Principles:**
- Keyword-based matching (no LLM needed)
- Expandable dictionary system
- Fallback to options menu if no match
- Always show what skill will be used

**Implementation Notes:**
```python
# Keyword categories for action parsing
ACTION_KEYWORDS = {
    "attack": ["attack", "hit", "strike", "fight", "stab", "slash", "shoot"],
    "persuade": ["convince", "persuade", "charm", "talk", "negotiate", "reason"],
    "intimidate": ["intimidate", "threaten", "menace", "scare", "frighten"],
    "sneak": ["sneak", "hide", "stealth", "creep", "lurk"],
    "investigate": ["examine", "look", "search", "investigate", "inspect", "study"],
    "athletics": ["climb", "jump", "swim", "run", "leap", "scale"],
    "acrobatics": ["dodge", "tumble", "flip", "dive", "roll"],
    # ... expand as needed
}
```

---

### System 4: Multiverse Manager

**Responsibilities:**
- Store run history in SQLite
- Track world state changes
- Unlock new content based on achievements
- Provide context for story references
- Manage legacy character data

**Key Functions:**
```python
class MultiverseManager:
    def record_event(event_id, character, context) -> None
    def check_condition(condition) -> bool
    def unlock_content(story_id) -> None
    def get_legacy_character(name) -> dict
    def get_world_state() -> dict
```

**Design Principles:**
- Every major choice is recorded
- World changes are boolean flags (simple)
- Legacy characters have limited data (name, reputation, status)
- Content unlocks are explicit, not procedural

**Database Schema:**
```sql
-- Run history
CREATE TABLE runs (
    run_id INTEGER PRIMARY KEY,
    character_name TEXT,
    race TEXT,
    class TEXT,
    story_id TEXT,
    outcome TEXT,
    playtime_minutes INTEGER,
    timestamp DATETIME
);

-- Major events
CREATE TABLE events (
    event_id INTEGER PRIMARY KEY,
    run_id INTEGER,
    event_type TEXT,
    event_data JSON,
    timestamp DATETIME,
    FOREIGN KEY (run_id) REFERENCES runs(run_id)
);

-- World state (key-value flags)
CREATE TABLE world_state (
    key TEXT PRIMARY KEY,
    value BOOLEAN
);

-- Unlocked content
CREATE TABLE unlocked_stories (
    story_id TEXT PRIMARY KEY,
    unlocked_by_run INTEGER,
    unlocked_at DATETIME,
    FOREIGN KEY (unlocked_by_run) REFERENCES runs(run_id)
);

-- Legacy characters
CREATE TABLE legacy_characters (
    character_id INTEGER PRIMARY KEY,
    name TEXT,
    last_run INTEGER,
    status TEXT,
    reputation TEXT,
    data JSON,
    FOREIGN KEY (last_run) REFERENCES runs(run_id)
);
```

---

### System 5: Character Manager

**Responsibilities:**
- Character creation flow
- Stat calculation and modifiers
- Inventory management
- Equipment bonuses
- Save/load character state

**Key Functions:**
```python
class CharacterManager:
    def create_character() -> Character
    def calculate_modifiers(character) -> dict
    def equip_item(character, item_id) -> None
    def use_consumable(character, item_id) -> dict
    def level_up(character) -> None  # Future
```

**Design Principles:**
- Character creation is guided (not overwhelming)
- Stats auto-calculate modifiers (d20 rules)
- Equipment effects are additive and clear
- Character state is always serializable to YAML

---

## STORY MATCHING ALGORITHM

### How Characters → Stories

**Step 1: Extract Character Tags**
```python
def extract_tags(character):
    tags = []
    tags.extend(character.race.tags)
    tags.extend(character.class.tags)
    tags.extend(character.background.story_tags)
    return tags

# Example:
# Half-Orc Swashbuckler with Pirate background
# → ["half_orc", "strong", "swashbuckler", "duelist", 
#     "pirate", "sailor", "criminal"]
```

**Step 2: Score All Stories**
```python
def score_story(story, character_tags, character_stats):
    score = 0
    
    # Tag matching (each match = +10 points)
    for required_tag in story.required_tags:
        if required_tag in character_tags:
            score += 10
    
    # Stat requirements (must meet minimums)
    for stat, minimum in story.stat_minimums.items():
        if character.stats[stat] < minimum:
            return 0  # Disqualify
        score += (character.stats[stat] - minimum)
    
    # Genre affinity (based on class primary stats)
    if story.genre == "combat_heavy":
        score += character.stats["strength"] + character.stats["dexterity"]
    elif story.genre == "intrigue":
        score += character.stats["intelligence"] + character.stats["charisma"]
    
    return score
```

**Step 3: Present Options**
```
Your character calls to these adventures:

1. THE CURSE OF THE BLOOD PEARL (Score: 95)
   A swashbuckling pirate adventure

2. THE DREAD ISLES (Score: 87)
   Survival horror on cursed islands

3. BLADES IN THE DARK (Score: 72)
   Urban crime and intrigue

[Choose your fate]
```

**Design Notes:**
- Multiple viable stories = player choice
- One clear winner = auto-select
- No matches = fallback "generic" story
- Multiverse can unlock new options

---

## CONTENT AUTHORING GUIDE

### The 10 Launch Stories

| # | Story ID | Genre | Character Archetypes | Est. Length |
|---|----------|-------|---------------------|-------------|
| 1 | `pirate_adventure` | Fantasy Swashbuckling | Pirate, Sailor, Rogue | 45-60 min |
| 2 | `cyberpunk_netrunner` | Cyberpunk | Hacker, Netrunner, Tech | 60-75 min |
| 3 | `fantasy_dungeon` | Classic Fantasy | Fighter, Wizard, Cleric | 45-60 min |
| 4 | `noir_detective` | Urban Noir | Detective, Criminal, Spy | 60-75 min |
| 5 | `wilderness_survival` | Survival Horror | Ranger, Survivalist | 45-60 min |
| 6 | `space_smuggler` | Sci-Fi | Smuggler, Pilot, Mercenary | 60-75 min |
| 7 | `medieval_intrigue` | Political Drama | Noble, Diplomat, Assassin | 75-90 min |
| 8 | `wasteland_wanderer` | Post-Apocalyptic | Scavenger, Raider, Survivor | 45-60 min |
| 9 | `cosmic_horror` | Lovecraftian | Scholar, Investigator | 60-75 min |
| 10 | `western_gunslinger` | Western | Gunslinger, Outlaw, Lawman | 45-60 min |

### Story Structure Template

Each story should have:

**Act 1: Hook (5-7 scenes)**
- Opening scene establishes setting
- Introduce main conflict
- First major choice point
- 1-2 skill checks to teach mechanics
- End with commitment to quest

**Act 2: Rising Action (10-15 scenes)**
- Multiple story branches possible
- 3-5 major decision points
- Mix of social, combat, and exploration
- At least one multiverse reference opportunity
- Resource management matters (HP, gold, items)

**Act 3: Climax (5-7 scenes)**
- Branches converge toward resolution
- Major skill check or combat encounter
- Consequences of earlier choices visible
- Multiple possible endings (3-5)

**Total: 20-30 scenes per story**

### Branching Design Patterns

**Pattern 1: Skill Check Branch**
```yaml
- id: "negotiate_with_guard"
  skill_check:
    skills: ["persuasion", "intimidation"]
    dc: 15
    on_success: "guard_lets_you_pass"
    on_failure: "must_find_another_way"
```

**Pattern 2: Resource Gate**
```yaml
- id: "bribe_official"
  requirements:
    gold: 100
  on_accept: "official_cooperates"
  on_refuse: "must_break_in"
```

**Pattern 3: Story State Branch**
```yaml
- id: "confront_traitor"
  conditional_options:
    - condition: "discovered_evidence == true"
      option:
        text: "I know what you did [Show evidence]"
        goto: "traitor_confesses"
    
    - condition: "discovered_evidence == false"
      option:
        text: "I suspect you're the traitor"
        goto: "traitor_denies"
```

**Pattern 4: Multi-Path Convergence**
```yaml
# Multiple paths lead to same scene but with different context
- id: "final_confrontation"
  entry_contexts:
    - from: "stealth_route"
      flavor: "You emerge from the shadows..."
    
    - from: "combat_route"
      flavor: "You kick down the door, weapons drawn..."
    
    - from: "diplomacy_route"
      flavor: "You walk in under a flag of truce..."
```

### Multiverse Integration Points

**Easy References (Flavor Only)**
- Mentions of past events in background descriptions
- NPCs comment on "strange rumors from other worlds"
- Wanted posters with crossed-out names

**Medium Integration (Conditional Content)**
- Different dialogue if certain events happened
- Unlocked story paths
- Changed difficulty (easier if you've done related quest)

**Deep Integration (Mechanical)**
- Legacy characters appear as NPCs
- World state changes affect available options
- Special items carried over (rare, special rewards only)

---

## IMPLEMENTATION ROADMAP

### Phase 1: Core Engine (4-6 weeks)

**Week 1-2: Foundation**
- Set up project structure
- Implement dice rolling system
- Build skill check resolver
- Create character data structure

**Week 3-4: Story Engine**
- YAML parser for stories
- Scene loading and display
- Option filtering logic
- Basic state tracking

**Week 5-6: Combat System**
- Turn-based combat flow
- Enemy AI (simple)
- Damage calculation
- Victory/defeat handling

**Deliverable:** Can play a single linear story with combat

---

### Phase 2: Natural Language & Branching (3-4 weeks)

**Week 1-2: Input Parsing**
- Keyword matching system
- Fuzzy search implementation
- Skill selection logic
- Player feedback for ambiguity

**Week 3-4: Advanced Story Features**
- Conditional branching
- State-based options
- Resource gates (gold, items)
- Multi-path convergence

**Deliverable:** Can parse "I want to..." input and handle complex story branching

---

### Phase 3: Multiverse System (3-4 weeks)

**Week 1-2: Database Layer**
- SQLite schema implementation
- Run history recording
- Event logging
- World state management

**Week 3-4: Integration**
- Multiverse condition checking in stories
- Content unlock system
- Legacy character system
- Reference injection

**Deliverable:** Multiple playthroughs affect each other

---

### Phase 4: Character System (2-3 weeks)

**Week 1: Creation Flow**
- Race/class/background selection UI
- Stat rolling/assignment
- Equipment selection
- Character validation

**Week 2: Inventory & Equipment**
- Inventory management
- Equipment bonuses
- Consumable items
- Item persistence

**Week 3: Story Matching**
- Tag extraction algorithm
- Story scoring system
- Genre selection UI

**Deliverable:** Full character creation → story matching pipeline

---

### Phase 5: Polish & First 3 Stories (4-6 weeks)

**Week 1-2: UI/UX**
- Clean up interface
- Add visual polish
- Improve text formatting
- Add sound effects (optional)

**Week 3-6: Content Creation**
- Write pirate_adventure (full)
- Write cyberpunk_netrunner (full)
- Write fantasy_dungeon (full)
- Playtest and balance

**Deliverable:** Playable alpha with 3 complete stories

---

### Phase 6: Remaining Stories (8-12 weeks)

**Content Sprint:**
- Write remaining 7 stories
- Create multiverse connections
- Balance difficulty across stories
- Extensive playtesting

**Deliverable:** Feature-complete 1.0

---

### Phase 7: Beta & Launch (4-6 weeks)

- External playtesting
- Bug fixes
- Performance optimization
- Documentation
- Release!

**Total Timeline: 28-41 weeks (7-10 months)**

---

## FILE STRUCTURE

```
multiverse-rpg/
│
├── data/
│   ├── stories/
│   │   ├── pirate_adventure.yaml
│   │   ├── cyberpunk_netrunner.yaml
│   │   ├── fantasy_dungeon.yaml
│   │   ├── noir_detective.yaml
│   │   ├── wilderness_survival.yaml
│   │   ├── space_smuggler.yaml
│   │   ├── medieval_intrigue.yaml
│   │   ├── wasteland_wanderer.yaml
│   │   ├── cosmic_horror.yaml
│   │   └── western_gunslinger.yaml
│   │
│   ├── characters/
│   │   ├── races.yaml
│   │   ├── classes.yaml
│   │   └── backgrounds.yaml
│   │
│   ├── items/
│   │   ├── weapons.yaml
│   │   ├── armor.yaml
│   │   └── consumables.yaml
│   │
│   └── multiverse.db  (SQLite database)
│
├── engine/
│   ├── __init__.py
│   ├── rpg_mechanics.py      # Dice, combat, skills
│   ├── story_engine.py       # Story loading, scene management
│   ├── action_parser.py      # Natural language processing
│   ├── character_manager.py  # Character creation, management
│   ├── multiverse_manager.py # Persistence, world state
│   └── item_manager.py       # Inventory, equipment
│
├── ui/
│   ├── static/
│   │   ├── css/
│   │   │   └── styles.css
│   │   ├── js/
│   │   │   ├── game.js
│   │   │   └── character_sheet.js
│   │   └── fonts/
│   │
│   ├── templates/
│   │   ├── index.html
│   │   ├── character_creation.html
│   │   └── game_window.html
│   │
│   └── server.py  (Flask/FastAPI)
│
├── tests/
│   ├── test_rpg_mechanics.py
│   ├── test_story_engine.py
│   ├── test_action_parser.py
│   └── test_multiverse.py
│
├── docs/
│   ├── DESIGN.md  (this document)
│   ├── API.md
│   └── STORY_GUIDE.md
│
├── requirements.txt
├── README.md
└── main.py
```

---

## TESTING STRATEGY

### Unit Tests

**RPG Mechanics:**
```python
def test_dice_rolling():
    assert roll "1d20" returns 1-20
    assert roll "2d6+3" calculates correctly
    assert critical hits work

def test_skill_checks():
    assert success when roll >= DC
    assert modifiers applied correctly
    assert advantage/disadvantage work
```

**Story Engine:**
```python
def test_scene_loading():
    assert scenes load from YAML
    assert options filter correctly
    assert conditional options work

def test_state_tracking():
    assert flags persist across scenes
    assert story state serializes correctly
```

**Action Parser:**
```python
def test_keyword_matching():
    assert "I attack the guard" → attack action
    assert "try to convince them" → persuasion check
    assert handles typos gracefully
```

### Integration Tests

**Full Story Playthrough:**
- Can complete pirate_adventure start to finish
- All branches are reachable
- Combat encounters are survivable
- Multiverse impacts recorded correctly

**Character Creation:**
- All race/class combinations work
- Story matching algorithm functions
- Stats calculate correctly

### Playtest Metrics

Track during development:
- Average completion time per story
- Most/least chosen options
- Death rate per story
- Player confusion points (where they got stuck)

---

## FUTURE EXPANSION PLANS

### Version 1.1 (Post-Launch)
- Character leveling system
- More items and equipment
- Achievements/collectibles
- Story statistics dashboard

### Version 2.0
- Character relationships/romance
- Companion system
- Factions with reputation
- Dynamic events between stories

### Version 3.0 (Long-term Vision)
- Story editor for community content
- Modding support
- Multiplayer elements (shared multiverse?)
- Voice acting (AI-generated?)

### LLM Integration (Optional Future)
- Hybrid authored/generated content
- NPC dialogue generation
- Procedural side quests
- Flavor text variation

**Design Principle:** Core game must work perfectly without LLM. LLM is enhancement, not dependency.

---

## TECHNICAL CONSTRAINTS & DECISIONS

### Why YAML?
- Human-readable (easy to author)
- Supports complex nested structures
- Better than JSON for narrative content
- Version control friendly (meaningful diffs)
- Comments allowed (document story logic)

### Why SQLite?
- Zero configuration
- Single file database
- Fast for single-player
- Can backup by copying file
- Built into Python

### Why Python?
- Excellent YAML libraries (PyYAML, ruamel.yaml)
- Simple syntax for game logic
- Great for prototyping
- Easy to package for distribution
- Strong testing ecosystem

### Why No LLM (Initially)?
- Zero runtime cost
- Predictable behavior
- Easier to balance and test
- No API dependencies
- Faster iteration during development

---

## RISK MITIGATION

### Risk: Content Authoring Takes Too Long

**Mitigation:**
- Start with 3 stories, expand to 10
- Use branching templates
- Reuse common patterns
- Accept shorter stories initially
- Community content in future

### Risk: Natural Language Parser Too Limited

**Mitigation:**
- Always show menu options as fallback
- Expand keyword dictionary over time
- Learn from player inputs during testing
- Clear feedback when input doesn't match

### Risk: Multiverse System Too Complex

**Mitigation:**
- Start with simple references (flavor text)
- Add mechanical integration gradually
- Make it opt-in for stories
- Clear documentation for authors

### Risk: Combat Too Slow/Boring

**Mitigation:**
- Fast-resolve minor fights
- Boss fights are detailed
- Auto-resolve option for veterans
- Balance testing early and often

---

## SUCCESS CRITERIA

### Minimum Viable Product (MVP)
- 3 complete stories (pirate, cyberpunk, fantasy)
- Full character creation
- Working combat system
- Natural language input
- Multiverse tracking functional

### Version 1.0 Launch
- All 10 stories complete
- 10+ hours of content
- Multiverse references in every story
- Polished UI/UX
- No major bugs

### Success Metrics (Post-Launch)
- Average playtime > 5 hours
- 70%+ completion rate on started stories
- Players create 3+ characters on average
- Positive feedback on branching/choices
- Request for more stories/content

---

## CONCLUSION

This is a **buildable, achievable** game with a clear technical path. The core systems are well-defined, the data structures are solid, and the roadmap is realistic.

**Key Strengths:**
- No external API dependencies
- Scalable content model
- Clear architectural boundaries
- Familiar RPG mechanics
- Unique multiverse hook

**Key Challenges:**
- Content authoring volume
- Balancing 10 different stories
- Natural language parsing limitations
- Keeping multiverse references meaningful

**The Path Forward:**
1. Build core engine (Phases 1-2)
2. Prove multiverse concept (Phase 3)
3. Complete character system (Phase 4)
4. Create 3 stories to validate (Phase 5)
5. Scale to 10 stories (Phase 6)
6. Polish and launch (Phase 7)

**This document is your north star. When in doubt, refer back here.**

---

*Version 1.0 - December 5, 2024*
*Living document - update as design evolves*
