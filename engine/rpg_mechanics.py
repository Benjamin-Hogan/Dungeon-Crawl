"""
RPG Mechanics Engine
Handles dice rolling, skill checks, combat, and core RPG calculations.
"""

import random
import re
from typing import Dict, List, Optional, Tuple


class RPGEngine:
    """Core RPG mechanics engine for dice, combat, and skill checks."""

    def __init__(self):
        """Initialize the RPG engine."""
        self.last_roll = None

    def roll_dice(self, notation: str) -> Dict:
        """
        Roll dice using standard notation (e.g., "1d20", "2d6+3", "1d8-1").

        Args:
            notation: Dice notation string (XdY+Z format)

        Returns:
            Dictionary with roll results:
            {
                'notation': str,
                'rolls': List[int],
                'modifier': int,
                'total': int,
                'natural_20': bool,
                'natural_1': bool
            }
        """
        # Parse dice notation: XdY+Z or XdY-Z or XdY
        pattern = r'(\d+)d(\d+)([+-]\d+)?'
        match = re.match(pattern, notation.strip().lower())

        if not match:
            raise ValueError(f"Invalid dice notation: {notation}")

        num_dice = int(match.group(1))
        die_size = int(match.group(2))
        modifier = int(match.group(3)) if match.group(3) else 0

        # Roll the dice
        rolls = [random.randint(1, die_size) for _ in range(num_dice)]
        total = sum(rolls) + modifier

        result = {
            'notation': notation,
            'rolls': rolls,
            'modifier': modifier,
            'total': total,
            'natural_20': die_size == 20 and 20 in rolls,
            'natural_1': die_size == 20 and 1 in rolls,
            'details': f"{'+'.join(map(str, rolls))}{'+' if modifier >= 0 else ''}{modifier if modifier != 0 else ''}"
        }

        self.last_roll = result
        return result

    def calculate_modifier(self, stat_value: int) -> int:
        """
        Calculate D&D-style ability modifier from stat value.

        Args:
            stat_value: Ability score (typically 1-20)

        Returns:
            Modifier (e.g., 16 STR = +3)
        """
        return (stat_value - 10) // 2

    def skill_check(
        self,
        character: Dict,
        skill: str,
        dc: int,
        advantage: bool = False,
        disadvantage: bool = False
    ) -> Dict:
        """
        Perform a skill check.

        Args:
            character: Character data dictionary
            skill: Skill name to check
            dc: Difficulty Class to beat
            advantage: Roll twice, take higher
            disadvantage: Roll twice, take lower

        Returns:
            Dictionary with check results:
            {
                'skill': str,
                'dc': int,
                'roll': int,
                'modifier': int,
                'total': int,
                'success': bool,
                'critical_success': bool,
                'critical_failure': bool
            }
        """
        # Get skill modifier from character
        skill_modifier = character.get('skills', {}).get(skill, 0)

        # Roll d20 (with advantage/disadvantage)
        if advantage and not disadvantage:
            roll1 = self.roll_dice("1d20")['total']
            roll2 = self.roll_dice("1d20")['total']
            roll = max(roll1, roll2)
        elif disadvantage and not advantage:
            roll1 = self.roll_dice("1d20")['total']
            roll2 = self.roll_dice("1d20")['total']
            roll = min(roll1, roll2)
        else:
            roll = self.roll_dice("1d20")['total']

        total = roll + skill_modifier

        result = {
            'skill': skill,
            'dc': dc,
            'roll': roll,
            'modifier': skill_modifier,
            'total': total,
            'success': total >= dc,
            'critical_success': roll == 20,
            'critical_failure': roll == 1,
            'advantage': advantage,
            'disadvantage': disadvantage
        }

        return result

    def combat_round(
        self,
        attacker: Dict,
        defender: Dict,
        weapon_damage: str = "1d6"
    ) -> Dict:
        """
        Execute a single combat round (attack roll and damage).

        Args:
            attacker: Attacking character/enemy data
            defender: Defending character/enemy data
            weapon_damage: Damage dice notation

        Returns:
            Dictionary with combat results
        """
        # Attack roll
        attack_bonus = attacker.get('combat', {}).get('attack_bonus', 0)
        attack_roll = self.roll_dice("1d20")
        attack_total = attack_roll['total'] + attack_bonus

        # Check if hit
        defender_ac = defender.get('combat', {}).get('ac', 10)
        hit = attack_total >= defender_ac
        critical_hit = attack_roll['natural_20']
        critical_miss = attack_roll['natural_1']

        damage = 0
        if hit:
            # Roll damage (double on crit)
            if critical_hit:
                damage_roll1 = self.roll_dice(weapon_damage)
                damage_roll2 = self.roll_dice(weapon_damage)
                damage = damage_roll1['total'] + damage_roll2['total']
            else:
                damage_roll = self.roll_dice(weapon_damage)
                damage = damage_roll['total']

        return {
            'attacker': attacker.get('name', 'Attacker'),
            'defender': defender.get('name', 'Defender'),
            'attack_roll': attack_roll['total'],
            'attack_bonus': attack_bonus,
            'attack_total': attack_total,
            'defender_ac': defender_ac,
            'hit': hit,
            'critical_hit': critical_hit,
            'critical_miss': critical_miss,
            'damage': damage
        }

    def apply_damage(self, character: Dict, damage: int) -> Dict:
        """
        Apply damage to a character.

        Args:
            character: Character data dictionary
            damage: Amount of damage to apply

        Returns:
            Updated character combat stats
        """
        current_hp = character.get('combat', {}).get('hp', 0)
        max_hp = character.get('combat', {}).get('max_hp', 0)

        new_hp = max(0, current_hp - damage)

        character['combat']['hp'] = new_hp

        return {
            'damage_taken': damage,
            'previous_hp': current_hp,
            'current_hp': new_hp,
            'max_hp': max_hp,
            'is_alive': new_hp > 0,
            'is_unconscious': new_hp == 0
        }

    def apply_healing(self, character: Dict, healing: int) -> Dict:
        """
        Apply healing to a character.

        Args:
            character: Character data dictionary
            healing: Amount of HP to restore

        Returns:
            Updated character combat stats
        """
        current_hp = character.get('combat', {}).get('hp', 0)
        max_hp = character.get('combat', {}).get('max_hp', 0)

        new_hp = min(max_hp, current_hp + healing)
        actual_healing = new_hp - current_hp

        character['combat']['hp'] = new_hp

        return {
            'healing_attempted': healing,
            'healing_actual': actual_healing,
            'previous_hp': current_hp,
            'current_hp': new_hp,
            'max_hp': max_hp
        }

    def roll_initiative(self, character: Dict) -> int:
        """
        Roll initiative for combat order.

        Args:
            character: Character data dictionary

        Returns:
            Initiative total
        """
        initiative_bonus = character.get('combat', {}).get('initiative_bonus', 0)
        roll = self.roll_dice("1d20")
        return roll['total'] + initiative_bonus


# Example usage
if __name__ == "__main__":
    engine = RPGEngine()

    # Test dice rolling
    print("Testing dice rolls:")
    print(engine.roll_dice("1d20"))
    print(engine.roll_dice("2d6+3"))
    print(engine.roll_dice("1d8-1"))

    # Test modifier calculation
    print("\nTesting stat modifiers:")
    for stat in [8, 10, 12, 14, 16, 18, 20]:
        print(f"Stat {stat} = {engine.calculate_modifier(stat):+d}")
