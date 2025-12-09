"""
Full Quest Scenario Test
Simulates a complete playthrough with quests, consequences, and multiverse intervention.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from engine import StoryGenerator, LocationManager, QuestManager


def test_full_quest_scenario():
    """Test complete quest lifecycle."""

    print("=" * 70)
    print(" FULL QUEST SCENARIO TEST: Player Ignores Evil Wizard Quest")
    print("=" * 70)
    print()

    # Initialize systems
    story_generator = StoryGenerator(seed=42)
    quest_manager = QuestManager("data/stories/pirate_adventure")
    location_manager = LocationManager(
        story_generator,
        "data/stories/pirate_adventure",
        quest_manager
    )

    print("SCENARIO: Player explores the world, ignoring the wizard threat")
    print()

    # Day 0: Player enters temple, encounters wizard quest
    print("-" * 70)
    print(f"DAY {quest_manager.current_day}: Player visits the temple")
    print("-" * 70)

    context = {'current_day': quest_manager.current_day}
    temple = location_manager.get_or_generate_location('temple', context)

    quest_npcs = [npc for npc in temple['npcs'] if npc.get('is_quest_giver', False)]

    if quest_npcs:
        npc = quest_npcs[0]
        print(f"\n{npc['name']} approaches urgently!")
        print(f'"{npc["dialogue_opener"]}"')
        print(f"\n{npc['quest_info']}\n")
        print(f"[QUEST AVAILABLE] {npc['quest_title']}")
        print(f"[URGENCY] {npc['urgency']}")

    print(f"\nPlayer decides to ignore the quest and explore elsewhere...")
    print()

    # Check active quests
    active = quest_manager.get_active_quests()
    print(f"Active Quests: {len(active)}")
    for q in active:
        print(f"  - [{q['priority'].upper()}] {q['title']}")
        print(f"    {q['days_remaining']} days remaining")
    print()

    # Day 1: Player visits tavern
    print("-" * 70)
    print(f"DAY {quest_manager.current_day + 1}: Player visits the tavern")
    print("-" * 70)

    consequences = quest_manager.advance_day()
    if consequences:
        print("\n[CONSEQUENCES]")
        for c in consequences:
            print(f"  {c['quest_title']}: {c['outcome']}")

    context = {'current_day': quest_manager.current_day}
    tavern = location_manager.get_or_generate_location('pirate_tavern', context)

    print(f"\nPlayer drinks rum and plays cards...")
    print(f"The tavern has {len(tavern['npcs'])} NPCs present")
    print()

    # Day 2: Player explores beach
    print("-" * 70)
    print(f"DAY {quest_manager.current_day + 1}: Player explores the beach")
    print("-" * 70)

    consequences = quest_manager.advance_day()
    if consequences:
        print("\n[CONSEQUENCES]")
        for c in consequences:
            print(f"  {c['quest_title']}: {c['outcome']}")

    context = {'current_day': quest_manager.current_day}
    beach = location_manager.get_or_generate_location('beach', context)

    print(f"\nPlayer searches for treasure on the beach...")
    print(f"No quest NPCs here (beach not a quest location)")
    print()

    # Day 3: Player returns to market
    print("-" * 70)
    print(f"DAY {quest_manager.current_day + 1}: Player visits the market")
    print("-" * 70)

    consequences = quest_manager.advance_day()
    if consequences:
        print("\n[CONSEQUENCES]")
        for c in consequences:
            print(f"  {c['quest_title']}: {c['outcome']}")

    print(f"\nPlayer shops for supplies, unaware of the impending doom...")
    print()

    # Day 4: DEADLINE PASSED - CONSEQUENCES HIT
    print("-" * 70)
    print(f"DAY {quest_manager.current_day + 1}: The wizard's deadline expires")
    print("-" * 70)

    consequences = quest_manager.advance_day()

    if consequences:
        print("\n" + "!" * 70)
        print(" CRITICAL CONSEQUENCE")
        print("!" * 70 + "\n")

        for consequence in consequences:
            print(f"Quest: {consequence['quest_title']}")
            print(f"Outcome: {consequence['outcome']}")
            print()

            if consequence.get('multiverse_saved'):
                print("[MULTIVERSE INTERVENTION]")
                print("Another timeline's hero saved the world!")
                print()
                print(consequence['narrative'])
                print()
                print(f"Reputation change: {consequence.get('reputation_change', 0)}")
            else:
                print("[CATASTROPHIC FAILURE]")
                print("No one stopped the wizard...")
                print()
                print(consequence['narrative'])
                print()

                if consequence.get('game_over'):
                    print(f"\n*** GAME OVER ***")
                    print(f"Ending: {consequence.get('ending_id')}")

    else:
        print("\n[WARNING] No consequences triggered - something wrong!")

    print()

    # Final world state
    print("=" * 70)
    print(" FINAL WORLD STATE")
    print("=" * 70)

    world_state = quest_manager.get_world_state()
    print(f"Current Day: {world_state['current_day']}")
    print(f"Active Quests: {world_state['active_quests']}")
    print(f"Completed Quests: {world_state['completed_quests']}")
    print(f"Failed Quests: {world_state['failed_quests']}")
    print(f"Critical Quests Pending: {world_state['critical_quests_pending']}")
    print()

    if world_state['world_flags']:
        print("World Flags Set:")
        for flag in world_state['world_flags']:
            print(f"  - {flag}")
    else:
        print("No world flags set")

    print()
    print("=" * 70)
    print(" TEST COMPLETE")
    print("=" * 70)


if __name__ == '__main__':
    test_full_quest_scenario()
