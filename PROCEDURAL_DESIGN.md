# Procedural Narrative Generation System Design

## Vision
Create a system where authors write **templates and rules**, and the computer generates **infinite story variations** - no two playthroughs are ever the same.

## Core Concept: "TTRPG Game Master AI"

Like a Tabletop RPG Game Master, the system:
- **You prep**: Themes, location types, NPC archetypes, quest templates
- **Computer improvises**: Specific NPCs, dialogue, locations, events, encounters
- **Player acts**: "I go to the market" → System generates 12 vendors dynamically

---

## Architecture Overview

```
┌─────────────────────────────────────────────────┐
│  Author Layer (You Write)                       │
│  ────────────────────────                       │
│  • Story Templates (YAML)                       │
│  • Generation Rules                             │
│  • Content Libraries (names, traits, items)     │
│  • Authored "Beats" (key story moments)         │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│  Generation Engine (Python)                     │
│  ─────────────────────────                      │
│  • NPC Generator (personalities, goals)         │
│  • Location Generator (markets, taverns, etc)   │
│  • Quest Generator (objectives, complications)  │
│  • Encounter Generator (random events)          │
│  • Dialogue Generator (context-aware)           │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│  Runtime Layer (Game)                           │
│  ────────────────                               │
│  • Generates content on-demand                  │
│  • Caches for consistency                       │
│  • Adapts to player choices                     │
│  • Maintains narrative coherence                │
└─────────────────────────────────────────────────┘
```

---

## Template Format: Hybrid YAML + Generation Rules

### Example 1: Market Scene Template

```yaml
# data/templates/locations/coastal_market.yaml
template_type: location
id: coastal_market

# What you author (the skeleton)
scene_structure:
  type: marketplace
  setting: coastal_town
  atmosphere: [bustling, quiet, suspicious, festive]  # Random each time
  time_of_day: [morning, afternoon, evening]
  weather: [sunny, overcast, rainy, stormy]

# Generation rules (the flesh)
vendors:
  count:
    min: 8
    max: 15
  types:
    - type: food_cart
      weight: 30
      sells: [fruit, fish, bread, meat]
    - type: merchant_stall
      weight: 25
      sells: [weapons, armor, tools, supplies]
    - type: exotic_goods
      weight: 15
      sells: [spices, silks, rare_items, maps]
    - type: information_broker
      weight: 10
      sells: [rumors, maps, secrets]
    - type: black_market
      weight: 5
      requires_flag: has_underworld_contact
      sells: [stolen_goods, contraband, poisons]

# NPCs generated from archetypes
npcs:
  crowd:
    count: {min: 20, max: 40}
    types: [sailor, merchant, guard, thief, beggar, noble]

  special_encounters:
    - archetype: mysterious_stranger
      trigger: random  # 30% chance
      personality: [nervous, confident, desperate, cunning]
      goal: [hire_crew, sell_information, warn_danger, recruit_quest]

    - archetype: pickpocket
      trigger: perception_check  # DC 15 to notice
      personality: sneaky
      stolen_item: random_from_inventory

# Dynamic events (like random encounters)
random_events:
  - event_type: guard_inspection
    chance: 15%
    description: "City guards are checking papers at the entrance"
    skill_check: {type: deception, dc: 12}
    on_failure: scene_guard_arrest

  - event_type: street_performance
    chance: 20%
    description: "A {performer_type} draws a crowd"
    performer_type: [juggler, musician, storyteller, sword_swallower]
    opportunity: pickpocket_crowd  # Player can steal during distraction

  - event_type: overheard_rumor
    chance: 25%
    description: "You overhear sailors talking about {rumor_topic}"
    rumor_topic: [treasure_map, cursed_ship, naval_blockade, pirate_activity]
    sets_flag: "rumor_{rumor_topic}"

# Authored story beat (if part of quest)
quest_integration:
  - quest: find_ship_captain
    generates_npc:
      archetype: ship_captain
      location: "at the {location} drinking {drink}"
      location: [tavern_corner, merchant_stall, dock_entrance]
      drink: [rum, ale, wine, water]
      personality: [gruff, friendly, suspicious, drunk]
```

