"""
Quality assignment logic for character attributes, skills, resources, and states
"""

import random
from typing import Dict, List, Tuple, Any
from ..utils.randomization import (
    random_in_range, gaussian_in_range, apply_variation, random_float
)


class QualityGenerator:
    """Generate character qualities (attributes, skills, resources, states)"""

    def __init__(self, archetype_template: Dict, genre_data: Dict, theme_data: List[Dict]):
        """
        Initialize quality generator
        Args:
            archetype_template: Archetype template data
            genre_data: Genre data
            theme_data: List of theme data dictionaries
        """
        self.archetype = archetype_template
        self.genre = genre_data
        self.themes = theme_data

    def generate_attributes(self) -> Dict[str, Dict[str, Any]]:
        """Generate core attributes"""
        attributes = {}

        # Get base attributes from archetype
        archetype_attrs = self.archetype.get('attributes', {})

        for attr_name, value_range in archetype_attrs.items():
            min_val, max_val = value_range

            # Apply theme modifiers
            for theme in self.themes:
                theme_mods = theme.get('data', {}).get('attribute_modifiers', {})
                if attr_name in theme_mods:
                    mod_range = theme_mods[attr_name]
                    modifier = random.randint(mod_range[0], mod_range[1])
                    min_val = max(0, min_val + modifier)
                    max_val = min(100, max_val + modifier)

            # Generate value with gaussian distribution
            value = gaussian_in_range(min_val, max_val)

            # Determine category
            category = self._categorize_attribute(attr_name)

            attributes[attr_name] = {
                'value': value,
                'min': 0,
                'max': 100,
                'category': category
            }

        # Add genre-typical attributes if not present
        typical_attrs = self.genre.get('typical_attributes', [])
        for attr_name in typical_attrs:
            if attr_name not in attributes:
                # Generate moderate value for missing attributes
                value = gaussian_in_range(40, 60)
                category = self._categorize_attribute(attr_name)
                attributes[attr_name] = {
                    'value': value,
                    'min': 0,
                    'max': 100,
                    'category': category
                }

        return attributes

    def generate_skills(self) -> Dict[str, Dict[str, Any]]:
        """Generate skills"""
        skills = {}

        # Get base skills from archetype
        archetype_skills = self.archetype.get('skills', {})

        for skill_name, value_range in archetype_skills.items():
            min_val, max_val = value_range

            # Generate value
            value = gaussian_in_range(min_val, max_val)

            # Generate experience based on value
            experience = int(value * random.uniform(0.8, 1.5))

            # Optionally add specialty
            specialty = None
            if value >= 75 and random.random() < 0.4:
                specialty = self._generate_specialty(skill_name)

            skills[skill_name] = {
                'value': value,
                'experience': experience,
                'specialty': specialty
            }

        return skills

    def generate_resources(self) -> Dict[str, Dict[str, Any]]:
        """Generate resources"""
        resources = {}

        # Get common resources from genre
        common_resources = self.genre.get('common_resources', ['health', 'stamina', 'mana'])

        for resource_name in common_resources:
            maximum = 100

            # Adjust maximum based on related attributes
            if resource_name == 'health':
                # Scale with constitution/toughness if available
                maximum = self._scale_resource_max('constitution', 'toughness', 'fortitude')
            elif resource_name == 'mana' or resource_name == 'power':
                # Scale with intelligence/wisdom
                maximum = self._scale_resource_max('intelligence', 'wisdom', 'knowledge')
            elif resource_name == 'stamina':
                # Scale with constitution/endurance
                maximum = self._scale_resource_max('constitution', 'endurance', 'body')

            # Start at full or partial
            current = maximum if random.random() < 0.7 else random.randint(int(maximum * 0.5), maximum)

            # Determine regeneration
            regen = self._calculate_regeneration(resource_name)

            resources[resource_name] = {
                'current': current,
                'maximum': maximum,
                'regeneration_rate': regen
            }

        return resources

    def generate_states(self) -> Dict[str, Dict[str, Any]]:
        """Generate initial character states"""
        states = {}

        # Add theme-based states
        for theme in self.themes:
            theme_name = theme.get('name', '')

            if theme_name == 'madness':
                states['unstable'] = {
                    'active': True,
                    'intensity': random.randint(40, 70),
                    'duration': -1,
                    'tags': ['mental', 'condition']
                }
            elif theme_name == 'corruption':
                states['corrupted'] = {
                    'active': True,
                    'intensity': random.randint(30, 60),
                    'duration': -1,
                    'tags': ['spiritual', 'condition']
                }
            elif theme_name == 'survival':
                states['desperate'] = {
                    'active': True,
                    'intensity': random.randint(50, 80),
                    'duration': -1,
                    'tags': ['emotional', 'temporary']
                }

        return states

    def _categorize_attribute(self, attr_name: str) -> str:
        """Categorize an attribute"""
        physical = ['strength', 'dexterity', 'constitution', 'toughness', 'body', 'reflex']
        mental = ['intelligence', 'wisdom', 'perception', 'knowledge', 'willpower', 'technical']
        social = ['charisma', 'empathy', 'cool', 'streetwise']
        supernatural = ['sanity', 'power', 'mana', 'essence']

        attr_lower = attr_name.lower()

        if any(p in attr_lower for p in physical):
            return 'physical'
        elif any(m in attr_lower for m in mental):
            return 'mental'
        elif any(s in attr_lower for s in social):
            return 'social'
        elif any(sup in attr_lower for sup in supernatural):
            return 'supernatural'
        else:
            return 'custom'

    def _generate_specialty(self, skill_name: str) -> str:
        """Generate a specialty for a skill"""
        specialties = {
            'combat': ['swords', 'axes', 'unarmed', 'defensive fighting'],
            'magic': ['evocation', 'illusion', 'necromancy', 'healing'],
            'stealth': ['urban', 'wilderness', 'crowds', 'shadows'],
            'investigation': ['forensics', 'interrogation', 'research', 'surveillance'],
            'hacking': ['intrusion', 'data theft', 'ICE breaking', 'surveillance'],
            'shooting': ['pistols', 'rifles', 'quickdraw', 'precision'],
            'persuasion': ['diplomacy', 'intimidation', 'seduction', 'negotiation']
        }

        for key, specs in specialties.items():
            if key in skill_name.lower():
                return random.choice(specs)

        return None

    def _scale_resource_max(self, *attr_names) -> int:
        """Scale resource maximum based on attributes"""
        # This is a placeholder - would need access to generated attributes
        # For now, return base value with variation
        return apply_variation(100, 0.2)

    def _calculate_regeneration(self, resource_name: str) -> int:
        """Calculate resource regeneration rate"""
        base_regen = {
            'health': 1,
            'stamina': 5,
            'mana': 3,
            'power': 2,
            'sanity': 0,
            'energy': 4,
            'essence': 1
        }

        return base_regen.get(resource_name, 0)


def generate_qualities(archetype_template: Dict, genre_data: Dict,
                      theme_data: List[Dict]) -> Dict[str, Any]:
    """
    Generate all qualities for a character
    Args:
        archetype_template: Archetype template
        genre_data: Genre data
        theme_data: List of theme dictionaries
    Returns:
        Dictionary with attributes, skills, resources, and states
    """
    generator = QualityGenerator(archetype_template, genre_data, theme_data)

    return {
        'core_attributes': generator.generate_attributes(),
        'skills': generator.generate_skills(),
        'resources': generator.generate_resources(),
        'states': generator.generate_states()
    }
