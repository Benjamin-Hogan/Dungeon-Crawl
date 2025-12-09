 """
Quick test script to verify all systems are working.
Run this before starting the server to check setup.
"""

import sys
from pathlib import Path

print("=" * 60)
print("MULTIVERSE RPG - SYSTEM TEST")
print("=" * 60)

# Test 1: Python Version
print("\n1. Testing Python Version...")
print(f"   Python {sys.version}")
if sys.version_info < (3, 10):
    print("   [!] WARNING: Python 3.10+ recommended")
else:
    print("   [OK] Python version OK")

# Test 2: Import Engine Modules
print("\n2. Testing Engine Imports...")
try:
    from engine import (
        RPGEngine,
        StoryEngine,
        ActionParser,
        CharacterManager,
        MultiverseManager,
        ItemManager
    )
    print("   [OK] All engine modules imported successfully")
except Exception as e:
    print(f"   [ERROR] Import error: {e}")
    sys.exit(1)

# Test 3: RPG Engine
print("\n3. Testing RPG Engine...")
try:
    rpg = RPGEngine()
    dice_result = rpg.roll_dice("2d6+3")
    print(f"   Dice roll (2d6+3): {dice_result['total']}")
    print("   [OK] RPG Engine working")
except Exception as e:
    print(f"   [ERROR] RPG Engine error: {e}")

# Test 4: Character Data
print("\n4. Testing Character Data...")
try:
    char_mgr = CharacterManager()
    races = len(char_mgr.races.get('races', {}))
    classes = len(char_mgr.classes.get('classes', {}))
    backgrounds = len(char_mgr.backgrounds.get('backgrounds', {}))

    print(f"   Races: {races}")
    print(f"   Classes: {classes}")
    print(f"   Backgrounds: {backgrounds}")
    print("   [OK] Character data loaded")
except Exception as e:
    print(f"   [ERROR] Character data error: {e}")

# Test 5: Item Data
print("\n5. Testing Item Data...")
try:
    item_mgr = ItemManager()
    items = len(item_mgr.all_items)
    print(f"   Total items: {items}")
    print("   [OK] Item data loaded")
except Exception as e:
    print(f"   [ERROR] Item data error: {e}")

# Test 6: Story Data
print("\n6. Testing Story Data...")
try:
    story_engine = StoryEngine()
    stories = story_engine.get_story_list()
    print(f"   Stories available: {len(stories)}")
    for story in stories:
        print(f"   - {story['title']}")
    print("   [OK] Story data loaded")
except Exception as e:
    print(f"   [ERROR] Story data error: {e}")

# Test 7: Database
print("\n7. Testing Database...")
try:
    mv_mgr = MultiverseManager()
    stats = mv_mgr.get_statistics()
    print(f"   Total runs: {stats['total_runs']}")
    print(f"   Database: data/multiverse.db")
    print("   [OK] Database initialized")
    mv_mgr.close()
except Exception as e:
    print(f"   [ERROR] Database error: {e}")

# Test 8: Character Creation
print("\n8. Testing Character Creation...")
try:
    char_mgr = CharacterManager()
    test_char = char_mgr.create_character(
        name="Test Character",
        race="human",
        char_class="fighter",
        background="soldier"
    )
    print(f"   Created: {test_char['name']}")
    print(f"   HP: {test_char['combat']['hp']}")
    print(f"   AC: {test_char['combat']['ac']}")
    print("   [OK] Character creation working")
except Exception as e:
    print(f"   [ERROR] Character creation error: {e}")

# Test 9: Flask Dependencies
print("\n9. Testing Flask...")
try:
    import flask
    print(f"   Flask version: {flask.__version__}")
    print("   [OK] Flask installed")
except ImportError:
    print("   [ERROR] Flask not installed - run: pip install -r requirements.txt")

# Test 10: YAML Dependencies
print("\n10. Testing YAML...")
try:
    import yaml
    print(f"   PyYAML installed")
    print("   [OK] YAML parser available")
except ImportError:
    print("   [ERROR] PyYAML not installed - run: pip install -r requirements.txt")

# Summary
print("\n" + "=" * 60)
print("SYSTEM TEST COMPLETE")
print("=" * 60)
print("\nIf all tests passed, you can start the server with:")
print("  python main.py")
print("\nThen open your browser to:")
print("  http://localhost:5000")
print("=" * 60)
