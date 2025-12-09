"""
Character Manager
Handles character creation, stats, inventory, and character data management.
"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional
from .rpg_mechanics import RPGEngine


class CharacterManager:
    """Manages character creation, stats, and inventory."""

    def __init__(self, data_path: str = "data/characters"):
        """
        Initialize the character manager.

        Args:
            data_path: Path to directory containing character template YAML files
        """
        self.data_path = Path(data_path)
        self.rpg_engine = RPGEngine()

        # Load character templates
        self.races = self._load_yaml_data('races.yaml')
        self.classes = self._load_yaml_data('classes.yaml')
        self.backgrounds = self._load_yaml_data('backgrounds.yaml')

    def _load_yaml_data(self, filename: str) -> Dict:
        """Load YAML data file."""
        file_path = self.data_path / filename

        if not file_path.exists():
            print(f"Warning: {filename} not found, returning empty dict")
            return {}

        with open(file_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}

    def create_character(
        self,
        name: str,
        race: str,
        char_class: str,
        background: str,
        stat_array: Optional[List[int]] = None
    ) -> Dict:
        """
        Create a new character.

        Args:
            name: Character name
            race: Race ID (e.g., 'human', 'half_orc')
            char_class: Class ID (e.g., 'swashbuckler', 'fighter')
            background: Background ID (e.g., 'pirate', 'soldier')
            stat_array: Optional pre-rolled stats [STR, DEX, CON, INT, WIS, CHA]

        Returns:
            Complete character data dictionary
        """
        # Get race, class, and background data
        race_data = self.races.get('races', {}).get(race, {})
        class_data = self.classes.get('classes', {}).get(char_class, {})
        background_data = self.backgrounds.get('backgrounds', {}).get(background, {})

        if not race_data:
            raise ValueError(f"Unknown race: {race}")
        if not class_data:
            raise ValueError(f"Unknown class: {char_class}")
        if not background_data:
            raise ValueError(f"Unknown background: {background}")

        # Generate or use provided stats
        if stat_array:
            base_stats = {
                'strength': stat_array[0],
                'dexterity': stat_array[1],
                'constitution': stat_array[2],
                'intelligence': stat_array[3],
                'wisdom': stat_array[4],
                'charisma': stat_array[5]
            }
        else:
            base_stats = self.generate_stats()

        # Apply racial bonuses
        final_stats = self._apply_stat_bonuses(base_stats, race_data.get('stat_bonuses', {}))

        # Calculate HP
        hp = self._calculate_starting_hp(final_stats['constitution'], class_data)

        # Build skill list with proficiencies
        skills = self._calculate_skills(final_stats, class_data, background_data)

        # Get starting equipment
        inventory = self._get_starting_equipment(class_data, background_data)

        # Extract story tags for matching
        story_tags = self._extract_story_tags(race, char_class, background_data)

        # Build complete character
        character = {
            'name': name,
            'race': race,
            'class': char_class,
            'background': background,
            'level': 1,

            'stats': final_stats,

            'combat': {
                'hp': hp,
                'max_hp': hp,
                'ac': 10 + self.rpg_engine.calculate_modifier(final_stats['dexterity']),
                'initiative_bonus': self.rpg_engine.calculate_modifier(final_stats['dexterity']),
                'attack_bonus': self.rpg_engine.calculate_modifier(
                    max(final_stats['strength'], final_stats['dexterity'])
                )
            },

            'skills': skills,

            'inventory': inventory,

            'currency': {
                'gold': 50  # Starting gold
            },

            'story_flags': {},

            'story_tags': story_tags,

            'abilities': race_data.get('abilities', []) + class_data.get('class_features', [])
        }

        return character

    def generate_stats(self, method: str = "standard_array") -> Dict[str, int]:
        """
        Generate ability scores.

        Args:
            method: 'standard_array', '4d6_drop_lowest', or 'point_buy'

        Returns:
            Dictionary of base stats
        """
        if method == "standard_array":
            # Standard D&D array: 15, 14, 13, 12, 10, 8
            return {
                'strength': 15,
                'dexterity': 14,
                'constitution': 13,
                'intelligence': 12,
                'wisdom': 10,
                'charisma': 8
            }

        elif method == "4d6_drop_lowest":
            # Roll 4d6, drop lowest, do this 6 times
            stats = []
            for _ in range(6):
                rolls = [self.rpg_engine.roll_dice("1d6")['total'] for _ in range(4)]
                rolls.sort()
                stats.append(sum(rolls[1:]))  # Drop lowest

            return {
                'strength': stats[0],
                'dexterity': stats[1],
                'constitution': stats[2],
                'intelligence': stats[3],
                'wisdom': stats[4],
                'charisma': stats[5]
            }

        else:
            # Default to standard array
            return self.generate_stats("standard_array")

    def _apply_stat_bonuses(self, base_stats: Dict[str, int], bonuses: Dict) -> Dict[str, int]:
        """Apply racial stat bonuses."""
        final_stats = base_stats.copy()

        # Special case: all stats bonus
        if 'all_stats' in bonuses:
            for stat in final_stats:
                final_stats[stat] += bonuses['all_stats']

        # Individual stat bonuses
        for stat, bonus in bonuses.items():
            if stat != 'all_stats' and stat in final_stats:
                final_stats[stat] += bonus

        return final_stats

    def _calculate_starting_hp(self, constitution: int, class_data: Dict) -> int:
        """Calculate starting hit points."""
        con_modifier = self.rpg_engine.calculate_modifier(constitution)
        base_hp = class_data.get('starting_hp', 8)

        return base_hp + con_modifier

    def _calculate_skills(
        self,
        stats: Dict[str, int],
        class_data: Dict,
        background_data: Dict
    ) -> Dict[str, int]:
        """Calculate skill bonuses including proficiencies."""
        proficiency_bonus = 2  # Level 1 proficiency

        # Get proficient skills
        class_proficiencies = class_data.get('skill_proficiencies', [])
        background_proficiencies = background_data.get('skill_proficiencies', [])
        all_proficiencies = set(class_proficiencies + background_proficiencies)

        # Skill to ability mapping
        skill_abilities = {
            'athletics': 'strength',
            'acrobatics': 'dexterity',
            'sleight_of_hand': 'dexterity',
            'stealth': 'dexterity',
            'arcana': 'intelligence',
            'history': 'intelligence',
            'investigation': 'intelligence',
            'nature': 'intelligence',
            'religion': 'intelligence',
            'technology': 'intelligence',
            'hacking': 'intelligence',
            'animal_handling': 'wisdom',
            'insight': 'wisdom',
            'medicine': 'wisdom',
            'perception': 'wisdom',
            'survival': 'wisdom',
            'deception': 'charisma',
            'intimidation': 'charisma',
            'performance': 'charisma',
            'persuasion': 'charisma'
        }

        skills = {}
        for skill, ability in skill_abilities.items():
            ability_modifier = self.rpg_engine.calculate_modifier(stats[ability])

            if skill in all_proficiencies:
                skills[skill] = ability_modifier + proficiency_bonus
            else:
                skills[skill] = ability_modifier

        return skills

    def _get_starting_equipment(self, class_data: Dict, background_data: Dict) -> List[Dict]:
        """Get starting equipment from class and background."""
        equipment = []

        # Add class starting equipment
        class_equipment = class_data.get('starting_equipment', [])
        for item_id in class_equipment:
            equipment.append({
                'item': item_id,
                'equipped': True if 'weapon' in item_id or 'armor' in item_id else False
            })

        # Add background equipment
        background_equipment = background_data.get('starting_equipment', [])
        for item_id in background_equipment:
            equipment.append({
                'item': item_id,
                'equipped': False
            })

        return equipment

    def _extract_story_tags(self, race: str, char_class: str, background_data: Dict) -> List[str]:
        """Extract story matching tags."""
        tags = [race, char_class]
        tags.extend(background_data.get('story_tags', []))
        return tags

    def calculate_modifiers(self, character: Dict) -> Dict[str, int]:
        """
        Calculate ability modifiers for a character.

        Args:
            character: Character data

        Returns:
            Dictionary of stat modifiers
        """
        modifiers = {}
        for stat, value in character['stats'].items():
            modifiers[stat] = self.rpg_engine.calculate_modifier(value)

        return modifiers

    def equip_item(self, character: Dict, item_id: str) -> bool:
        """
        Equip an item from inventory.

        Args:
            character: Character data
            item_id: ID of item to equip

        Returns:
            True if successful
        """
        inventory = character.get('inventory', [])

        for item in inventory:
            if item.get('item') == item_id:
                item['equipped'] = True
                return True

        return False

    def unequip_item(self, character: Dict, item_id: str) -> bool:
        """Unequip an item."""
        inventory = character.get('inventory', [])

        for item in inventory:
            if item.get('item') == item_id:
                item['equipped'] = False
                return True

        return False

    def add_item(self, character: Dict, item_id: str, quantity: int = 1) -> None:
        """Add an item to inventory."""
        inventory = character.get('inventory', [])

        # Check if item already exists
        for item in inventory:
            if item.get('item') == item_id:
                current_qty = item.get('quantity', 1)
                item['quantity'] = current_qty + quantity
                return

        # Add new item
        inventory.append({
            'item': item_id,
            'quantity': quantity,
            'equipped': False
        })

    def remove_item(self, character: Dict, item_id: str, quantity: int = 1) -> bool:
        """Remove an item from inventory."""
        inventory = character.get('inventory', [])

        for item in inventory:
            if item.get('item') == item_id:
                current_qty = item.get('quantity', 1)

                if current_qty > quantity:
                    item['quantity'] = current_qty - quantity
                else:
                    inventory.remove(item)

                return True

        return False


# Example usage
if __name__ == "__main__":
    manager = CharacterManager()
    print("Character Manager initialized")
    print(f"Data path: {manager.data_path}")
