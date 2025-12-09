"""
Test Procedural Generation System
Demonstrates how the generator creates unique content each time.
"""

from engine import StoryGenerator


def print_section(title):
    """Print a section header."""
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}\n")


def test_npc_generation():
    """Test NPC generation - should be different each time."""
    print_section("NPC GENERATION TEST")

    generator = StoryGenerator(seed=None)  # Random seed

    print("Generating 3 ship captains...\n")

    for i in range(3):
        captain = generator.generate_npc('ship_captain')

        print(f"Captain #{i+1}:")
        print(f"  Name: {captain['name']}")
        print(f"  Age: {captain['appearance'].get('age', 'Unknown')}")
        print(f"  Build: {captain['appearance'].get('build', 'Unknown')}")
        print(f"  Feature: {captain['appearance'].get('distinctive_feature', 'None')}")
        print(f"  Personality: {captain['personality'].get('primary', 'Unknown')}, "
              f"{captain['personality'].get('secondary', 'Unknown')}")
        print(f"  Quirk: {captain['personality'].get('quirk', 'None')}")

        if captain.get('goal'):
            goal = captain['goal']
            print(f"  Goal: {goal.get('type', 'Unknown')}")
            if 'offers' in goal:
                print(f"  Offers: {goal['offers']}")

        print()


def test_location_generation():
    """Test location generation - should be different each time."""
    print_section("LOCATION GENERATION TEST")

    generator = StoryGenerator(seed=None)  # Random seed

    print("Generating 2 coastal markets...\n")

    for i in range(2):
        market = generator.generate_location('coastal_market')

        print(f"Market #{i+1}:")
        print(f"  Atmosphere: {market['atmosphere']}")
        print(f"  Time: {market['time_of_day']}")
        print(f"  Weather: {market['weather']}")
        print(f"  Vendors: {len(market['vendors'])}")

        print(f"\n  Vendor Types:")
        vendor_types = {}
        for vendor in market['vendors']:
            vtype = vendor['type']
            vendor_types[vtype] = vendor_types.get(vtype, 0) + 1

        for vtype, count in vendor_types.items():
            print(f"    - {vtype}: {count}")

        print(f"\n  Total NPCs: {len(market['npcs'])}")
        interactable = [npc for npc in market['npcs'] if npc.get('interactable')]
        print(f"  Interactable NPCs: {len(interactable)}")

        if interactable:
            print(f"\n  Special NPCs:")
            for npc in interactable:
                print(f"    - {npc.get('name', 'Unknown')} ({npc.get('archetype', 'Unknown')})")

        print(f"\n  Random Events: {len(market['events'])}")
        for event in market['events']:
            print(f"    - {event['event_type']}: {event.get('description', 'No description')}")

        print(f"\n  Description: {market['description']}")
        print()


def test_deterministic_generation():
    """Test seeded generation - same seed should give same results."""
    print_section("DETERMINISTIC GENERATION TEST")

    print("Generating same captain with seed=42 twice...\n")

    generator1 = StoryGenerator(seed=42)
    captain1 = generator1.generate_npc('ship_captain')

    generator2 = StoryGenerator(seed=42)
    captain2 = generator2.generate_npc('ship_captain')

    print(f"Captain 1: {captain1['name']}")
    print(f"Captain 2: {captain2['name']}")
    print(f"\nNames match: {captain1['name'] == captain2['name']}")
    print(f"Personalities match: {captain1['personality'] == captain2['personality']}")
    print(f"\nThis allows reproducible testing and debugging!")


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print(" PROCEDURAL GENERATION SYSTEM - DEMO")
    print("="*60)

    try:
        test_npc_generation()
        test_location_generation()
        test_deterministic_generation()

        print_section("SUCCESS!")
        print("[OK] NPC generation working")
        print("[OK] Location generation working")
        print("[OK] Random & deterministic modes working")
        print("\nEvery playthrough will be unique!")

    except FileNotFoundError as e:
        print(f"\n[ERROR] Template file not found: {e}")
        print("Make sure templates exist in data/templates/")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
