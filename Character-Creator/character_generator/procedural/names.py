"""
Procedural name generation for characters
"""

import random
from typing import List, Optional
from ..utils.markov import (
    create_default_generator, NameGenerator,
    FANTASY_FIRST_NAMES, FANTASY_LAST_NAMES,
    CYBERPUNK_HANDLES, CYBERPUNK_SUFFIXES,
    NOIR_FIRST_NAMES, NOIR_LAST_NAMES,
    WESTERN_FIRST_NAMES, WESTERN_LAST_NAMES,
    HORROR_FIRST_NAMES, HORROR_LAST_NAMES
)


class CharacterNameGenerator:
    """Generate character names based on genre"""

    def __init__(self):
        self.markov_gen = create_default_generator()

    def generate_name(self, genre: str, archetype: str = "", style: str = "full") -> str:
        """
        Generate a name for a character
        Args:
            genre: Genre (fantasy, cyberpunk, noir, etc.)
            archetype: Character archetype (optional, for context)
            style: Name style ('full', 'first', 'last', 'mononym', 'handle')
        Returns:
            Generated name
        """
        genre = genre.lower()

        if genre == 'fantasy':
            return self._generate_fantasy_name(style)
        elif genre == 'cyberpunk':
            return self._generate_cyberpunk_name(style, archetype)
        elif genre == 'noir':
            return self._generate_noir_name(style)
        elif genre == 'western':
            return self._generate_western_name(style)
        elif genre == 'horror':
            return self._generate_horror_name(style)
        elif genre == 'scifi':
            return self._generate_scifi_name(style)
        else:
            return self._generate_generic_name(style)

    def _generate_fantasy_name(self, style: str) -> str:
        """Generate fantasy name"""
        if style == 'mononym':
            return random.choice(FANTASY_FIRST_NAMES)
        elif style == 'first':
            return self.markov_gen.generate('fantasy_first', 3, 10)
        elif style == 'last':
            return self.markov_gen.generate('fantasy_last', 4, 12)
        else:  # full
            first = self.markov_gen.generate('fantasy_first', 3, 10)
            last = self.markov_gen.generate('fantasy_last', 4, 12)
            return f"{first} {last}"

    def _generate_cyberpunk_name(self, style: str, archetype: str) -> str:
        """Generate cyberpunk name"""
        # Netrunners and similar archetypes often use handles
        if style == 'handle' or archetype in ['netrunner', 'hacker']:
            handle = self.markov_gen.generate('cyberpunk_handle', 3, 8)
            if random.random() < 0.3:  # Sometimes add suffix
                suffix = random.choice(CYBERPUNK_SUFFIXES)
                return f"{handle}{suffix}"
            return handle
        elif style == 'mononym':
            return random.choice(CYBERPUNK_HANDLES)
        else:  # Real name
            first_names = ["Alex", "Sam", "Max", "Casey", "Jordan", "Morgan", "Rin", "Kai"]
            last_names = ["Chen", "Tanaka", "Santos", "Kowalski", "Okafor", "Patel", "Kim"]
            first = random.choice(first_names)
            if style == 'first':
                return first
            last = random.choice(last_names)
            return f"{first} {last}"

    def _generate_noir_name(self, style: str) -> str:
        """Generate noir name"""
        if style == 'mononym':
            return random.choice(NOIR_FIRST_NAMES)
        elif style == 'first':
            return self.markov_gen.generate('noir_first', 3, 10)
        elif style == 'last':
            return self.markov_gen.generate('noir_last', 4, 10)
        else:  # full
            first = self.markov_gen.generate('noir_first', 3, 10)
            last = self.markov_gen.generate('noir_last', 4, 10)
            return f"{first} {last}"

    def _generate_western_name(self, style: str) -> str:
        """Generate western name"""
        if style == 'mononym':
            # Western nicknames
            nicknames = ["Doc", "Buck", "Red", "Kid", "Slim", "Ace", "Duke", "Tex"]
            return random.choice(nicknames)
        elif style == 'first':
            return self.markov_gen.generate('western_first', 3, 10)
        elif style == 'last':
            return self.markov_gen.generate('western_last', 4, 12)
        else:  # full
            first = self.markov_gen.generate('western_first', 3, 10)
            last = self.markov_gen.generate('western_last', 4, 12)
            # Sometimes add nickname
            if random.random() < 0.3:
                nicknames = ["Doc", "Buck", "Red", "Kid", "Slim", "Ace"]
                nickname = random.choice(nicknames)
                return f"{nickname} {last}"
            return f"{first} {last}"

    def _generate_horror_name(self, style: str) -> str:
        """Generate horror/Lovecraftian name"""
        if style == 'mononym':
            return random.choice(HORROR_FIRST_NAMES)
        elif style == 'first':
            return self.markov_gen.generate('horror_first', 4, 10)
        elif style == 'last':
            return self.markov_gen.generate('horror_last', 5, 12)
        else:  # full
            first = self.markov_gen.generate('horror_first', 4, 10)
            last = self.markov_gen.generate('horror_last', 5, 12)
            # Sometimes add middle initial
            if random.random() < 0.4:
                initial = random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
                return f"{first} {initial}. {last}"
            return f"{first} {last}"

    def _generate_scifi_name(self, style: str) -> str:
        """Generate sci-fi name"""
        first_names = ["Kira", "Ryn", "Zeph", "Nova", "Atlas", "Echo", "Orion", "Lyra"]
        last_names = ["Vance", "Sterling", "Cortez", "Nakamura", "Osei", "Cross", "Vale"]

        if style == 'mononym':
            return random.choice(first_names)
        elif style == 'first':
            return random.choice(first_names)
        elif style == 'last':
            return random.choice(last_names)
        else:  # full
            first = random.choice(first_names)
            last = random.choice(last_names)
            return f"{first} {last}"

    def _generate_generic_name(self, style: str) -> str:
        """Generate generic name"""
        first_names = ["Alex", "Jordan", "Sam", "Casey", "Morgan", "Riley", "Avery", "Quinn"]
        last_names = ["Smith", "Johnson", "Williams", "Jones", "Brown", "Davis", "Miller"]

        if style == 'mononym' or style == 'first':
            return random.choice(first_names)
        elif style == 'last':
            return random.choice(last_names)
        else:  # full
            first = random.choice(first_names)
            last = random.choice(last_names)
            return f"{first} {last}"


def generate_character_name(genre: str, archetype: str = "", pronouns: List[str] = None) -> str:
    """
    Convenience function to generate a character name
    Args:
        genre: Character genre
        archetype: Character archetype
        pronouns: Character pronouns (optional, for context)
    Returns:
        Generated name
    """
    generator = CharacterNameGenerator()

    # Determine name style based on genre and archetype
    style = 'full'

    if genre == 'cyberpunk' and archetype in ['netrunner', 'hacker', 'street_samurai']:
        style = 'handle'
    elif genre == 'fantasy' and archetype in ['wizard', 'barbarian']:
        if random.random() < 0.3:
            style = 'mononym'
    elif genre == 'western':
        if random.random() < 0.2:
            style = 'mononym'

    return generator.generate_name(genre, archetype, style)
