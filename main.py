"""
Multiverse RPG - Main Entry Point
Launches the game server and initializes core systems.
"""

import os
import sys
from pathlib import Path

# Add engine to path
sys.path.insert(0, str(Path(__file__).parent))

from flask import Flask, render_template, request, jsonify, session
from engine import (
    RPGEngine,
    StoryEngine,
    ActionParser,
    CharacterManager,
    MultiverseManager,
    ItemManager,
    StoryGenerator,
    LocationManager,
    QuestManager
)

# Initialize Flask appabout:blank#blocked
app = Flask(__name__,
            template_folder='ui/templates',
            static_folder='ui/static')
app.secret_key = 'multiverse_rpg_secret_key_change_in_production'

# Initialize game engines
rpg_engine = RPGEngine()
story_engine = StoryEngine()
action_parser = ActionParser()
character_manager = CharacterManager()
multiverse_manager = MultiverseManager()
item_manager = ItemManager()
story_generator = StoryGenerator()
quest_manager = QuestManager("data/stories/pirate_adventure")
location_manager = LocationManager(story_generator, "data/stories/pirate_adventure", quest_manager)


# Helper functions to manage game state in session
def get_character():
    """Get current character from session."""
    return session.get('character')

def set_character(character):
    """Save character to session."""
    session['character'] = character

def get_scene():
    """Get current scene from session."""
    return session.get('current_scene')

def set_scene(scene):
    """Save current scene to session."""
    session['current_scene'] = scene

def get_run_id():
    """Get current run ID from session."""
    return session.get('run_id')

def set_run_id(run_id):
    """Save run ID to session."""
    session['run_id'] = run_id

def get_quest_state():
    """Get quest manager state from session."""
    return session.get('quest_state', {
        'active_quests': [],
        'completed_quests': [],
        'failed_quests': [],
        'current_day': 0,
        'world_flags': [],
        'triggered_encounters': []
    })

def save_quest_state():
    """Save current quest manager state to session."""
    session['quest_state'] = {
        'active_quests': quest_manager.active_quests,
        'completed_quests': quest_manager.completed_quests,
        'failed_quests': quest_manager.failed_quests,
        'current_day': quest_manager.current_day,
        'world_flags': list(quest_manager.world_flags),
        'triggered_encounters': quest_manager.triggered_encounters
    }

def load_quest_state():
    """Load quest state from session into quest_manager."""
    state = get_quest_state()
    quest_manager.active_quests = state['active_quests']
    quest_manager.completed_quests = state['completed_quests']
    quest_manager.failed_quests = state['failed_quests']
    quest_manager.current_day = state['current_day']
    quest_manager.world_flags = set(state['world_flags'])
    quest_manager.triggered_encounters = state['triggered_encounters']


@app.route('/')
def index():
    """Main landing page."""
    return render_template('index.html')


@app.route('/character/create', methods=['GET'])
def character_creation():
    """Character creation page."""
    races = character_manager.races.get('races', {})
    classes = character_manager.classes.get('classes', {})
    backgrounds = character_manager.backgrounds.get('backgrounds', {})

    return render_template('character_creation.html',
                         races=races,
                         classes=classes,
                         backgrounds=backgrounds)


