"""
Quest Manager - Story Beat Injection and Consequence System
Handles dynamic quest appearance in procedural locations
Tracks deadlines, consequences, and multiverse interventions
"""

import yaml
import random
from pathlib import Path
from typing import Dict, List, Optional


class QuestManager:
    """
    Manages story beats, quest injection, and consequences.

    Features:
    - Injects quests into procedurally generated locations
    - Tracks active quests and deadlines
    - Applies consequences for player inaction
    - Rolls for multiverse intervention when quests fail
    - Manages quest chains and progression
    """

    def __init__(self, story_path: str):
        """
        Initialize quest manager with story beats.

        Args:
            story_path: Path to story directory (e.g., "data/stories/pirate_adventure")
        """
        self.story_path = Path(story_path)
        self.story_beats = None
        self.active_quests = []  # Quests currently available to player
        self.completed_quests = []  # Player finished these
        self.failed_quests = []  # Player ignored these past deadline
        self.triggered_encounters = []  # Random encounters already shown
        self.current_day = 0  # In-game time tracking
        self.world_flags = set()  # Story flags (wizard_dead, plague_outbreak, etc.)

        self.load_story_beats()

    def load_story_beats(self):
        """Load story beats from YAML file."""
        beats_file = self.story_path / "story_beats.yaml"

        if not beats_file.exists():
            raise FileNotFoundError(f"Story beats not found: {beats_file}")

        with open(beats_file, 'r', encoding='utf-8') as f:
            self.story_beats = yaml.safe_load(f)

    def get_quest_for_location(self, location_type: str, context: Dict) -> Optional[Dict]:
        """
        Check if any quests should appear in this location.

        Args:
            location_type: Type of location being generated (e.g., "temple", "pirate_tavern")
            context: Current game context (flags, day, etc.)

        Returns:
            Quest data if one should appear, None otherwise
        """
        # Check critical quests first (highest priority)
        quest = self._check_quest_category('critical_quests', location_type, context)
        if quest:
            return quest

        # Then high priority
        quest = self._check_quest_category('high_priority_quests', location_type, context)
        if quest:
            return quest

        # Then medium priority
        quest = self._check_quest_category('medium_priority_quests', location_type, context)
        if quest:
            return quest

        # Finally low priority
        quest = self._check_quest_category('low_priority_quests', location_type, context)
        if quest:
            return quest

        # Check random encounters
        return self._check_random_encounters(location_type, context)

    def _check_quest_category(self, category: str, location_type: str, context: Dict) -> Optional[Dict]:
        """Check if any quests from a category should appear."""
        if category not in self.story_beats:
            return None

        for quest in self.story_beats[category]:
            # Skip if already active, completed, or failed
            if self._is_quest_already_triggered(quest['id']):
                continue

            # Check if quest can appear in this location type
            if location_type not in quest.get('valid_locations', []):
                continue

            # Check if prerequisites are met
            if not self._check_quest_prerequisites(quest, context):
                continue

            # Trigger this quest!
            self._activate_quest(quest)
            return quest

        return None

    def _check_random_encounters(self, location_type: str, context: Dict) -> Optional[Dict]:
        """Check if a random encounter should trigger."""
        if 'random_encounters' not in self.story_beats:
            return None

        for encounter in self.story_beats['random_encounters']:
            # Check if can trigger in this location
            if location_type not in encounter.get('trigger_locations', []):
                continue

            # Check if already triggered (don't repeat)
            if encounter['id'] in self.triggered_encounters:
                continue

            # Roll for spawn chance
            spawn_chance = encounter.get('spawn_chance', '0%')
            chance_value = int(spawn_chance.rstrip('%'))

            if random.randint(1, 100) <= chance_value:
                self.triggered_encounters.append(encounter['id'])
                return encounter

        return None

    def _is_quest_already_triggered(self, quest_id: str) -> bool:
        """Check if quest is already active, completed, or failed."""
        active_ids = [q['id'] for q in self.active_quests]
        completed_ids = [q['id'] for q in self.completed_quests]
        failed_ids = [q['id'] for q in self.failed_quests]

        return quest_id in active_ids or quest_id in completed_ids or quest_id in failed_ids

    def _check_quest_prerequisites(self, quest: Dict, context: Dict) -> bool:
        """Check if quest prerequisites are met (flags, level, etc.)."""
        # For now, all quests are available
        # Future: Add level requirements, flag requirements, etc.
        return True

    def _activate_quest(self, quest: Dict):
        """Mark quest as active and calculate deadline."""
        quest_data = {
            'id': quest['id'],
            'title': quest.get('title', 'Unknown Quest'),
            'priority': quest.get('priority', 'medium'),
            'deadline_day': self.current_day + quest.get('deadline_days', 999),
            'start_day': self.current_day,
            'data': quest
        }

        self.active_quests.append(quest_data)

    def complete_quest(self, quest_id: str) -> Dict:
        """
        Mark quest as completed and apply rewards.

        Returns:
            Reward data
        """
        quest_data = self._get_active_quest(quest_id)
        if not quest_data:
            return {'error': 'Quest not found'}

        # Move to completed
        self.active_quests.remove(quest_data)
        self.completed_quests.append(quest_data)

        # Get rewards
        quest = quest_data['data']
        rewards = quest.get('rewards', {})

        # Set flags
        if 'sets_flags' in rewards:
            for flag in rewards['sets_flags']:
                self.world_flags.add(flag)

        # Check for quest chains
        self._check_quest_chains(quest_id, completed=True)

        return rewards

    def advance_day(self) -> List[Dict]:
        """
        Advance in-game time by one day.
        Check for expired quest deadlines and apply consequences.

        Returns:
            List of consequences that occurred
        """
        self.current_day += 1
        consequences = []

        # Check each active quest for expired deadlines
        for quest_data in self.active_quests[:]:  # Copy list to modify during iteration
            if self.current_day > quest_data['deadline_day']:
                consequence = self._apply_quest_failure(quest_data)
                consequences.append(consequence)

        return consequences

    def _apply_quest_failure(self, quest_data: Dict) -> Dict:
        """
        Apply consequences for failing to complete quest in time.

        Returns:
            Consequence data with narrative and effects
        """
        quest = quest_data['data']

        # Move to failed quests
        self.active_quests.remove(quest_data)
        self.failed_quests.append(quest_data)

        # Get consequence data
        consequences = quest.get('consequences', {})

        # Check if there's a timer-based consequence
        if 'if_ignored_and_timer_expires' in consequences:
            return self._resolve_ignored_consequence(quest, consequences['if_ignored_and_timer_expires'])

        # Generic failure
        return {
            'quest_id': quest['id'],
            'quest_title': quest.get('title', 'Unknown Quest'),
            'outcome': 'quest_failed',
            'narrative': f"You failed to complete '{quest.get('title', 'the quest')}' in time.",
            'effects': []
        }

    def _resolve_ignored_consequence(self, quest: Dict, consequence_data: Dict) -> Dict:
        """
        Resolve what happens when quest is ignored past deadline.
        May involve multiverse intervention roll.
        """
        # Check if multiverse can intervene
        multiverse = consequence_data.get('multiverse_check', {})

        if multiverse.get('enabled', False):
            # Roll for multiverse intervention
            success_chance = multiverse.get('success_chance', '0%')
            chance_value = int(success_chance.rstrip('%'))

            roll = random.randint(1, 100)

            if roll <= chance_value:
                # Multiverse saved the day!
                return self._apply_multiverse_success(quest, multiverse['on_multiverse_success'])
            else:
                # No help from other timelines - full consequences
                return self._apply_multiverse_failure(quest, multiverse['on_multiverse_failure'])

        # No multiverse check - direct outcome
        return {
            'quest_id': quest['id'],
            'quest_title': quest.get('title', 'Unknown Quest'),
            'outcome': consequence_data.get('outcome', 'generic_failure'),
            'narrative': consequence_data.get('narrative', 'The quest was not completed.'),
            'effects': self._extract_effects(consequence_data)
        }

    def _apply_multiverse_success(self, quest: Dict, success_data: Dict) -> Dict:
        """Another timeline's hero saved the day."""
        # Set flags
        if 'sets_flags' in success_data:
            for flag in success_data['sets_flags']:
                self.world_flags.add(flag)

        return {
            'quest_id': quest['id'],
            'quest_title': quest.get('title', 'Unknown Quest'),
            'outcome': success_data.get('outcome', 'multiverse_intervention'),
            'narrative': success_data.get('narrative', 'Someone else handled it.'),
            'multiverse_saved': True,
            'reputation_change': success_data.get('reputation_change', 0),
            'effects': self._extract_effects(success_data)
        }

    def _apply_multiverse_failure(self, quest: Dict, failure_data: Dict) -> Dict:
        """No one stopped it - catastrophe occurs."""
        # Set flags
        if 'sets_flags' in failure_data:
            for flag in failure_data['sets_flags']:
                self.world_flags.add(flag)

        # Check for game over
        game_over = failure_data.get('game_over', False)

        return {
            'quest_id': quest['id'],
            'quest_title': quest.get('title', 'Unknown Quest'),
            'outcome': failure_data.get('outcome', 'catastrophe'),
            'narrative': failure_data.get('narrative', 'Disaster struck.'),
            'multiverse_saved': False,
            'game_over': game_over,
            'ending_id': failure_data.get('ending_id'),
            'reputation_change': failure_data.get('reputation_change', 0),
            'effects': self._extract_effects(failure_data)
        }

    def _extract_effects(self, data: Dict) -> List[Dict]:
        """Extract gameplay effects from consequence data."""
        effects = []

        # Disabled locations
        if 'disables_locations' in data:
            for location in data['disables_locations']:
                effects.append({
                    'type': 'disable_location',
                    'location': location
                })

        # Spawned encounters
        if 'spawns_future_encounter' in data:
            effects.append({
                'type': 'spawn_encounter',
                'encounter': data['spawns_future_encounter']
            })

        # Reduced vendors
        if 'reduces_vendors' in data:
            effects.append({
                'type': 'reduce_vendors',
                'changes': data['reduces_vendors']
            })

        return effects

    def _check_quest_chains(self, quest_id: str, completed: bool):
        """Check if completing/failing this quest unlocks others."""
        if 'quest_chains' not in self.story_beats:
            return

        for chain_name, chain_data in self.story_beats['quest_chains'].items():
            if chain_data.get('starts_with') == quest_id:
                if completed and 'if_player_completes' in chain_data:
                    # Unlock next quest
                    unlocked_id = chain_data['if_player_completes'].get('unlocks')
                    if unlocked_id:
                        # Find and activate the unlocked quest
                        # (Implementation would search through all quest categories)
                        pass

                elif not completed and 'if_player_ignores' in chain_data:
                    # Unlock antagonist quest
                    unlocked_id = chain_data['if_player_ignores'].get('unlocks')
                    if unlocked_id:
                        # Find and activate the unlocked quest
                        pass

    def _get_active_quest(self, quest_id: str) -> Optional[Dict]:
        """Get active quest by ID."""
        for quest in self.active_quests:
            if quest['id'] == quest_id:
                return quest
        return None

    def get_active_quests(self) -> List[Dict]:
        """Get list of all active quests."""
        return [
            {
                'id': q['id'],
                'title': q['title'],
                'priority': q['priority'],
                'days_remaining': q['deadline_day'] - self.current_day
            }
            for q in self.active_quests
        ]

    def has_flag(self, flag: str) -> bool:
        """Check if a world flag is set."""
        return flag in self.world_flags

    def set_flag(self, flag: str):
        """Set a world flag."""
        self.world_flags.add(flag)

    def get_world_state(self) -> Dict:
        """Get current world state summary."""
        return {
            'current_day': self.current_day,
            'active_quests': len(self.active_quests),
            'completed_quests': len(self.completed_quests),
            'failed_quests': len(self.failed_quests),
            'world_flags': list(self.world_flags),
            'critical_quests_pending': len([
                q for q in self.active_quests if q['priority'] == 'critical'
            ])
        }
