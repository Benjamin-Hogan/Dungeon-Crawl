"""
Location Manager
Manages procedural location generation and persistence within playthroughs.
"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any
from .generator import StoryGenerator


class LocationManager:
    """
    Manages location persistence and procedural generation.

    - Major locations (quest-related or visited 3+ times) persist
    - Minor locations can regenerate
    - Handles location registry and validation
    """

    def __init__(self, story_generator: StoryGenerator, story_path: str, quest_manager=None):
        """
        Initialize location manager.

        Args:
            story_generator: StoryGenerator instance for procedural generation
            story_path: Path to current story (e.g., "data/stories/pirate_adventure")
            quest_manager: Optional QuestManager for story beat injection
        """
        self.generator = story_generator
        self.story_path = Path(story_path)
        self.quest_manager = quest_manager

        # Location persistence
        self.major_locations = {}  # Persist for entire playthrough
        self.minor_locations = {}  # Can regenerate after leaving
        self.location_visit_count = {}  # Track visit frequency
        self.current_location_type = None  # Where player currently is

        # Location registry (valid locations for this story)
        self.location_registry = {}
        self.load_location_registry()

    def load_location_registry(self):
        """Load location registry for current story."""
        registry_file = self.story_path / 'location_registry.yaml'

        if not registry_file.exists():
            print(f"Warning: No location registry found at {registry_file}")
            # Use empty registry (all templates allowed)
            self.location_registry = {
                'valid_location_types': [],
                'location_aliases': {},
                'fallback_template': 'generic_building',
                'reject_patterns': []
            }
            return

        with open(registry_file, 'r', encoding='utf-8') as f:
            self.location_registry = yaml.safe_load(f)

    def resolve_location_type(self, user_input: str) -> Dict:
        """
        Resolve user input to location template ID.

        Args:
            user_input: What player typed (e.g., "church", "the market", "docks")

        Returns:
            {
                'valid': True/False,
                'location_type': 'template_id' or None,
                'reason': 'rejection reason' or None,
                'suggestions': ['list', 'of', 'valid', 'types']
            }
        """
        # Normalize input
        normalized = user_input.lower().strip()

        # Remove common articles
        for article in ['the ', 'a ', 'an ']:
            if normalized.startswith(article):
                normalized = normalized[len(article):]

        # Check rejection patterns first
        reject_patterns = self.location_registry.get('reject_patterns', [])
        for pattern in reject_patterns:
            if pattern.lower() in normalized:
                return {
                    'valid': False,
                    'location_type': None,
                    'reason': f"'{pattern}' doesn't fit in this setting",
                    'suggestions': self.get_valid_location_names()
                }

        # Try alias matching
        aliases = self.location_registry.get('location_aliases', {})
        if normalized in aliases:
            location_type = aliases[normalized]
            return {
                'valid': True,
                'location_type': location_type,
                'reason': None,
                'suggestions': []
            }

        # Try exact match in valid types
        valid_types = self.location_registry.get('valid_location_types', [])
        if normalized in valid_types:
            return {
                'valid': True,
                'location_type': normalized,
                'reason': None,
                'suggestions': []
            }

        # Try fuzzy matching
        fuzzy_match = self._fuzzy_match(normalized, valid_types + list(aliases.keys()))
        if fuzzy_match and fuzzy_match['confidence'] > 0.7:
            # Resolve through aliases if needed
            matched_type = aliases.get(fuzzy_match['match'], fuzzy_match['match'])
            return {
                'valid': True,
                'location_type': matched_type,
                'reason': None,
                'suggestions': []
            }

        # No match - use fallback template
        fallback = self.location_registry.get('fallback_template', 'generic_building')
        return {
            'valid': True,
            'location_type': fallback,
            'reason': f"Using generic location for '{user_input}'",
            'suggestions': self.get_valid_location_names()
        }

    def _fuzzy_match(self, input_str: str, candidates: List[str]) -> Optional[Dict]:
        """
        Fuzzy match input against candidates.

        Args:
            input_str: User input
            candidates: List of valid strings

        Returns:
            {'match': str, 'confidence': float} or None
        """
        best_match = None
        best_score = 0

        for candidate in candidates:
            # Simple substring matching + edit distance heuristic
            if input_str in candidate or candidate in input_str:
                # Substring match
                score = len(input_str) / max(len(candidate), len(input_str))
                if score > best_score:
                    best_score = score
                    best_match = candidate
            else:
                # Check for common letters (rough edit distance)
                common = sum(1 for c in input_str if c in candidate)
                score = common / max(len(input_str), len(candidate))
                if score > best_score and score > 0.5:
                    best_score = score
                    best_match = candidate

        if best_match:
            return {'match': best_match, 'confidence': best_score}
        return None

    def get_valid_location_names(self) -> List[str]:
        """Get list of valid location names for player hints."""
        aliases = self.location_registry.get('location_aliases', {})

        # Return common aliases (not template IDs)
        common_names = [
            'market', 'tavern', 'church', 'docks', 'home',
            'beach', 'temple', 'fort', 'shipyard'
        ]

        # Filter to only those in registry
        valid = [name for name in common_names if name in aliases]

        return valid if valid else list(aliases.keys())[:8]

    def get_or_generate_location(
        self,
        location_type: str,
        context: Optional[Dict] = None,
        is_major: bool = None
    ) -> Dict:
        """
        Get existing location or generate new one.

        Args:
            location_type: Template ID (e.g., 'coastal_market', 'temple')
            context: Optional context (quest flags, time of day, etc.)
            is_major: Force classification (None = auto-detect)

        Returns:
            Generated location data
        """
        context = context or {}

        # Track visit
        self.location_visit_count[location_type] = \
            self.location_visit_count.get(location_type, 0) + 1

        # Check if already generated
        if location_type in self.major_locations:
            self.current_location_type = location_type
            return self.major_locations[location_type]

        if location_type in self.minor_locations:
            visit_count = self.location_visit_count[location_type]

            # Promote to major if visited 3+ times
            if visit_count >= 3:
                print(f"[LOCATION] Promoting {location_type} to major (visited {visit_count} times)")
                self.major_locations[location_type] = self.minor_locations[location_type]
                del self.minor_locations[location_type]
                self.current_location_type = location_type
                return self.major_locations[location_type]
            else:
                self.current_location_type = location_type
                return self.minor_locations[location_type]

        # Check for quest injection
        quest_to_inject = None
        if self.quest_manager:
            quest_to_inject = self.quest_manager.get_quest_for_location(location_type, context)
            if quest_to_inject:
                print(f"[QUEST] Injecting quest '{quest_to_inject.get('title', 'Unknown')}' into {location_type}")
                context['injected_quest'] = quest_to_inject

        # Generate new location
        print(f"[LOCATION] Generating new location: {location_type}")
        location = self.generator.generate_location(location_type, context)

        # Classify as major or minor
        if is_major is not None:
            # Explicit classification
            is_major_location = is_major
        else:
            # Auto-detect: quest-related or important location types
            is_major_location = self._is_quest_location(location_type, context)

        # Store appropriately
        if is_major_location:
            self.major_locations[location_type] = location
            print(f"[LOCATION] Stored as major location")
        else:
            self.minor_locations[location_type] = location
            print(f"[LOCATION] Stored as minor location")

        self.current_location_type = location_type
        return location

    def _is_quest_location(self, location_type: str, context: Dict) -> bool:
        """
        Determine if location is quest-related (should be major).

        Args:
            location_type: Template ID
            context: Context with quest flags

        Returns:
            True if quest-related
        """
        # Check context for quest flags
        quest_flags = context.get('quest_flags', [])
        if quest_flags:
            return True  # Any quest involvement = major

        # Check if location type is inherently important
        important_types = {
            'governors_mansion',
            'naval_fort',
            'smugglers_den',
            'abandoned_ruins',
            'temple'
        }

        return location_type in important_types

    def clear_minor_locations(self):
        """Clear minor locations (when leaving area/ending session)."""
        cleared = len(self.minor_locations)
        self.minor_locations.clear()
        print(f"[LOCATION] Cleared {cleared} minor locations")

    def reset(self):
        """Reset all locations (for new playthrough)."""
        self.major_locations.clear()
        self.minor_locations.clear()
        self.location_visit_count.clear()
        self.current_location_type = None
        print("[LOCATION] All locations reset")

    def get_current_location(self) -> Optional[Dict]:
        """Get currently active location."""
        if not self.current_location_type:
            return None

        # Check major locations first
        if self.current_location_type in self.major_locations:
            return self.major_locations[self.current_location_type]

        # Check minor locations
        if self.current_location_type in self.minor_locations:
            return self.minor_locations[self.current_location_type]

        return None

    def get_statistics(self) -> Dict:
        """Get location manager statistics for debugging."""
        return {
            'major_locations_count': len(self.major_locations),
            'minor_locations_count': len(self.minor_locations),
            'total_visits': sum(self.location_visit_count.values()),
            'current_location': self.current_location_type,
            'visit_counts': dict(self.location_visit_count)
        }


# Example usage
if __name__ == "__main__":
    from engine import StoryGenerator

    generator = StoryGenerator(seed=42)
    manager = LocationManager(generator, "data/stories/pirate_adventure")

    print("Location Manager Test\n")

    # Test location resolution
    tests = [
        "market",
        "the church",
        "docks",
        "spaceship",  # Should reject
        "tavern"
    ]

    for test_input in tests:
        result = manager.resolve_location_type(test_input)
        print(f"Input: '{test_input}'")
        print(f"  Valid: {result['valid']}")
        if result['valid']:
            print(f"  Type: {result['location_type']}")
        else:
            print(f"  Reason: {result['reason']}")
            print(f"  Suggestions: {', '.join(result['suggestions'])}")
        print()