@app.route('/character/create', methods=['POST'])
def create_character():
    """Handle character creation."""
    try:
        data = request.json

        character = character_manager.create_character(
            name=data['name'],
            race=data['race'],
            char_class=data['class'],
            background=data['background']
        )

        set_character(character)

        return jsonify({
            'success': True,
            'character': character
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/story/list', methods=['GET'])
def list_stories():
    """Get list of available stories."""
    stories = story_engine.get_story_list(get_character())

    return jsonify({
        'success': True,
        'stories': stories
    })


@app.route('/story/start/<story_id>', methods=['POST'])
def start_story(story_id):
    """Start a new story."""
    try:
        character = get_character()

        if not character:
            return jsonify({
                'success': False,
                'error': 'No character created'
            }), 400

        # Start multiverse run tracking
        run_id = multiverse_manager.start_run(character, story_id)
        set_run_id(run_id)

        # Load story
        scene = story_engine.start_story(story_id, character)
        set_scene(scene)

        return jsonify({
            'success': True,
            'scene': scene,
            'character': character
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/game/action', methods=['POST'])
def process_action():
    """Process a player action."""
    try:
        data = request.json
        action_type = data.get('action_type')

        character = get_character()
        scene = get_scene()

        if not character or not scene:
            return jsonify({
                'success': False,
                'error': 'No active game'
            }), 400

        # Load quest state from session
        load_quest_state()

        result = {}

        # Handle different action types
        if action_type == 'choice':
            # Player selected a menu option
            choice_id = data.get('choice_id')
            result = story_engine.process_choice(choice_id, multiverse_manager)
            set_scene(result.get('next_scene'))

        elif action_type == 'natural_language':
            # Player typed free-form input
            text = data.get('text')
            available_skills = list(character['skills'].keys())

            parsed = action_parser.parse_input(text, available_skills, scene)

            if parsed['action_type'] == 'location_navigation':
                # Player wants to go somewhere
                location_input = parsed['location_input']

                # Resolve location
                resolution = location_manager.resolve_location_type(location_input)

                if not resolution['valid']:
                    # Invalid location for this setting
                    result = {
                        'success': False,
                        'action': 'location_navigation',
                        'error': resolution['reason'],
                        'suggestions': resolution['suggestions']
                    }
                else:
                    # Generate/retrieve location
                    location_type = resolution['location_type']
                    context = {
                        'character': character,
                        'quest_flags': session.get('quest_flags', []),
                        'current_day': quest_manager.current_day
                    }

                    location = location_manager.get_or_generate_location(location_type, context)

                    # Check for quest NPCs
                    quest_npcs = [npc for npc in location['npcs'] if npc.get('is_quest_giver', False)]

                    # Build description with quest NPCs
                    description = location['description']
                    if quest_npcs:
                        for quest_npc in quest_npcs:
                            description += f"\n\n{quest_npc['name']} approaches you urgently."
                            if quest_npc.get('dialogue_opener'):
                                description += f' "{quest_npc["dialogue_opener"]}"'

                    # Convert location to scene format
                    location_scene = {
                        'id': location['id'],
                        'title': location.get('type', location_type).replace('_', ' ').title(),
                        'text': description,
                        'available_options': [
                            {
                                'id': 'explore',
                                'text': 'Explore the area'
                            },
                            {
                                'id': 'leave',
                                'text': 'Leave'
                            }
                        ],
                        'location_data': location,  # Store full location data
                        'quest_npcs': quest_npcs  # Include quest NPCs for frontend
                    }

                    # Add quest NPC interactions
                    for quest_npc in quest_npcs:
                        location_scene['available_options'].insert(0, {
                            'id': f"talk_to_{quest_npc['id']}",
                            'text': f"Talk to {quest_npc['name']}",
                            'quest_id': quest_npc.get('quest_id'),
                            'quest_title': quest_npc.get('quest_title')
                        })

                    set_scene(location_scene)

                    # Save quest state after location generation
                    save_quest_state()

                    result = {
                        'success': True,
                        'action': 'location_navigation',
                        'location_type': location_type,
                        'scene': location_scene,
                        'active_quests': quest_manager.get_active_quests(),
                        'current_day': quest_manager.current_day
                    }

            elif parsed['action_type'] == 'skill_check':
                # Perform skill check
                skill_result = rpg_engine.skill_check(
                    character,
                    parsed['skill'],
                    dc=data.get('dc', 15)
                )
                result = {
                    'success': True,
                    'action': 'skill_check',
                    'skill': parsed['skill'],
                    'result': skill_result
                }
            else:
                result = parsed

        elif action_type == 'combat':
            # Handle combat action
            enemy = data.get('enemy')
            weapon_damage = item_manager.get_weapon_damage(character)

            combat_result = rpg_engine.combat_round(
                character,
                enemy,
                weapon_damage
            )

            if combat_result['hit']:
                rpg_engine.apply_damage(enemy, combat_result['damage'])

            result = {
                'success': True,
                'action': 'combat',
                'result': combat_result
            }

        elif action_type == 'use_item':
            # Use a consumable item
            item_id = data.get('item_id')
            item_result = item_manager.use_consumable(character, item_id, rpg_engine)
            result = item_result

        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/character/sheet', methods=['GET'])
def character_sheet():
    """Get current character data."""
    character = get_character()

    if not character:
        return jsonify({
            'success': False,
            'error': 'No character'
        }), 400

    return jsonify({
        'success': True,
        'character': character
    })


@app.route('/quests', methods=['GET'])
def get_quests():
    """Get current quest status."""
    character = get_character()

    if not character:
        return jsonify({
            'success': False,
            'error': 'No active game'
        }), 400

    # Load quest state
    load_quest_state()

    return jsonify({
        'success': True,
        'active_quests': quest_manager.get_active_quests(),
        'completed_quests': len(quest_manager.completed_quests),
        'failed_quests': len(quest_manager.failed_quests),
        'current_day': quest_manager.current_day,
        'world_state': quest_manager.get_world_state()
    })


@app.route('/quests/advance_time', methods=['POST'])
def advance_time():
    """Advance in-game time and check for quest consequences."""
    character = get_character()

    if not character:
        return jsonify({
            'success': False,
            'error': 'No active game'
        }), 400

    # Load quest state
    load_quest_state()

    # Advance day
    consequences = quest_manager.advance_day()

    # Save quest state
    save_quest_state()

    return jsonify({
        'success': True,
        'current_day': quest_manager.current_day,
        'consequences': consequences
    })


@app.route('/multiverse/stats', methods=['GET'])
def multiverse_stats():
    """Get multiverse statistics."""
    stats = multiverse_manager.get_statistics()
    history = multiverse_manager.get_run_history(limit=5)
    world_state = multiverse_manager.get_world_state()

    return jsonify({
        'success': True,
        'statistics': stats,
        'recent_runs': history,
        'world_state': world_state
    })


@app.route('/game', methods=['GET'])
def game_window():
    """Main game window."""
    return render_template('game_window.html')


@app.route('/test', methods=['GET'])
def test_systems():
    """Test endpoint to verify all systems work."""
    try:
        # Test dice rolling
        dice_result = rpg_engine.roll_dice("2d6+3")

        # Test loading data
        races = len(character_manager.races.get('races', {}))
        classes = len(character_manager.classes.get('classes', {}))
        items = len(item_manager.all_items)

        # Test database
        mv_stats = multiverse_manager.get_statistics()

        return jsonify({
            'success': True,
            'systems': {
                'rpg_engine': 'OK',
                'dice_test': dice_result,
                'character_manager': f'{races} races, {classes} classes loaded',
                'item_manager': f'{items} items loaded',
                'multiverse_manager': 'OK',
                'multiverse_stats': mv_stats
            }
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/dev/reload', methods=['POST'])
def reload_stories():
    """Reload story cache (for hot-reload during development)."""
    try:
        story_engine.loaded_stories.clear()
        print("\n[HOT-RELOAD] Story cache cleared by manual reload")

        return jsonify({
            'success': True,
            'message': 'Story cache cleared - changes will apply on next load'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("=" * 50)
    print("MULTIVERSE RPG - Starting Server")
    print("=" * 50)
    print(f"Working directory: {os.getcwd()}")
    print(f"Python version: {sys.version}")
    print("\nInitializing game systems...")

    # Verify data files exist
    data_path = Path("data")
    if not data_path.exists():
        print("WARNING: data/ directory not found!")

    # Configure Flask to watch story YAML files for changes
    extra_files = []
    stories_path = Path("data/stories")
    if stories_path.exists():
        # Add all YAML files to Flask's watch list
        for yaml_file in stories_path.rglob("*.yaml"):
            extra_files.append(str(yaml_file))
        print(f"[HOT-RELOAD] Watching {len(extra_files)} story files for changes")
        print("[HOT-RELOAD] Server will auto-restart when YAML files are modified")
    else:
        print("WARNING: data/stories directory not found - hot-reload disabled")

    print("\nServer starting on http://localhost:5000")
    print("Press Ctrl+C to quit")
    print("=" * 50)

    app.run(debug=True, host='0.0.0.0', port=5000, extra_files=extra_files)
