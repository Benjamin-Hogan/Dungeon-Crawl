"""
Character history and background generation
"""

import random
from typing import Dict, List, Any
from ..utils.randomization import select_n_random, coin_flip


class HistoryGenerator:
    """Generate character history and background"""

    def __init__(self, name: str, archetype_template: Dict, genre_data: Dict,
                 theme_data: List[Dict], narrative_role: str):
        """
        Initialize history generator
        Args:
            name: Character name
            archetype_template: Archetype template
            genre_data: Genre data
            theme_data: List of theme dictionaries
            narrative_role: Character's narrative role
        """
        self.name = name
        self.archetype = archetype_template
        self.genre = genre_data
        self.themes = theme_data
        self.role = narrative_role

    def generate_background_summary(self) -> str:
        """Generate narrative background summary"""
        # Build summary from archetype and themes
        archetype_name = self._get_archetype_name()
        theme_elements = self._get_theme_narrative_elements()

        summary_parts = []

        # Opening
        summary_parts.append(f"{self.name} is a {archetype_name}")

        # Add theme-based narrative
        if theme_elements:
            summary_parts.append(f"marked by {theme_elements[0]}")

        # Add background context
        background_context = self._get_background_context()
        if background_context:
            summary_parts.append(background_context)

        # Add current situation
        summary_parts.append(self._get_current_situation())

        return '. '.join(summary_parts) + '.'

    def generate_key_events(self) -> List[Dict[str, Any]]:
        """Generate key formative events"""
        events = []

        # Add theme-based events
        for theme in self.themes:
            theme_name = theme.get('name', '')
            background_elements = theme.get('data', {}).get('background_elements', [])

            if background_elements:
                event_text = random.choice(background_elements)
                events.append({
                    'event': event_text,
                    'when': self._random_timeframe(),
                    'impact': self._generate_impact(theme_name),
                    'related_characters': [],
                    'related_qualities': self._get_quality_changes(theme_name)
                })

        # Add archetype-defining event
        archetype_event = self._generate_archetype_event()
        if archetype_event:
            events.append(archetype_event)

        # Ensure we have at least 2-4 events
        while len(events) < 2:
            events.append(self._generate_generic_event())

        return events[:5]  # Cap at 5 events

    def generate_secrets(self) -> List[Dict[str, Any]]:
        """Generate character secrets"""
        secrets = []

        # Theme-based secrets
        for theme in self.themes:
            theme_name = theme.get('name', '')

            secret_text = None
            if theme_name == 'betrayal':
                secret_text = random.choice([
                    f"Was betrayed by someone they trusted completely",
                    f"Harbors deep resentment over past betrayal",
                    f"Knows who betrayed them but hasn't revealed it"
                ])
            elif theme_name == 'redemption':
                secret_text = random.choice([
                    f"Committed terrible acts in their past",
                    f"Carries guilt over someone's death",
                    f"Was once everything they now stand against"
                ])
            elif theme_name == 'revenge':
                secret_text = random.choice([
                    f"Has a list of targets for vengeance",
                    f"Will sacrifice anything for revenge",
                    f"Knows the identity of their enemy"
                ])
            elif theme_name == 'corruption':
                secret_text = random.choice([
                    f"More corrupt than anyone knows",
                    f"Has made dark deals",
                    f"Guilty of crimes they've hidden"
                ])
            elif theme_name == 'madness':
                secret_text = random.choice([
                    f"Hears voices/sees visions",
                    f"Sanity is more fragile than they admit",
                    f"Knows things they shouldn't"
                ])

            if secret_text:
                secrets.append({
                    'secret': secret_text,
                    'knows': [],
                    'discovery_conditions': self._get_discovery_condition(theme_name)
                })

        # Role-based secret
        if self.role == 'antagonist' and coin_flip(0.6):
            secrets.append({
                'secret': "Has a hidden agenda",
                'knows': [],
                'discovery_conditions': "When their plans come to fruition"
            })

        return secrets[:3]  # Cap at 3 secrets

    def generate_narrative_hooks(self) -> List[str]:
        """Generate narrative hooks for plot integration"""
        hooks = []

        # Theme-based hooks
        for theme in self.themes:
            theme_name = theme.get('name', '')

            if theme_name == 'betrayal':
                hooks.append("Unresolved betrayal drives their actions")
            elif theme_name == 'redemption':
                hooks.append("Seeking to atone for past sins")
            elif theme_name == 'revenge':
                hooks.append("On a path of vengeance")
            elif theme_name == 'mystery':
                hooks.append("Investigating an unsolved mystery")
            elif theme_name == 'survival':
                hooks.append("Fighting to survive against the odds")

        # Archetype flaws as hooks
        flaws = self.archetype.get('typical_flaws', [])
        if flaws:
            flaw = random.choice(flaws)
            hooks.append(f"Struggles with being {flaw}")

        # Role-based hooks
        if self.role == 'protagonist':
            hooks.append("Destined to face a great challenge")
        elif self.role == 'antagonist':
            hooks.append("Ambitious plans that threaten others")

        return hooks[:4]  # Cap at 4 hooks

    def _get_archetype_name(self) -> str:
        """Get narrative description of archetype"""
        # This would be derived from the archetype, for now use essence template
        essence_template = self.archetype.get('essence_template', '')

        if essence_template:
            # Fill in template
            adjectives = self.archetype.get('adjective_options', ['skilled'])
            motivations = self.archetype.get('motivation_options', ['their goals'])

            adjective = random.choice(adjectives)
            motivation = random.choice(motivations)

            # Get archetype base name from template
            import re
            match = re.search(r'{adjective}\s+(\w+)', essence_template)
            if match:
                base_archetype = match.group(1)
                return f"{adjective} {base_archetype}"

        return "wanderer"

    def _get_theme_narrative_elements(self) -> List[str]:
        """Get narrative elements from themes"""
        elements = []

        for theme in self.themes:
            theme_name = theme.get('name', '')
            elements.append(theme_name)

        return elements

    def _get_background_context(self) -> str:
        """Generate background context"""
        contexts = [
            "who has seen much of the world",
            "with a troubled past",
            "hardened by experience",
            "still finding their way",
            "with a reputation that precedes them",
            "seeking their place in the world"
        ]

        return random.choice(contexts)

    def _get_current_situation(self) -> str:
        """Generate current situation"""
        if self.role == 'protagonist':
            return "They stand at a crossroads, ready to face what comes"
        elif self.role == 'antagonist':
            return "They pursue their ambitions with single-minded determination"
        else:
            return "They navigate their circumstances as best they can"

    def _random_timeframe(self) -> str:
        """Generate random relative time"""
        timeframes = [
            "years ago",
            "in their youth",
            "recently",
            "in the past",
            "when they were younger",
            "not long ago",
            "in their formative years"
        ]

        return random.choice(timeframes)

    def _generate_impact(self, theme_name: str) -> str:
        """Generate impact description for an event"""
        impacts = {
            'betrayal': "Made them distrustful and cautious",
            'redemption': "Filled them with guilt and determination to change",
            'revenge': "Ignited an unquenchable desire for vengeance",
            'mystery': "Left them with unanswered questions",
            'survival': "Taught them the harsh realities of life",
            'power': "Showed them the importance of strength",
            'corruption': "Compromised their morals",
            'loyalty': "Reinforced their sense of duty",
            'isolation': "Left them alone and self-reliant",
            'madness': "Shattered their perception of reality"
        }

        return impacts.get(theme_name, "Shaped who they became")

    def _get_quality_changes(self, theme_name: str) -> Dict[str, str]:
        """Get quality changes from event"""
        changes = {
            'betrayal': {'trust': 'decreased', 'perception': 'increased'},
            'revenge': {'anger': 'increased', 'willpower': 'increased'},
            'redemption': {'guilt': 'increased', 'determination': 'increased'},
            'survival': {'toughness': 'increased', 'ruthlessness': 'increased'},
            'power': {'ambition': 'increased', 'strength': 'increased'}
        }

        return changes.get(theme_name, {})

    def _generate_archetype_event(self) -> Dict[str, Any]:
        """Generate event that explains archetype"""
        # Generic archetype-defining event
        return {
            'event': f"The event that made them who they are today",
            'when': 'in the past',
            'impact': "Defined their path forward",
            'related_characters': [],
            'related_qualities': {}
        }

    def _generate_generic_event(self) -> Dict[str, Any]:
        """Generate generic formative event"""
        events = [
            "Faced a difficult choice",
            "Lost something important",
            "Gained valuable experience",
            "Met someone who changed them",
            "Overcame a great challenge"
        ]

        return {
            'event': random.choice(events),
            'when': self._random_timeframe(),
            'impact': "Contributed to their development",
            'related_characters': [],
            'related_qualities': {}
        }

    def _get_discovery_condition(self, theme_name: str) -> str:
        """Get discovery condition for secret"""
        conditions = {
            'betrayal': "If they trust someone enough to reveal it",
            'redemption': "When confronted with their past",
            'revenge': "When their vengeance is complete",
            'corruption': "If their actions are investigated",
            'madness': "When they break down"
        }

        return conditions.get(theme_name, "Under the right circumstances")


def generate_history(name: str, archetype_template: Dict, genre_data: Dict,
                    theme_data: List[Dict], narrative_role: str) -> Dict[str, Any]:
    """
    Generate complete character history
    Args:
        name: Character name
        archetype_template: Archetype template
        genre_data: Genre data
        theme_data: List of theme dictionaries
        narrative_role: Character's narrative role
    Returns:
        History dictionary with background, events, secrets, hooks
    """
    generator = HistoryGenerator(name, archetype_template, genre_data, theme_data, narrative_role)

    return {
        'background_summary': generator.generate_background_summary(),
        'key_events': generator.generate_key_events(),
        'secrets': generator.generate_secrets(),
        'narrative_hooks': generator.generate_narrative_hooks()
    }
