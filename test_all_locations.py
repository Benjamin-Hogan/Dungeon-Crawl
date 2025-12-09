"""
Test All Location Templates
Verify all 12 location templates generate correctly
"""

from engine import StoryGenerator, LocationManager


def test_all_templates():
    """Test that all location templates can be generated."""

    generator = StoryGenerator(seed=42)
    manager = LocationManager(generator, "data/stories/pirate_adventure")

    # All templates that should exist
    templates = [
        'coastal_market',
        'pirate_tavern',
        'temple',
        'dockside',
        'beach',
        'residential_district',
        'governors_mansion',
        'naval_fort',
        'shipyard',
        'smugglers_den',
        'jungle_path',
        'abandoned_ruins',
        'generic_building'
    ]

    print("="*60)
    print(" TESTING ALL LOCATION TEMPLATES")
    print("="*60)
    print(f"\nTotal templates to test: {len(templates)}\n")

    success_count = 0
    failed = []

    for template in templates:
        print(f"Testing: {template}...", end=" ")

        try:
            location = generator.generate_location(template)

            # Verify location has required fields
            assert 'id' in location
            assert 'type' in location
            assert 'description' in location
            assert 'npcs' in location

            print(f"[OK] - Generated with {len(location['npcs'])} NPCs")
            success_count += 1

        except FileNotFoundError:
            print("[FAIL] - Template file not found")
            failed.append(template)
        except Exception as e:
            print(f"[ERROR] - {e}")
            failed.append(template)

    print("\n" + "="*60)
    print(f"Results: {success_count}/{len(templates)} templates working")
    print("="*60)

    if failed:
        print(f"\nFailed templates: {', '.join(failed)}")
    else:
        print("\n[SUCCESS] All templates working!")

    return len(failed) == 0


def test_player_navigation():
    """Test realistic player navigation commands."""

    from engine import ActionParser

    parser = ActionParser()
    generator = StoryGenerator(seed=None)
    manager = LocationManager(generator, "data/stories/pirate_adventure")

    print("\n" + "="*60)
    print(" PLAYER NAVIGATION SIMULATION")
    print("="*60)
    print("\nSimulating player exploration...\n")

    commands = [
        "I go to the tavern",
        "visit the market",
        "I want to explore the beach",
        "head to the docks",
        "enter the temple",
        "go to the jungle",
        "I go to the mansion",
        "visit the fort",
        "I want to see the shipyard",
        "go to the ruins"
    ]

    for i, command in enumerate(commands, 1):
        print(f"{i}. Player: \"{command}\"")

        # Parse
        parsed = parser.parse_input(command, [], {})

        if parsed['action_type'] != 'location_navigation':
            print(f"   [FAIL] Not recognized as navigation")
            continue

        # Resolve
        location_input = parsed['location_input']
        resolution = manager.resolve_location_type(location_input)

        if not resolution['valid']:
            print(f"   [REJECTED] {resolution['reason']}")
            continue

        # Generate
        try:
            location = manager.get_or_generate_location(resolution['location_type'])
            print(f"   [OK] Entered {location['type']} ({location['atmosphere']} atmosphere)")
            print(f"        - {len(location['npcs'])} NPCs present")
            if location.get('vendors'):
                print(f"        - {len(location['vendors'])} vendors")
        except Exception as e:
            print(f"   [ERROR] {e}")

        print()


if __name__ == "__main__":
    all_working = test_all_templates()

    if all_working:
        test_player_navigation()

    print("\n" + "="*60)
    print(" TEST COMPLETE")
    print("="*60)
