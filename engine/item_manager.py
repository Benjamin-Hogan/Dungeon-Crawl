"""
Item Manager
Handles item data, inventory operations, and equipment effects.
"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional


class ItemManager:
    """Manages items, equipment, and their effects."""

    def __init__(self, data_path: str = "data/items"):
        """
        Initialize the item manager.

        Args:
            data_path: Path to directory containing item YAML files
        """
        self.data_path = Path(data_path)

        # Load item databases
        self.weapons = self._load_yaml_data('weapons.yaml')
        self.armor = self._load_yaml_data('armor.yaml')
        self.consumables = self._load_yaml_data('consumables.yaml')

        # Combined item database
        self.all_items = {}
        self._build_item_database()

    def _load_yaml_data(self, filename: str) -> Dict:
        """Load YAML data file."""
        file_path = self.data_path / filename

        if not file_path.exists():
            print(f"Warning: {filename} not found, returning empty dict")
            return {}

        with open(file_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}

    def _build_item_database(self) -> None:
        """Build combined item database from all sources."""
        # Add weapons
        for item_id, data in self.weapons.get('weapons', {}).items():
            self.all_items[item_id] = {**data, 'type': 'weapon'}

        # Add armor
        for item_id, data in self.armor.get('armor', {}).items():
            self.all_items[item_id] = {**data, 'type': 'armor'}

        # Add consumables
        for item_id, data in self.consumables.get('consumables', {}).items():
            self.all_items[item_id] = {**data, 'type': 'consumable'}

    def get_item(self, item_id: str) -> Optional[Dict]:
        """
        Get item data by ID.

        Args:
            item_id: Item identifier

        Returns:
            Item data dictionary or None
        """
        return self.all_items.get(item_id)

    def get_item_description(self, item_id: str) -> str:
        """Get formatted item description."""
        item = self.get_item(item_id)

        if not item:
            return f"Unknown item: {item_id}"

        desc = f"**{item.get('name', item_id)}**\n"
        desc += f"Type: {item.get('type', 'unknown').title()}\n"

        if item.get('description'):
            desc += f"{item['description']}\n"

        # Weapon stats
        if item.get('damage'):
            desc += f"Damage: {item['damage']}\n"

        # Armor stats
        if item.get('ac_bonus'):
            desc += f"AC Bonus: +{item['ac_bonus']}\n"

        # Properties
        if item.get('properties'):
            desc += f"Properties: {', '.join(item['properties'])}\n"

        # Value
        if item.get('value'):
            desc += f"Value: {item['value']} gold\n"

        return desc

    def calculate_equipment_bonuses(self, character: Dict) -> Dict:
        """
        Calculate total bonuses from equipped items.

        Args:
            character: Character data

        Returns:
            Dictionary of bonuses (AC, attack, damage, etc.)
        """
        bonuses = {
            'ac': 0,
            'attack': 0,
            'damage_bonus': 0,
            'special_properties': []
        }

        inventory = character.get('inventory', [])

        for inv_item in inventory:
            if not inv_item.get('equipped', False):
                continue

            item_id = inv_item.get('item')
            item_data = self.get_item(item_id)

            if not item_data:
                continue

            # AC bonuses
            if item_data.get('ac_bonus'):
                bonuses['ac'] += item_data['ac_bonus']

            # Attack bonuses
            if item_data.get('attack_bonus'):
                bonuses['attack'] += item_data['attack_bonus']

            # Special properties
            if item_data.get('properties'):
                bonuses['special_properties'].extend(item_data['properties'])

        return bonuses

    def use_consumable(self, character: Dict, item_id: str, rpg_engine) -> Dict:
        """
        Use a consumable item.

        Args:
            character: Character data
            item_id: ID of consumable to use
            rpg_engine: RPGEngine instance for rolling effects

        Returns:
            Result of using the item
        """
        item = self.get_item(item_id)

        if not item or item['type'] != 'consumable':
            return {
                'success': False,
                'message': f"Cannot use {item_id} as consumable"
            }

        # Check if character has the item
        inventory = character.get('inventory', [])
        has_item = False
        for inv_item in inventory:
            if inv_item.get('item') == item_id:
                has_item = True
                # Reduce quantity
                quantity = inv_item.get('quantity', 1)
                if quantity > 1:
                    inv_item['quantity'] = quantity - 1
                else:
                    inventory.remove(inv_item)
                break

        if not has_item:
            return {
                'success': False,
                'message': f"You don't have {item.get('name', item_id)}"
            }

        # Apply effect
        effect = item.get('effect')

        if effect.startswith('restore_'):
            # Healing effect (e.g., "restore_2d4_hp")
            dice_notation = effect.replace('restore_', '').replace('_hp', '')
            heal_roll = rpg_engine.roll_dice(dice_notation)
            healing = heal_roll['total']

            current_hp = character['combat']['hp']
            max_hp = character['combat']['max_hp']
            new_hp = min(max_hp, current_hp + healing)

            character['combat']['hp'] = new_hp

            return {
                'success': True,
                'message': f"Restored {healing} HP!",
                'healing': healing,
                'new_hp': new_hp
            }

        elif effect.startswith('buff_'):
            # Temporary buff effect
            return {
                'success': True,
                'message': f"Used {item.get('name', item_id)}!",
                'effect': effect
            }

        else:
            return {
                'success': True,
                'message': f"Used {item.get('name', item_id)}!",
                'effect': effect
            }

    def get_equipped_weapon(self, character: Dict) -> Optional[Dict]:
        """
        Get the currently equipped weapon.

        Args:
            character: Character data

        Returns:
            Weapon data or None
        """
        inventory = character.get('inventory', [])

        for inv_item in inventory:
            if inv_item.get('equipped', False):
                item_id = inv_item.get('item')
                item = self.get_item(item_id)

                if item and item['type'] == 'weapon':
                    return item

        return None

    def get_weapon_damage(self, character: Dict) -> str:
        """
        Get damage dice for equipped weapon.

        Args:
            character: Character data

        Returns:
            Damage notation (e.g., "1d8+3")
        """
        weapon = self.get_equipped_weapon(character)

        if not weapon:
            return "1d4"  # Unarmed strike

        damage = weapon.get('damage', '1d6')

        # Add STR or DEX modifier
        stats = character.get('stats', {})
        str_mod = (stats.get('strength', 10) - 10) // 2
        dex_mod = (stats.get('dexterity', 10) - 10) // 2

        # Use higher of STR or DEX (finesse weapons)
        if 'finesse' in weapon.get('properties', []):
            modifier = max(str_mod, dex_mod)
        else:
            modifier = str_mod

        if modifier > 0:
            damage += f"+{modifier}"
        elif modifier < 0:
            damage += str(modifier)

        return damage

    def list_items_by_type(self, item_type: str) -> List[Dict]:
        """
        List all items of a specific type.

        Args:
            item_type: 'weapon', 'armor', or 'consumable'

        Returns:
            List of item data
        """
        items = []

        for item_id, item_data in self.all_items.items():
            if item_data['type'] == item_type:
                items.append({
                    'id': item_id,
                    **item_data
                })

        return items


# Example usage
if __name__ == "__main__":
    manager = ItemManager()
    print("Item Manager initialized")
    print(f"Total items loaded: {len(manager.all_items)}")