### What the Computer Generates:

**Run 1:**
- 12 vendors: 4 food carts, 3 merchant stalls, 3 exotic goods, 1 information broker, 1 black market
- 28 crowd NPCs with random names/appearances
- Guard inspection triggered (failed check → arrested)
- Captain Murphy (gruff) at dock entrance drinking rum

**Run 2:**
- 10 vendors: 5 food carts, 2 merchant stalls, 2 exotic goods, 1 information broker
- 35 crowd NPCs
- Street performance (juggler) - player successfully pickpockets 50 gold
- Captain Blackwell (friendly) at tavern corner drinking ale

**Run 3:**
- 14 vendors: completely different layout
- Overheard rumor about cursed ship (sets flag)
- No special events
- Captain Redhook (suspicious) at merchant stall drinking wine

---

## Example 2: NPC Template

```yaml
# data/templates/npcs/ship_captain.yaml
archetype: ship_captain

# Name generation
name_format: "{title} {first_name} {surname}"
name_pools:
  title: [Captain, Commodore, Admiral, "", ""]  # 40% no title
  first_name: [James, William, Anne, Mary, Edward, Jack, Elizabeth]
  surname: [Blackwell, Redhook, Morgan, Kidd, Bonny, Teach, Rackham]

# Physical appearance
appearance:
  age: {min: 35, max: 65}
  build: [muscular, lean, stocky, weathered]
  distinctive_feature:
    - scar across face
    - missing eye with eyepatch
    - gold teeth
    - elaborate tattoos
    - weathered hands
    - commanding presence

# Personality generation (affects dialogue/behavior)
personality_traits:
  primary: [gruff, friendly, suspicious, greedy, honorable, cunning]
  secondary: [impatient, storyteller, pragmatic, superstitious, brutal, merciful]

  quirks:
    - constantly checks pocket watch
    - speaks in sea metaphors
    - superstitious about omens
    - has pet parrot/monkey
    - drinks constantly
    - quotes famous pirates

# Dynamic goals (drives interactions)
current_goal:
  - type: seeking_crew
    urgency: high
    offers: {gold: {min: 100, max: 500}, treasure_share: 10%}

  - type: hiding_from_navy
    urgency: high
    needs: disguise, false_papers, safe_harbor

  - type: seeking_revenge
    urgency: medium
    target: {npc_archetype: rival_captain}
    willing_to_pay: {gold: {min: 500, max: 2000}}

# Dialogue generation
dialogue_style:
  greeting:
    gruff: "What do ye want? Make it quick."
    friendly: "Ahoy there, {character.class}! What brings ye to these parts?"
    suspicious: "*eyes you warily* State your business."

  quest_offer:
    template: "I need {quest.crew_size} able bodies for a voyage to {quest.destination}.
               It's {quest.danger_level} work, but pays {quest.reward}. Interested?"

# Relationship dynamics
relationships:
  allied_with: [smugglers, pirates]
  hostile_to: [navy, rival_captains]
  neutral_to: [merchants, locals]

  trust_check:
    initial_trust: {min: 20, max: 60}
    influenced_by: [character.charisma, character.reputation, previous_encounters]
```

---

## Example 3: Quest Generator Template

