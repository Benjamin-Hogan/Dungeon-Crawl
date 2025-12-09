"""
Procedural Story Generator
Generates NPCs, locations, quests, and events from templates.
"""

import yaml
import random
from pathlib import Path
from typing import Dict, List, Any, Optional
from copy import deepcopy


class StoryGenerator:
    """
    Generates story content from templates.

    Like a TTRPG Game Master, this system improvises details from
    authored templates and generation rules.
    """

    def __init__(self, templates_path: str = "data/templates", seed: Optional[int] = None):
        """
        Initialize the story generator.

        Args:
            templates_path: Path to templates directory
            seed: Random seed for reproducible generation (None = random)
        """
        self.templates_path = Path(templates_path)
        self.rng = random.Random(seed)
        self.seed = seed

        # Content caches (maintain consistency within a playthrough)
        self.generated_npcs = {}  # id -> NPC data
        self.generated_locations = {}  # id -> location data
        self.generated_quests = {}  # id -> quest data

        # Template libraries (loaded on demand)
        self.templates = {}
        self.name_pools = {}
        self.content_libraries = {}

    def set_seed(self, seed: int):
        """Set random seed for deterministic generation."""
        self.seed = seed
        self.rng = random.Random(seed)

    def reset_cache(self):
        """Clear all generated content (for new playthrough)."""
        self.generated_npcs.clear()
        self.generated_locations.clear()
        self.generated_quests.clear()

    # =========================================================================
    # Template Loading
    # =========================================================================

    def load_template(self, template_type: str, template_id: str) -> Dict:
        """
        Load a template file.

        Args:
            template_type: Type of template (npcs, locations, quests, etc)
            template_id: Template identifier

        Returns:
            Template data dictionary
        """
        cache_key = f"{template_type}/{template_id}"

        if cache_key in self.templates:
            return self.templates[cache_key]

        template_file = self.templates_path / template_type / f"{template_id}.yaml"

        if not template_file.exists():
            raise FileNotFoundError(f"Template not found: {template_file}")

        with open(template_file, 'r', encoding='utf-8') as f:
            template_data = yaml.safe_load(f)

        self.templates[cache_key] = template_data
        return template_data

    def load_library(self, library_name: str) -> Dict:
        """
        Load a content library (name pools, item lists, etc).

        Args:
            library_name: Library identifier

        Returns:
            Library data dictionary
        """
        if library_name in self.content_libraries:
            return self.content_libraries[library_name]

        library_file = self.templates_path / "libraries" / f"{library_name}.yaml"

        if not library_file.exists():
            raise FileNotFoundError(f"Library not found: {library_file}")

        with open(library_file, 'r', encoding='utf-8') as f:
            library_data = yaml.safe_load(f)

        self.content_libraries[library_name] = library_data
        return library_data

    # =========================================================================
    # NPC Generation
    # =========================================================================

    def generate_npc(self, archetype: str, context: Optional[Dict] = None) -> Dict:
        """
        Generate an NPC from an archetype template.

        Args:
            archetype: NPC archetype (e.g., 'ship_captain', 'merchant', 'guard')
            context: Optional context (location, quest flags, etc)

        Returns:
            Generated NPC data
        """
        context = context or {}

        # Load archetype template
        template = self.load_template('npcs', archetype)

        # Generate unique ID
        npc_id = f"{archetype}_{self.rng.randint(1000, 9999)}"

        # Check cache (maintain consistency)
        if npc_id in self.generated_npcs:
            return self.generated_npcs[npc_id]

        # Generate NPC
        npc = {
            'id': npc_id,
            'archetype': archetype,
            'name': self._generate_name(template.get('name_format', '{first_name}'),
                                       template.get('name_pools', {})),
            'appearance': self._generate_appearance(template.get('appearance', {})),
            'personality': self._generate_personality(template.get('personality_traits', {})),
            'goal': self._generate_goal(template.get('current_goal', [])),
            'dialogue_style': template.get('dialogue_style', {}),
            'relationships': template.get('relationships', {}),
            'inventory': self._generate_inventory(template.get('starting_inventory', {})),
        }

        # Add context-specific data
        if 'location' in context:
            npc['location'] = context['location']

        # Cache for consistency
        self.generated_npcs[npc_id] = npc

        return npc

    def _generate_name(self, name_format: str, name_pools: Dict) -> str:
        """Generate a name from format and pools."""
        name = name_format

        for key, pool in name_pools.items():
            if f"{{{key}}}" in name:
                choice = self.rng.choice(pool)
                name = name.replace(f"{{{key}}}", choice)

        return name.strip()

    def _generate_appearance(self, appearance_template: Dict) -> Dict:
        """Generate physical appearance."""
        appearance = {}

        # Age
        if 'age' in appearance_template:
            age_range = appearance_template['age']
            appearance['age'] = self.rng.randint(age_range.get('min', 20),
                                                age_range.get('max', 60))

        # Build
        if 'build' in appearance_template:
            appearance['build'] = self.rng.choice(appearance_template['build'])

        # Distinctive feature
        if 'distinctive_feature' in appearance_template:
            appearance['distinctive_feature'] = self.rng.choice(
                appearance_template['distinctive_feature']
            )

        return appearance

    def _generate_personality(self, personality_template: Dict) -> Dict:
        """Generate personality traits."""
        personality = {}

        # Primary trait
        if 'primary' in personality_template:
            personality['primary'] = self.rng.choice(personality_template['primary'])

        # Secondary trait
        if 'secondary' in personality_template:
            personality['secondary'] = self.rng.choice(personality_template['secondary'])

        # Quirks
        if 'quirks' in personality_template:
            personality['quirk'] = self.rng.choice(personality_template['quirks'])

        return personality

    def _generate_goal(self, goal_options: List[Dict]) -> Optional[Dict]:
        """Generate current goal/motivation."""
        if not goal_options:
            return None

        goal_template = self.rng.choice(goal_options)
        goal = deepcopy(goal_template)

        # Resolve ranges in goal (e.g., gold: {min: 100, max: 500})
        self._resolve_ranges(goal)

        return goal

    def _generate_inventory(self, inventory_template: Dict) -> List[Dict]:
        """Generate starting inventory."""
        inventory = []

        # TODO: Implement inventory generation
        # For now, return empty

        return inventory

    # =========================================================================
    # Location Generation
    # =========================================================================

    def generate_location(self, template_id: str, context: Optional[Dict] = None) -> Dict:
        """
        Generate a location from template.

        Args:
            template_id: Location template (e.g., 'coastal_market', 'tavern')
            context: Optional context (time of day, quest flags, etc)

        Returns:
            Generated location data with NPCs, events, etc
        """
        context = context or {}

        # Load template
        template = self.load_template('locations', template_id)

        # Generate unique ID
        location_id = f"{template_id}_{self.rng.randint(1000, 9999)}"

        # Check cache
        if location_id in self.generated_locations:
            return self.generated_locations[location_id]

        # Generate location
        location = {
            'id': location_id,
            'template': template_id,
            'type': template.get('scene_structure', {}).get('type', 'generic'),
            'setting': self._pick_random(template.get('scene_structure', {}).get('setting', 'town')),
            'atmosphere': self._pick_random(template.get('scene_structure', {}).get('atmosphere', ['normal'])),
            'time_of_day': self._pick_random(template.get('scene_structure', {}).get('time_of_day', ['day'])),
            'weather': self._pick_random(template.get('scene_structure', {}).get('weather', ['clear'])),
            'description': '',  # Generated later
            'npcs': [],
            'vendors': [],
            'events': [],
            'points_of_interest': []
        }

        # Generate vendors (if marketplace)
        if 'vendors' in template:
            location['vendors'] = self._generate_vendors(template['vendors'], context)

        # Generate NPCs
        if 'npcs' in template:
            location['npcs'] = self._generate_location_npcs(template['npcs'], location, context)

        # Generate random events
        if 'random_events' in template:
            location['events'] = self._generate_random_events(template['random_events'], context)

        # Generate description
        location['description'] = self._generate_location_description(location, template)

        # Cache
        self.generated_locations[location_id] = location

        return location

    def _generate_vendors(self, vendors_template: Dict, context: Dict) -> List[Dict]:
        """Generate market vendors."""
        vendors = []

        # Determine number of vendors
        count_range = vendors_template.get('count', {'min': 5, 'max': 10})
        num_vendors = self.rng.randint(count_range['min'], count_range['max'])

        # Generate vendors based on weighted types
        vendor_types = vendors_template.get('types', [])

        for _ in range(num_vendors):
            # Pick vendor type based on weight
            vendor_type = self._weighted_choice(vendor_types)

            # Check requirements
            if 'requires_flag' in vendor_type:
                if not context.get('flags', {}).get(vendor_type['requires_flag']):
                    continue

            # Generate vendor
            vendor = {
                'id': f"vendor_{self.rng.randint(1000, 9999)}",
                'type': vendor_type['type'],
                'name': self._generate_vendor_name(),
                'sells': vendor_type.get('sells', []),
                'inventory': self._generate_vendor_inventory(vendor_type.get('sells', [])),
                'personality': self.rng.choice(['friendly', 'gruff', 'eager', 'suspicious', 'bored'])
            }

            vendors.append(vendor)

        return vendors

    def _generate_vendor_name(self) -> str:
        """Generate a random vendor name."""
        # TODO: Load from name library
        first_names = ['Maria', 'Juan', 'Isabella', 'Diego', 'Carmen', 'Antonio']
        last_names = ['Garcia', 'Rodriguez', 'Martinez', 'Lopez', 'Sanchez', 'Torres']

        return f"{self.rng.choice(first_names)} {self.rng.choice(last_names)}"

    def _generate_vendor_inventory(self, item_categories: List[str]) -> List[Dict]:
        """Generate vendor's inventory."""
        inventory = []

        # TODO: Implement full inventory generation
        # For now, just list categories
        for category in item_categories:
            inventory.append({
                'category': category,
                'stock': self.rng.randint(3, 10)
            })

        return inventory

    def _generate_location_npcs(self, npcs_template: Dict, location: Dict, context: Dict) -> List[Dict]:
        """Generate NPCs for a location."""
        npcs = []

        # Check for injected quest NPC
        if 'injected_quest' in context:
            quest = context['injected_quest']
            quest_npc_data = quest.get('spawns_npc', {})

            if quest_npc_data:
                archetype = quest_npc_data.get('archetype')
                if archetype:
                    # Generate quest NPC
                    quest_npc = self.generate_npc(archetype, {'location': location['id']})
                    quest_npc['interactable'] = True
                    quest_npc['is_quest_giver'] = True
                    quest_npc['quest_id'] = quest.get('id')
                    quest_npc['quest_title'] = quest.get('title')
                    quest_npc['dialogue_opener'] = quest_npc_data.get('dialogue_opener', 'I need your help.')
                    quest_npc['quest_info'] = quest_npc_data.get('quest_info', '')
                    quest_npc['personality_override'] = quest_npc_data.get('personality', quest_npc.get('personality'))
                    quest_npc['urgency'] = quest_npc_data.get('urgency', 'normal')

                    npcs.append(quest_npc)
                    print(f"[QUEST NPC] Added {archetype} quest giver for '{quest.get('title')}'")

        # Generate crowd NPCs
        if 'crowd' in npcs_template:
            crowd_template = npcs_template['crowd']
            count_range = crowd_template.get('count', {'min': 10, 'max': 30})
            num_crowd = self.rng.randint(count_range['min'], count_range['max'])

            crowd_types = crowd_template.get('types', ['commoner'])

            for _ in range(num_crowd):
                npc_type = self.rng.choice(crowd_types)
                # These are background NPCs - minimal data
                npcs.append({
                    'id': f"crowd_{self.rng.randint(1000, 9999)}",
                    'type': npc_type,
                    'name': self._generate_vendor_name(),  # Reuse name generator
                    'interactable': False
                })

        # Generate special encounter NPCs
        if 'special_encounters' in npcs_template:
            for encounter in npcs_template['special_encounters']:
                # Check trigger condition
                trigger = encounter.get('trigger', 'always')

                if trigger == 'random':
                    # Random percentage chance
                    if self.rng.random() > 0.3:  # 30% chance
                        continue
                elif trigger == 'perception_check':
                    # Player must notice (handled later in game)
                    pass

                # Generate NPC
                archetype = encounter.get('archetype')
                special_npc = self.generate_npc(archetype, {'location': location['id']})
                special_npc['interactable'] = True

                npcs.append(special_npc)

        return npcs

    def _generate_random_events(self, events_template: List[Dict], context: Dict) -> List[Dict]:
        """Generate random events for a location."""
        triggered_events = []

        for event_template in events_template:
            # Check chance
            chance_str = event_template.get('chance', '0%')
            chance = int(chance_str.rstrip('%'))

            if self.rng.randint(1, 100) <= chance:
                event = deepcopy(event_template)

                # Resolve random choices in event
                self._resolve_random_choices(event)

                triggered_events.append(event)

        return triggered_events

    def _generate_location_description(self, location: Dict, template: Dict) -> str:
        """Generate narrative description of location."""
        # TODO: Generate rich description from location data

        desc_parts = []

        # Weather and atmosphere
        desc_parts.append(f"The {location['weather']} {location['time_of_day']} creates a {location['atmosphere']} atmosphere.")

        # Vendors (if marketplace)
        if location['vendors']:
            desc_parts.append(f"You see {len(location['vendors'])} vendors selling their wares.")

        # Crowd
        crowd_npcs = [npc for npc in location['npcs'] if not npc.get('interactable')]
        if crowd_npcs:
            desc_parts.append(f"Around {len(crowd_npcs)} people mill about the area.")

        return " ".join(desc_parts)

    # =========================================================================
    # Utility Functions
    # =========================================================================

    def _pick_random(self, value: Any) -> Any:
        """Pick random value if list, otherwise return value."""
        if isinstance(value, list):
            return self.rng.choice(value)
        return value

    def _weighted_choice(self, choices: List[Dict]) -> Dict:
        """Choose from list based on 'weight' field."""
        weights = [choice.get('weight', 1) for choice in choices]
        return self.rng.choices(choices, weights=weights)[0]

    def _resolve_ranges(self, data: Dict):
        """Resolve {min, max} ranges in dictionary (in-place)."""
        for key, value in data.items():
            if isinstance(value, dict):
                if 'min' in value and 'max' in value:
                    data[key] = self.rng.randint(value['min'], value['max'])
                else:
                    self._resolve_ranges(value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        self._resolve_ranges(item)

    def _resolve_random_choices(self, data: Dict):
        """Replace list values with random choice (in-place)."""
        for key, value in data.items():
            if isinstance(value, list):
                data[key] = self.rng.choice(value)
            elif isinstance(value, dict):
                self._resolve_random_choices(value)


# Example usage
if __name__ == "__main__":
    # Test generator
    generator = StoryGenerator(seed=42)

    print("Story Generator initialized")
    print(f"Templates path: {generator.templates_path}")
    print(f"Seed: {generator.seed}")
