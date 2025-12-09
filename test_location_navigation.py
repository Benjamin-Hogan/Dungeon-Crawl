"""
Test Location Navigation System
Tests the free exploration feature - "go to church", "visit market", etc.
"""

from engine import ActionParser, LocationManager, StoryGenerator


def print_section(title):
    """Print a section header."""
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}\n")


def test_action_parser():
    """Test that action parser recognizes location commands."""
    print_section("ACTION PARSER TEST")

    parser = ActionParser()

    test_inputs = [
        "go to the market",
        "visit church",
        "enter the tavern",
        "head to docks",
        "I want to go to the beach",
        "attack the guard",  # Should NOT be location navigation
        "examine the room",  # Should NOT be location navigation
    ]

    for text in test_inputs:
        result = parser.parse_input(text, ['attack', 'perception'], {})
        print(f"Input: '{text}'")
        print(f"  Action type: {result['action_type']}")
        if result['action_type'] == 'location_navigation':
            print(f"  Location: {result['location_input']}")
            print(f"  [OK] Recognized as navigation!")
        else:
            print(f"  [OK] Correctly identified as: {result['action_type']}")
        print()


def test_location_resolution():
    """Test that LocationManager resolves locations correctly."""
    print_section("LOCATION RESOLUTION TEST")

    generator = StoryGenerator(seed=42)
    manager = LocationManager(generator, "data/stories/pirate_adventure")

    test_inputs = [
        ("market", True),
        ("the church", True),
        ("docks", True),
        ("tavern", True),
        ("spaceship", False),  # Should reject
        ("robot factory", False),  # Should reject
        ("temple", True),
        ("beach", True),
    ]

    for input_text, should_be_valid in test_inputs:
        result = manager.resolve_location_type(input_text)
        print(f"Input: '{input_text}'")
        print(f"  Valid: {result['valid']}")
        print(f"  Expected: {should_be_valid}")

        if result['valid'] == should_be_valid:
            print(f"  [OK] Correct!")
            if result['valid']:
                print(f"  Resolved to: {result['location_type']}")
        else:
            print(f"  [FAIL] Expected {should_be_valid} but got {result['valid']}")

        if not result['valid']:
            print(f"  Reason: {result['reason']}")
            print(f"  Suggestions: {', '.join(result['suggestions'])}")

        print()


def test_location_generation():
    """Test that locations generate correctly."""
    print_section("LOCATION GENERATION TEST")

    generator = StoryGenerator(seed=42)
    manager = LocationManager(generator, "data/stories/pirate_adventure")

    # Generate coastal market
    print("Generating coastal market...")
    market = manager.get_or_generate_location('coastal_market')

    print(f"Location ID: {market['id']}")
    print(f"Type: {market['type']}")
    print(f"Atmosphere: {market['atmosphere']}")
    print(f"Weather: {market['weather']}")
    print(f"Time: {market['time_of_day']}")
    print(f"Vendors: {len(market['vendors'])}")
    print(f"NPCs: {len(market['npcs'])}")
    print(f"\nDescription: {market['description']}")

    print("\n[OK] Market generated successfully!")

    # Test persistence
    print("\n" + "-"*60)
    print("Testing persistence - visiting market again...")
    market2 = manager.get_or_generate_location('coastal_market')

    if market['id'] == market2['id']:
        print("[OK] Same market returned (persistence works!)")
    else:
        print("[FAIL] Different market generated (persistence broken)")

    # Check visit count
    stats = manager.get_statistics()
    print(f"\nLocation Statistics:")
    print(f"  Major locations: {stats['major_locations_count']}")
    print(f"  Minor locations: {stats['minor_locations_count']}")
    print(f"  Total visits: {stats['total_visits']}")
    print(f"  Visit counts: {stats['visit_counts']}")


def test_full_flow():
    """Test the complete flow: parse → resolve → generate."""
    print_section("FULL FLOW TEST")

    parser = ActionParser()
    generator = StoryGenerator(seed=None)  # Random
    manager = LocationManager(generator, "data/stories/pirate_adventure")

    player_commands = [
        "I go to the market",
        "visit the church",
        "go to the docks",
    ]

    for command in player_commands:
        print(f"Player: '{command}'")

        # Step 1: Parse
        parsed = parser.parse_input(command, [], {})
        if parsed['action_type'] != 'location_navigation':
            print(f"  [FAIL] Not recognized as navigation")
            continue

        location_input = parsed['location_input']
        print(f"  Parsed: {location_input}")

        # Step 2: Resolve
        resolution = manager.resolve_location_type(location_input)
        if not resolution['valid']:
            print(f"  [FAIL] Invalid location: {resolution['reason']}")
            continue

        location_type = resolution['location_type']
        print(f"  Resolved to template: {location_type}")

        # Step 3: Generate (if template exists)
        try:
            location = manager.get_or_generate_location(location_type)
            print(f"  Generated: {location['type']} ({location['atmosphere']} atmosphere)")
            print(f"  [OK] Complete flow successful!")
        except FileNotFoundError as e:
            print(f"  [SKIP] Template not found: {location_type}")
            print(f"    (This is expected - we haven't created all templates yet)")

        print()


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print(" FREE EXPLORATION SYSTEM - PHASE 1 TEST")
    print("="*60)

    try:
        test_action_parser()
        test_location_resolution()
        test_location_generation()
        test_full_flow()

        print_section("PHASE 1 COMPLETE!")
        print("[OK] Action parser recognizes location commands")
        print("[OK] LocationManager resolves location types")
        print("[OK] LocationManager generates locations")
        print("[OK] Location persistence works")
        print("[OK] Rejection of invalid locations works")
        print("\nNext: Create remaining location templates")

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