```yaml
# data/templates/quests/treasure_hunt.yaml
quest_template: treasure_hunt

# Story structure (the beats you author)
structure:
  - beat: hook
    description: "{quest_giver} offers information about {treasure_type}"

  - beat: investigation
    description: "Player must {investigation_method} to find {clue}"
    branching: true

  - beat: complication
    description: "{complication} occurs"

  - beat: climax
    description: "Confrontation at {location} with {antagonist}"

  - beat: resolution
    description: "Obtain {treasure} or {failure_outcome}"

# Procedural variables
generation_rules:
  treasure_type:
    - legendary artifact (Blood Pearl, Cursed Compass, etc)
    - hidden cache of gold
    - royal treasure
    - pirate captain's hoard
    - merchant ship cargo

  quest_giver:
    archetype: [mysterious_stranger, dying_sailor, prisoner, tavern_drunk]
    motivation: [desperate, greedy, vengeful, honorable]

  investigation_method:
    - decode ancient map
    - interrogate witnesses
    - follow clues in journal
    - track ship's last route
    - investigate crime scene

  complication:
    - rival crew is also searching
    - navy has area blockaded
    - location is cursed/trapped
    - quest_giver betrays you
    - treasure is fake/cursed

  antagonist:
    - rival pirate captain
    - naval officer
    - cursed undead crew
    - cultist guardian
    - previous owner's ghost

# Dynamic difficulty scaling
difficulty:
  based_on_character_level: true
  enemy_scaling: {min_level: character.level - 1, max_level: character.level + 2}
  reward_scaling: {base: 500, multiplier: character.level * 1.5}
```

---

## Technical Implementation

### 1. Generation Engine (engine/generator.py)

```python
class StoryGenerator:
    """Generates story content from templates."""

    def __init__(self, seed=None):
        self.rng = Random(seed)  # Seeded for reproducibility
        self.templates = self.load_templates()
        self.cache = {}  # Remember generated content for consistency

    def generate_location(self, template_id, context={}):
        """Generate a location from template."""
        # Returns complete scene with NPCs, vendors, events
        pass

    def generate_npc(self, archetype, context={}):
        """Generate an NPC from archetype."""
        # Returns NPC with personality, goals, dialogue
        pass

    def generate_quest(self, template_id, character):
        """Generate a quest adapted to character."""
        # Returns quest structure with branches
        pass
```

### 2. Template Loader

Load templates from `data/templates/`:
- `locations/` - Markets, taverns, dungeons, ships
- `npcs/` - Archetypes and generation rules
- `quests/` - Quest structures
- `encounters/` - Random events
- `libraries/` - Name lists, item pools, etc.

### 3. Integration with Story Engine

**Hybrid approach:**
- Authored scenes: Load normally
- Template scenes: Generate on first access, cache for session
- Mix both: Authored key beats + procedural filler

---

## Example: "Go to Market" Flow

**1. Author writes:**
```yaml
# In scene file
- id: port_royale_exploration
  text: "You're in Port Royale. Where do you want to go?"
  options:
    - text: "Visit the market"
      goto: {template: coastal_market}  # <- Procedural!
```

**2. Player chooses "Visit the market"**

**3. System generates:**
- Rolls for weather (rainy)
- Creates 11 vendors from weighted list
- Generates 32 crowd NPCs with names
- Triggers random event (street performance by juggler)
- Spawns quest-related NPC if needed (Captain Blackwell)

**4. Player says: "Talk to the fruit vendor"**

**5. System generates:**
- NPC name (Maria Sanchez)
- Personality (cheerful, talkative)
- Inventory (mangoes, coconuts, pineapples - priced dynamically)
- Dialogue based on personality + context
- Rumor she might share (30% chance)

**6. Everything cached for this playthrough**
- If player returns to market, same vendors exist
- Maria remembers previous conversation
- Quest state persists

---

## Benefits

✅ **Infinite replayability** - Never see same vendors/NPCs twice
✅ **Author efficiency** - Write 1 template → generates 1000s of variations
✅ **Narrative coherence** - Templates maintain story logic
✅ **Performance** - Generate on-demand, cache for session
✅ **Debugging** - Seeded RNG = reproducible for testing
✅ **Flexible** - Mix authored + procedural content seamlessly

---

## Next Steps

1. Build `engine/generator.py` - Core generation engine
2. Create template format and loader
3. Build NPC generator with personality system
4. Create location generator (market example)
5. Integrate with StoryEngine
6. Test: Generate full market scene dynamically

**Ready to start building?**
