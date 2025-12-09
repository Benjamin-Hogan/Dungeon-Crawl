"""
Story Engine
Handles story loading, scene management, and narrative flow.
"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any


class StoryEngine:
    """Manages story loading, scene transitions, and narrative state."""

    def __init__(self, stories_path: str = "data/stories"):
        """
        Initialize the story engine.

        Args:
            stories_path: Path to directory containing story YAML files
        """
        self.stories_path = Path(stories_path)
        self.current_story = None
        self.current_scene_id = None
        self.story_state = {}  # Flags and variables for current playthrough
        self.loaded_stories = {}  # Cache of loaded story data

    def load_story(self, story_id: str) -> Dict:
        """
        Load a story from modular directory or legacy YAML file.

        Args:
            story_id: Story identifier (directory name or filename without .yaml)

        Returns:
            Story data dictionary
        """
        # Check cache first
        if story_id in self.loaded_stories:
            return self.loaded_stories[story_id]

        # Check if modular directory exists
        story_dir = self.stories_path / story_id
        story_file = self.stories_path / f"{story_id}.yaml"

        if story_dir.exists() and story_dir.is_dir():
            # Load modular story structure
            story_data = self._load_modular_story(story_dir)
        elif story_file.exists():
            # Load legacy monolithic YAML file
            with open(story_file, 'r', encoding='utf-8') as f:
                story_data = yaml.safe_load(f)
        else:
            raise FileNotFoundError(f"Story not found: {story_id} (neither directory nor YAML file)")

        # Cache the loaded story
        self.loaded_stories[story_id] = story_data
        return story_data

    def _load_modular_story(self, story_dir: Path) -> Dict:
        """
        Load a story from modular directory structure.

        Args:
            story_dir: Path to story directory

        Returns:
            Story data dictionary in legacy format
        """
        # Load metadata
        metadata_file = story_dir / 'metadata.yaml'
        if not metadata_file.exists():
            raise FileNotFoundError(f"metadata.yaml not found in {story_dir}")

        with open(metadata_file, 'r', encoding='utf-8') as f:
            metadata = yaml.safe_load(f)

        # Load all scenes from act directories
        scenes = []
        scenes_dir = story_dir / 'scenes'
        if scenes_dir.exists():
            # Load scenes from each act in order
            for act_dir in sorted(scenes_dir.iterdir()):
                if act_dir.is_dir():
                    # Load scene files in numerical order
                    for scene_file in sorted(act_dir.glob('*.yaml')):
                        with open(scene_file, 'r', encoding='utf-8') as f:
                            scene_data = yaml.safe_load(f)
                            scenes.append(scene_data)

        # Load optional components
        multiverse_impacts = []
        multiverse_file = story_dir / 'multiverse_impacts.yaml'
        if multiverse_file.exists():
            with open(multiverse_file, 'r', encoding='utf-8') as f:
                multiverse_data = yaml.safe_load(f)
                multiverse_impacts = multiverse_data.get('impacts', [])

        # Combine into legacy format
        story_data = {
            'story': {
                **metadata.get('story', {}),
                'scenes': scenes,
                'multiverse_impacts': multiverse_impacts
            }
        }

        return story_data

    def start_story(self, story_id: str, character: Dict) -> Dict:
        """
        Start a new story playthrough.

        Args:
            story_id: Story to start
            character: Player character data

        Returns:
            Initial scene data
        """
        self.current_story = self.load_story(story_id)
        self.story_state = {}
        self.character = character

        # Get first scene
        scenes = self.current_story.get('story', {}).get('scenes', [])
        if not scenes:
            raise ValueError(f"Story {story_id} has no scenes")

        self.current_scene_id = scenes[0]['id']
        return self.get_current_scene()

    def get_current_scene(self) -> Dict:
        """
        Get the current scene data with all options filtered.

        Returns:
            Scene data with available options
        """
        if not self.current_story:
            raise RuntimeError("No story is currently active")

        scenes = self.current_story.get('story', {}).get('scenes', [])
        scene = next((s for s in scenes if s['id'] == self.current_scene_id), None)

        if not scene:
            raise ValueError(f"Scene not found: {self.current_scene_id}")

        # Create a copy to avoid modifying original
        scene_data = scene.copy()

        # Filter options based on conditions
        scene_data['available_options'] = self.get_available_options(scene)

        # Process multiverse checks
        scene_data['multiverse_text'] = self.check_multiverse_conditions(scene)

        # Inject character data into text
        scene_data['text'] = self._inject_variables(scene.get('text', ''))

        return scene_data

    def get_available_options(self, scene: Dict) -> List[Dict]:
        """
        Filter scene options based on character state and requirements.

        Args:
            scene: Scene data dictionary

        Returns:
            List of available option dictionaries
        """
        options = scene.get('options', [])
        available = []

        for option in options:
            # Check if option is available
            if self._check_option_requirements(option):
                available.append(option)

        # Check for conditional options
        conditional_options = scene.get('conditional_options', [])
        for cond_opt in conditional_options:
            condition = cond_opt.get('condition')
            if self._evaluate_condition(condition):
                available.append(cond_opt.get('option'))

        return available

    def _check_option_requirements(self, option: Dict) -> bool:
        """
        Check if an option's requirements are met.

        Args:
            option: Option dictionary

        Returns:
            True if requirements are met
        """
        requirements = option.get('requirements', {})

        # Check gold requirement
        if 'gold' in requirements:
            character_gold = self.character.get('currency', {}).get('gold', 0)
            if character_gold < requirements['gold']:
                return False

        # Check item requirement
        if 'item' in requirements:
            inventory = self.character.get('inventory', [])
            has_item = any(i.get('item') == requirements['item'] for i in inventory)
            if not has_item:
                return False

        # Check story flag requirement
        if 'flag' in requirements:
            flag_name = requirements['flag']
            flag_value = requirements.get('flag_value', True)
            if self.story_state.get(flag_name) != flag_value:
                return False

        return True

    def _evaluate_condition(self, condition: str) -> bool:
        """
        Evaluate a condition string against current story state.

        Args:
            condition: Condition expression (e.g., "flag_name == true")

        Returns:
            True if condition is met
        """
        if not condition:
            return True

        # Simple evaluation - can be expanded
        # Format: "variable == value" or "variable != value"
        if '==' in condition:
            var, value = condition.split('==')
            var = var.strip()
            value = value.strip().lower()

            state_value = str(self.story_state.get(var, '')).lower()

            return state_value == value

        elif '!=' in condition:
            var, value = condition.split('!=')
            var = var.strip()
            value = value.strip().lower()

            state_value = str(self.story_state.get(var, '')).lower()

            return state_value != value

        # If no operator, check if flag is truthy
        return bool(self.story_state.get(condition.strip()))

    def process_choice(self, choice_id: str, multiverse_manager=None) -> Dict:
        """
        Process a player's choice and transition to next scene.

        Args:
            choice_id: ID of the chosen option
            multiverse_manager: Optional multiverse manager for recording events

        Returns:
            Transition result with next scene
        """
        current_scene = self.get_current_scene()
        options = current_scene['available_options']

        chosen_option = next((o for o in options if o['id'] == choice_id), None)

        if not chosen_option:
            raise ValueError(f"Invalid choice: {choice_id}")

        # Apply state changes
        state_changes = chosen_option.get('state_changes', {})
        self.story_state.update(state_changes)

        # Apply costs
        cost = chosen_option.get('cost', {})
        if 'gold' in cost:
            current_gold = self.character.get('currency', {}).get('gold', 0)
            self.character['currency']['gold'] = current_gold - cost['gold']

        # Record event if significant
        if multiverse_manager and chosen_option.get('multiverse_event'):
            multiverse_manager.record_event(
                chosen_option['multiverse_event'],
                self.character,
                {'scene': self.current_scene_id}
            )

        # Get next scene
        next_scene_id = chosen_option.get('goto')

        if next_scene_id:
            self.current_scene_id = next_scene_id
            return {
                'success': True,
                'next_scene': self.get_current_scene(),
                'choice_made': choice_id
            }
        else:
            # No next scene = end of story
            return {
                'success': True,
                'story_complete': True,
                'choice_made': choice_id
            }

    def check_multiverse_conditions(self, scene: Dict) -> List[str]:
        """
        Check for multiverse references that should be displayed.

        Args:
            scene: Scene data dictionary

        Returns:
            List of multiverse reference texts to display
        """
        multiverse_checks = scene.get('multiverse_checks', [])
        references = []

        # This would integrate with MultiverseManager
        # For now, return empty list
        # TODO: Implement with multiverse manager

        return references

    def _inject_variables(self, text: str) -> str:
        """
        Inject character and story variables into text.

        Args:
            text: Text with {variable} placeholders

        Returns:
            Text with variables replaced
        """
        if not text:
            return ""

        # Replace character variables
        if self.character:
            text = text.replace("{character.name}", self.character.get('name', 'Hero'))
            text = text.replace("{character.race}", self.character.get('race', ''))
            text = text.replace("{character.class}", self.character.get('class', ''))

        # Replace story state variables
        for key, value in self.story_state.items():
            text = text.replace(f"{{state.{key}}}", str(value))

        return text

    def get_story_list(self, character: Optional[Dict] = None) -> List[Dict]:
        """
        Get list of available stories, optionally filtered by character.

        Args:
            character: Optional character data for filtering

        Returns:
            List of story metadata
        """
        stories = []
        processed_ids = set()

        if not self.stories_path.exists():
            return stories

        # Find all story directories (modular format)
        for story_dir in self.stories_path.iterdir():
            if story_dir.is_dir() and (story_dir / 'metadata.yaml').exists():
                try:
                    story_data = self.load_story(story_dir.name)
                    story_info = story_data.get('story', {})

                    stories.append({
                        'id': story_dir.name,
                        'title': story_info.get('title', story_dir.name),
                        'genre': story_info.get('genre', 'Unknown'),
                        'estimated_length': story_info.get('estimated_length', 'Unknown')
                    })
                    processed_ids.add(story_dir.name)
                except Exception as e:
                    print(f"Error loading story {story_dir.name}: {e}")

        # Find all legacy YAML files
        for story_file in self.stories_path.glob("*.yaml"):
            # Skip if already processed as directory
            if story_file.stem in processed_ids:
                continue

            try:
                story_data = self.load_story(story_file.stem)
                story_info = story_data.get('story', {})

                stories.append({
                    'id': story_file.stem,
                    'title': story_info.get('title', story_file.stem),
                    'genre': story_info.get('genre', 'Unknown'),
                    'estimated_length': story_info.get('estimated_length', 'Unknown')
                })
            except Exception as e:
                print(f"Error loading story {story_file}: {e}")

        return stories


# Example usage
if __name__ == "__main__":
    engine = StoryEngine()
    print("Story Engine initialized")
    print(f"Stories path: {engine.stories_path}")
