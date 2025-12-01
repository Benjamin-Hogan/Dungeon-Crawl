"""
Relationship and social network generation
"""

import random
from typing import Dict, List, Any
from ..utils.randomization import random_in_range, weighted_choice, coin_flip


class RelationshipGenerator:
    """Generate character relationships and social connections"""

    def __init__(self, character_id: str, name: str, archetype_template: Dict,
                 genre_data: Dict, theme_data: List[Dict], narrative_role: str):
        """
        Initialize relationship generator
        Args:
            character_id: Character's ID
            name: Character name
            archetype_template: Archetype template
            genre_data: Genre data
            theme_data: List of theme dictionaries
            narrative_role: Character's narrative role
        """
        self.character_id = character_id
        self.name = name
        self.archetype = archetype_template
        self.genre = genre_data
        self.themes = theme_data
        self.role = narrative_role

    def generate_relationships(self) -> Dict[str, Dict[str, Any]]:
        """Generate character relationships"""
        relationships = {}

        # Determine number of relationships (2-5)
        num_relationships = random.randint(2, 5)

        for i in range(num_relationships):
            rel_id = f"char_{random.randint(1000, 9999)}"
            relationship = self._generate_single_relationship(i)
            relationships[rel_id] = relationship

        return relationships

    def generate_reputation(self) -> Dict[str, Dict[str, Any]]:
        """Generate reputation with factions/groups"""
        reputation = {}

        # Genre-specific factions
        factions = self._get_genre_factions()

        # Select 1-3 factions
        num_factions = random.randint(1, 3)
        selected_factions = random.sample(factions, min(num_factions, len(factions)))

        for faction in selected_factions:
            standing = self._calculate_faction_standing(faction)
            known_for = self._generate_reputation_aspects(faction)
            titles = self._generate_titles(faction, standing)

            reputation[faction] = {
                'standing': standing,
                'known_for': known_for,
                'titles': titles
            }

        return reputation

    def generate_social_roles(self) -> List[str]:
        """Generate active social roles"""
        roles = []

        # Role-based social positions
        if self.role == 'protagonist':
            role_options = ['hero', 'champion', 'protector', 'leader']
        elif self.role == 'antagonist':
            role_options = ['villain', 'schemer', 'tyrant', 'threat']
        else:
            role_options = ['member', 'associate', 'contact', 'operative']

        roles.append(random.choice(role_options))

        # Genre-specific roles
        genre_roles = self._get_genre_social_roles()
        if genre_roles:
            roles.append(random.choice(genre_roles))

        return roles

    def _generate_single_relationship(self, index: int) -> Dict[str, Any]:
        """Generate a single relationship"""
        # Determine relationship type
        rel_type = self._determine_relationship_type(index)

        # Generate relationship qualities
        qualities = self._generate_relationship_qualities(rel_type)

        # Generate history
        history = self._generate_relationship_history(rel_type)

        # Active context
        context = self._generate_relationship_context(rel_type)

        return {
            'type': rel_type,
            'qualities': qualities,
            'history': history,
            'active_context': context
        }

    def _determine_relationship_type(self, index: int) -> str:
        """Determine type of relationship"""
        # First relationship is often significant
        if index == 0:
            if self.role == 'protagonist':
                types = [('ally', 0.4), ('family', 0.3), ('romantic', 0.2), ('neutral', 0.1)]
            elif self.role == 'antagonist':
                types = [('enemy', 0.4), ('ally', 0.3), ('complex', 0.2), ('neutral', 0.1)]
            else:
                types = [('ally', 0.3), ('neutral', 0.3), ('family', 0.2), ('complex', 0.2)]

            return weighted_choice(types)

        # Subsequent relationships
        types = [('ally', 0.25), ('enemy', 0.15), ('family', 0.15),
                ('neutral', 0.25), ('complex', 0.15), ('romantic', 0.05)]

        return weighted_choice(types)

    def _generate_relationship_qualities(self, rel_type: str) -> Dict[str, int]:
        """Generate relationship quality values"""
        # Base values by type
        base_qualities = {
            'ally': {'affection': 60, 'trust': 70, 'respect': 65, 'familiarity': 60, 'power_dynamic': 0},
            'enemy': {'affection': -50, 'trust': -70, 'respect': 30, 'familiarity': 50, 'power_dynamic': 0},
            'family': {'affection': 50, 'trust': 60, 'respect': 55, 'familiarity': 90, 'power_dynamic': -10},
            'romantic': {'affection': 80, 'trust': 70, 'respect': 70, 'familiarity': 75, 'power_dynamic': 0},
            'neutral': {'affection': 0, 'trust': 0, 'respect': 0, 'familiarity': 30, 'power_dynamic': 0},
            'complex': {'affection': 20, 'trust': 10, 'respect': 40, 'familiarity': 60, 'power_dynamic': 0}
        }

        base = base_qualities.get(rel_type, base_qualities['neutral'])

        # Apply theme modifiers
        for theme in self.themes:
            theme_mods = theme.get('data', {}).get('relationship_modifiers', {})
            for quality, mod_range in theme_mods.items():
                if quality in base:
                    modifier = random.randint(mod_range[0], mod_range[1])
                    base[quality] = max(-100, min(100, base[quality] + modifier))

        # Add variation
        for quality in base:
            base[quality] = max(-100, min(100, base[quality] + random.randint(-10, 10)))

        return base

    def _generate_relationship_history(self, rel_type: str) -> List[str]:
        """Generate relationship history"""
        history_by_type = {
            'ally': [
                "Met during shared hardship",
                "Fought together",
                "Helped each other in need"
            ],
            'enemy': [
                "Conflicted over goals",
                "Past betrayal or wrong",
                "Opposing sides"
            ],
            'family': [
                "Grew up together",
                "Shared family history",
                "Blood relation"
            ],
            'romantic': [
                "Met and fell in love",
                "Shared intimate moments",
                "Deep connection formed"
            ],
            'neutral': [
                "Crossed paths occasionally",
                "Professional acquaintance"
            ],
            'complex': [
                "History of both cooperation and conflict",
                "Complicated circumstances",
                "Mixed feelings"
            ]
        }

        base_history = history_by_type.get(rel_type, ["Shared history"])

        # Add 1-2 events
        num_events = random.randint(1, 2)
        return random.sample(base_history, min(num_events, len(base_history)))

    def _generate_relationship_context(self, rel_type: str) -> str:
        """Generate current relationship context"""
        contexts_by_type = {
            'ally': ["Working together", "Supporting each other", "In contact"],
            'enemy': ["In conflict", "Avoiding confrontation", "Planning against each other"],
            'family': ["Maintaining connection", "Family matters", "Distant but connected"],
            'romantic': ["In relationship", "Complicated situation", "Separated"],
            'neutral': ["Occasional contact", "Aware of each other", "No active connection"],
            'complex': ["Complicated situation", "Uncertain status", "Mixed interactions"]
        }

        options = contexts_by_type.get(rel_type, ["Current situation unclear"])
        return random.choice(options)

    def _get_genre_factions(self) -> List[str]:
        """Get faction names for genre"""
        factions_by_genre = {
            'fantasy': ["The Guild", "The Kingdom", "The Order", "The Wild Folk", "The Underground"],
            'cyberpunk': ["MegaCorp", "The Street", "NetWatch", "The Fixers", "The Underground"],
            'noir': ["The Police", "The Mob", "The Street", "High Society", "The Press"],
            'western': ["The Law", "The Outlaws", "The Town", "The Railroad", "The Tribes"],
            'horror': ["The Investigators", "The Cult", "The Townsfolk", "The Authorities", "The Touched"],
            'scifi': ["The Federation", "The Colonies", "The Corporation", "The Rebels", "The Exploration Corps"]
        }

        # Try to match genre
        for genre_key in factions_by_genre:
            if genre_key in str(self.genre).lower():
                return factions_by_genre[genre_key]

        return ["The Organization", "The Opposition", "The Public"]

    def _calculate_faction_standing(self, faction: str) -> int:
        """Calculate standing with a faction"""
        # Base standing
        if self.role == 'protagonist':
            base = random_in_range(20, 60)
        elif self.role == 'antagonist':
            base = random_in_range(-30, 30)
        else:
            base = random_in_range(-10, 40)

        # Theme modifiers
        for theme in self.themes:
            theme_name = theme.get('name', '')
            if theme_name == 'corruption' and 'Law' in faction:
                base -= 20
            elif theme_name == 'justice' and 'Law' in faction:
                base += 20
            elif theme_name == 'outlaw' and 'Law' in faction:
                base -= 30

        return max(-100, min(100, base))

    def _generate_reputation_aspects(self, faction: str) -> List[str]:
        """Generate what character is known for"""
        aspects = []

        # Archetype-based reputation
        archetype_name = str(self.archetype).lower()
        if 'knight' in archetype_name or 'warrior' in archetype_name:
            aspects.append("combat prowess")
        elif 'wizard' in archetype_name or 'mage' in archetype_name:
            aspects.append("magical knowledge")
        elif 'rogue' in archetype_name:
            aspects.append("stealth and cunning")
        elif 'detective' in archetype_name or 'investigator' in archetype_name:
            aspects.append("investigative skills")

        # Theme-based reputation
        for theme in self.themes:
            theme_name = theme.get('name', '')
            if theme_name == 'revenge':
                aspects.append("seeking vengeance")
            elif theme_name == 'redemption':
                aspects.append("troubled past")
            elif theme_name == 'justice':
                aspects.append("upholding justice")

        # Generic if empty
        if not aspects:
            aspects.append("their abilities")

        return aspects[:2]

    def _generate_titles(self, faction: str, standing: int) -> List[str]:
        """Generate earned titles"""
        titles = []

        if standing > 60:
            titles.append("Respected Member")
        elif standing > 30:
            titles.append("Associate")
        elif standing < -60:
            titles.append("Enemy")

        return titles

    def _get_genre_social_roles(self) -> List[str]:
        """Get genre-specific social roles"""
        roles_by_genre = {
            'fantasy': ['guild member', 'wanderer', 'sworn protector'],
            'cyberpunk': ['runner', 'corpo', 'street kid'],
            'noir': ['private eye', 'informant', 'fixer'],
            'western': ['drifter', 'lawman', 'outlaw'],
            'horror': ['investigator', 'survivor', 'witness']
        }

        for genre_key in roles_by_genre:
            if genre_key in str(self.genre).lower():
                return roles_by_genre[genre_key]

        return []


def generate_social(character_id: str, name: str, archetype_template: Dict,
                   genre_data: Dict, theme_data: List[Dict], narrative_role: str) -> Dict[str, Any]:
    """
    Generate complete social structure
    Args:
        character_id: Character ID
        name: Character name
        archetype_template: Archetype template
        genre_data: Genre data
        theme_data: List of theme dictionaries
        narrative_role: Character's narrative role
    Returns:
        Social dictionary with relationships, reputation, roles
    """
    generator = RelationshipGenerator(character_id, name, archetype_template,
                                     genre_data, theme_data, narrative_role)

    return {
        'relationships': generator.generate_relationships(),
        'reputation': generator.generate_reputation(),
        'social_roles': generator.generate_social_roles()
    }
