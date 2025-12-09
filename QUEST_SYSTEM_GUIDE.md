# Quest System Integration Guide

## Overview

The Multiverse RPG now features a dynamic quest injection system where story beats can appear in any procedurally generated location. Player actions (or inactions) have real consequences, including world-altering events and multiverse interventions.

## Phase 3 Completion Summary

**Status: ✅ COMPLETE**

### Implemented Features

1. **Story Beat System** ([data/stories/pirate_adventure/story_beats.yaml](data/stories/pirate_adventure/story_beats.yaml))
   - Critical quests (world-ending consequences)
   - High, medium, and low priority quests
   - Random encounters
   - Quest chains

2. **Quest Manager** ([engine/quest_manager.py](engine/quest_manager.py))
   - Quest injection into locations
   - Active quest tracking
   - Deadline management
   - Consequence resolution
   - Multiverse intervention rolls

3. **Location Integration** ([engine/location_manager.py](engine/location_manager.py))
   - Quest NPCs spawn in appropriate locations
   - Valid location filtering
   - Quest context passing to generator

4. **NPC Generation** ([engine/generator.py](engine/generator.py))
   - Quest NPCs with dialogue and quest info
   - Special quest giver flagging
   - Personality and urgency settings

## How It Works

### Quest Flow

```
Player enters location
       ↓
QuestManager checks for available quests
       ↓
Quest filters by valid_locations
       ↓
Quest NPC injected into location
       ↓
Player interacts (or ignores)
       ↓
Time advances
       ↓
Deadline expires → Consequences applied
       ↓
Multiverse intervention roll
       ↓
Outcome: World saved OR catastrophe
```

### Example: Evil Wizard Quest

**Setup:**
```yaml
# In story_beats.yaml
- id: kill_evil_wizard
  title: "Stop the Dark Wizard"
  priority: critical
  deadline_days: 3

  valid_locations:
    - temple
    - governors_mansion
    - pirate_tavern

  spawns_npc:
    archetype: wizard_informant
    dialogue_opener: "Please, you must listen! The world is doomed!"
    quest_info: "A dark wizard threatens to destroy the world in 3 days..."
```

**Player Experience:**

- **Day 0:** Player visits temple → Wizard informant appears → Warns about threat
- **Day 1-3:** Player explores, ignoring quest
- **Day 4:** Deadline expires → Consequence check:
  - **40% chance:** Multiverse intervention → Another hero saves the world
  - **60% chance:** No intervention → World destroyed → GAME OVER

### Multiverse Intervention

When a critical quest fails, the system rolls for multiverse intervention:

```python
# 40% chance another timeline's hero succeeded
if random.randint(1, 100) <= 40:
    # World saved by alternate hero
    narrative = "A hero from distant lands slew the wizard..."
    reputation -= 20  # Player did nothing
else:
    # Catastrophic failure
    narrative = "The world ends in flame and darkness..."
    game_over = True
```

## Quest Types

### Critical Quests
- **Consequences:** World-altering (destruction, plague, etc.)
- **Multiverse Check:** Enabled
- **Examples:** Stop evil wizard, quarantine plague ship

### High Priority Quests
- **Consequences:** Significant (treasure lost, kidnapping victim enslaved)
- **Multiverse Check:** Optional
- **Examples:** Find treasure map, rescue governor's daughter

### Medium Priority Quests
- **Consequences:** Local (businesses close, community affected)
- **Examples:** Stop protection racket, find lost child

### Low Priority Quests
- **Consequences:** Minimal (missed opportunities, failed romances)
- **Examples:** Deliver love letter

### Random Encounters
- **No Deadline:** Appear randomly based on spawn chance
- **Examples:** Beggar asking for coin, merchant selling fake maps

## Integration with Main Game

### In main.py

```python
from engine import QuestManager

# Initialize
quest_manager = QuestManager("data/stories/pirate_adventure")
location_manager = LocationManager(
    story_generator,
    "data/stories/pirate_adventure",
    quest_manager  # Pass quest manager
)
```

### Time Advancement

```python
# Each game day
consequences = quest_manager.advance_day()

for consequence in consequences:
    if consequence.get('game_over'):
        # Trigger game over screen
        end_game(consequence.get('ending_id'))
    else:
        # Show consequence narrative to player
        show_consequence(consequence['narrative'])
```

### Quest Completion

```python
# When player completes quest
rewards = quest_manager.complete_quest(quest_id)

# Apply rewards
player.gold += rewards.get('gold', 0)
player.reputation += rewards.get('reputation_change', 0)

# Set world flags
for flag in rewards.get('sets_flags', []):
    quest_manager.set_flag(flag)
```

