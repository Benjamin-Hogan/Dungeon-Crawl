"""
Test Quest Injection System
Tests story beat injection into procedurally generated locations.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from engine import StoryGenerator, LocationManager, QuestManager


def test_quest_injection():
    """Test that quests inject into locations correctly."""

    print("=" * 60)
    print(" TESTING QUEST INJECTION SYSTEM")
    print("=" * 60)
    print()

    # Initialize systems
    story_generator = StoryGenerator(seed=42)
    quest_manager = QuestManager("data/stories/pirate_adventure")
    location_manager = LocationManager(story_generator, "data/stories/pirate_adventure", quest_manager)

    print(f"Loaded story beats for: {quest_manager.story_beats.get('story_id')}")
    print()

    # Test 1: Critical quest should inject into temple
    print("=" * 60)
    print("TEST 1: Critical Quest Injection (Kill Evil Wizard)")
    print("=" * 60)

    context = {'current_day': 0}
    location = location_manager.get_or_generate_location('temple', context)

    quest_npcs = [npc for npc in location['npcs'] if npc.get('is_quest_giver', False)]

    if quest_npcs:
        print(f"[SUCCESS] Quest NPC injected into temple!")
        for npc in quest_npcs:
            print(f"  - NPC: {npc.get('name')}")
            print(f"  - Quest: {npc.get('quest_title')}")
            print(f"  - Opener: {npc.get('dialogue_opener')}")
            print(f"  - Info: {npc.get('quest_info')[:80]}...")
            print(f"  - Urgency: {npc.get('urgency')}")
    else:
        print(f"[FAIL] No quest NPC found in temple")
        print(f"  Temple has {len(location['npcs'])} NPCs total")

    print()

    # Test 2: Quest should inject into tavern
    print("=" * 60)
    print("TEST 2: High Priority Quest (Treasure Map)")
    print("=" * 60)

    # Reset quest manager to allow same quest to appear again
    quest_manager.active_quests = []

    context2 = {'current_day': 0}  # Fresh context
    location = location_manager.get_or_generate_location('pirate_tavern', context2)

    quest_npcs = [npc for npc in location['npcs'] if npc.get('is_quest_giver', False)]

    if quest_npcs:
        print(f"[SUCCESS] Quest NPC injected into tavern!")
        for npc in quest_npcs:
            print(f"  - NPC: {npc.get('name')}")
            print(f"  - Quest: {npc.get('quest_title')}")
            print(f"  - Opener: {npc.get('dialogue_opener')}")
    else:
        print(f"[FAIL] No quest NPC found in tavern")

    print()

    # Test 3: Quest shouldn't inject in wrong location
    print("=" * 60)
    print("TEST 3: Quest Filtering (Beach - No Quests)")
    print("=" * 60)

    quest_manager.active_quests = []

    context3 = {'current_day': 0}  # Fresh context
    location = location_manager.get_or_generate_location('beach', context3)

    quest_npcs = [npc for npc in location['npcs'] if npc.get('is_quest_giver', False)]

    if quest_npcs:
        print(f"[UNEXPECTED] Quest NPC found in beach (shouldn't happen)")
        for npc in quest_npcs:
            print(f"  - Quest: {npc.get('quest_title')}")
    else:
        print(f"[SUCCESS] No quest NPCs in beach (correct)")
        print(f"  Beach has {len(location['npcs'])} regular NPCs")

    print()

    # Test 4: Active quests list
    print("=" * 60)
    print("TEST 4: Active Quests Tracking")
    print("=" * 60)

    active = quest_manager.get_active_quests()
    print(f"Active quests: {len(active)}")
    for quest in active:
        print(f"  - [{quest['priority']}] {quest['title']}")
        print(f"    Days remaining: {quest['days_remaining']}")

    print()

    # Test 5: Quest consequence system
    print("=" * 60)
    print("TEST 5: Quest Deadline & Consequences")
    print("=" * 60)

    print(f"Current day: {quest_manager.current_day}")

    # Advance time to day 4 (past wizard quest deadline of 3 days)
    consequences = []
    for day in range(1, 5):
        daily_consequences = quest_manager.advance_day()
        consequences.extend(daily_consequences)
        if daily_consequences:
            print(f"Day {quest_manager.current_day}: {len(daily_consequences)} consequence(s)")

    print()

    if consequences:
        print(f"[SUCCESS] Consequences applied!")
        for consequence in consequences:
            print(f"\nQuest: {consequence.get('quest_title')}")
            print(f"Outcome: {consequence.get('outcome')}")
            print(f"Multiverse saved: {consequence.get('multiverse_saved', 'N/A')}")
            print(f"Narrative preview: {consequence.get('narrative', '')[:100]}...")
            if consequence.get('game_over'):
                print(f"[GAME OVER] {consequence.get('ending_id')}")
    else:
        print("[INFO] No consequences triggered (quests may still be active)")

    print()

    # Test 6: World flags
    print("=" * 60)
    print("TEST 6: World State Flags")
    print("=" * 60)

    world_state = quest_manager.get_world_state()
    print(f"Current day: {world_state['current_day']}")
    print(f"Active quests: {world_state['active_quests']}")
    print(f"Completed quests: {world_state['completed_quests']}")
    print(f"Failed quests: {world_state['failed_quests']}")
    print(f"Critical quests pending: {world_state['critical_quests_pending']}")
    print(f"World flags: {world_state['world_flags']}")

    print()
    print("=" * 60)
    print(" QUEST INJECTION TESTS COMPLETE")
    print("=" * 60)


if __name__ == '__main__':
    test_quest_injection()