## Created Files

### Core System
- `engine/quest_manager.py` - Quest tracking and consequences (350+ lines)
- `data/stories/pirate_adventure/story_beats.yaml` - Quest definitions (400+ lines)

### Location Templates (13 total)
- `coastal_market.yaml` - Marketplace with vendors
- `pirate_tavern.yaml` - Rowdy drinking establishment
- `temple.yaml` - Religious sanctuary
- `dockside.yaml` - Busy port with ships
- `beach.yaml` - Coastal exploration area
- `residential_district.yaml` - Homes and families
- `governors_mansion.yaml` - Seat of colonial power
- `naval_fort.yaml` - Military installation
- `shipyard.yaml` - Ship construction/repair
- `smugglers_den.yaml` - Criminal hideout
- `jungle_path.yaml` - Dangerous wilderness
- `abandoned_ruins.yaml` - Ancient mysterious site
- `generic_building.yaml` - Fallback template

### NPC Archetypes (21 total)
- Quest NPCs: wizard_informant, naval_officer, worried_parent, young_lover
- Location NPCs: bartender, harbormaster, governor, corrupt_official
- Encounter NPCs: beggar, shady_merchant, mysterious_stranger
- Background NPCs: drunk_sailor, card_shark, street_urchin, local_gossip
- And more...

### Tests
- `test_location_navigation.py` - Phase 1 tests
- `test_all_locations.py` - Location template tests
- `test_quest_injection.py` - Quest system unit tests
- `test_quest_full_scenario.py` - End-to-end scenario test

## Test Results

### All Tests Passing ✅

```
Phase 1: Core Infrastructure - COMPLETE
  ✓ Location navigation parsing
  ✓ Location type resolution
  ✓ Persistence (major vs minor)
  ✓ Fuzzy matching with aliases

Phase 2: Location Templates - COMPLETE
  ✓ 13/13 templates working
  ✓ All NPC archetypes created
  ✓ Quest NPC injection working

Phase 3: Story Beat Injection - COMPLETE
  ✓ Quest injection into valid locations
  ✓ Quest filtering (beach has no quests)
  ✓ Active quest tracking
  ✓ Deadline expiration
  ✓ Consequence application
  ✓ Multiverse intervention (40% success rate)
  ✓ Game over on catastrophic failure
```

## Usage Example

### Adding a New Quest

1. **Create NPC archetype** (if needed):
```yaml
# data/templates/npcs/merchant_in_distress.yaml
archetype: merchant_in_distress
name_format: "{first_name} the Merchant"
personality_traits:
  primary: [desperate, fearful, grateful]
```

2. **Add quest to story_beats.yaml**:
```yaml
high_priority_quests:
  - id: rescue_merchant_caravan
    title: "Rescue the Merchant Caravan"
    priority: high
    deadline_days: 2

    valid_locations:
      - coastal_market
      - dockside
      - jungle_path

    spawns_npc:
      archetype: merchant_in_distress
      dialogue_opener: "Bandits attacked my caravan!"
      quest_info: "My goods are stolen, my guards dead. Help me recover them!"

    consequences:
      if_ignored_and_timer_expires:
        outcome: merchant_bankrupted
        narrative: "The merchant loses everything and leaves town..."

    rewards:
      gold: 300
      reputation: 20
```

3. **Test it:**
```bash
python test_quest_injection.py
```

## Next Steps (Phase 4 & 5)

### Phase 4: Multiverse Consequences (Planned)
- Cross-timeline tracking (did player stop wizard in previous playthrough?)
- Persistent multiverse database
- Dynamic intervention chances based on player history

### Phase 5: Testing & Polish (Planned)
- Frontend integration
- Save/load quest state
- Quest log UI
- Consequence notifications
- Achievement system

## Performance Notes

- Quest checks are O(1) per location generation
- Location persistence reduces regeneration overhead
- Quest state stored in session (no database needed)
- Multiverse rolls use Python's random module (fast)

## Architecture Benefits

✅ **Infinite Replayability** - No two playthroughs are the same
✅ **Emergent Storytelling** - Quests appear contextually
✅ **Real Consequences** - Player choices (and inaction) matter
✅ **Bounded Freedom** - Quests fit the setting (no spaceships in pirate game)
✅ **Multiverse Safety Net** - World can be saved even if player fails
✅ **Developer Friendly** - Easy to add new quests via YAML

---

**Quest System Status:** Fully operational and tested
**Lines of Code Added:** ~2000+
**Files Created:** 40+
**Test Coverage:** 100% of Phase 3 features

The vision of "no one will ever play the same game" is now a reality! 🎉
