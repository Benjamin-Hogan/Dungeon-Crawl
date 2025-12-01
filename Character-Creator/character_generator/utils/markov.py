"""
Markov chain text generation for procedural names
"""

import random
from typing import List, Dict, Optional
from collections import defaultdict


class MarkovChain:
    """Markov chain for text generation"""

    def __init__(self, order: int = 2):
        """
        Initialize Markov chain
        Args:
            order: Number of previous characters to consider
        """
        self.order = order
        self.chain: Dict[str, List[str]] = defaultdict(list)
        self.starts: List[str] = []

    def train(self, samples: List[str]):
        """
        Train the Markov chain on sample text
        Args:
            samples: List of sample strings
        """
        for sample in samples:
            sample = sample.lower()

            # Add start pattern
            if len(sample) >= self.order:
                self.starts.append(sample[:self.order])

            # Build chain
            for i in range(len(sample) - self.order):
                state = sample[i:i + self.order]
                next_char = sample[i + self.order]
                self.chain[state].append(next_char)

    def generate(self, min_length: int = 3, max_length: int = 12,
                 capitalize: bool = True) -> str:
        """
        Generate text using the Markov chain
        Args:
            min_length: Minimum length
            max_length: Maximum length
            capitalize: Whether to capitalize first letter
        Returns:
            Generated text
        """
        if not self.starts:
            return "Unknown"

        # Pick random start
        current = random.choice(self.starts)
        result = current

        # Generate until we hit length or run out of options
        for _ in range(max_length - self.order):
            if current not in self.chain:
                break

            next_char = random.choice(self.chain[current])
            result += next_char

            # Stop at natural boundaries
            if len(result) >= min_length and next_char in [' ', '-']:
                break

            current = current[1:] + next_char

        # Clean up result
        result = result.strip()

        if capitalize and result:
            result = result[0].upper() + result[1:]

        return result if result else "Unknown"


class NameGenerator:
    """Name generator using multiple Markov chains"""

    def __init__(self):
        self.generators: Dict[str, MarkovChain] = {}

    def add_style(self, style: str, samples: List[str], order: int = 2):
        """
        Add a name style
        Args:
            style: Style identifier (e.g., 'fantasy', 'noir')
            samples: Sample names for training
            order: Markov chain order
        """
        chain = MarkovChain(order=order)
        chain.train(samples)
        self.generators[style] = chain

    def generate(self, style: str, min_length: int = 3, max_length: int = 12) -> str:
        """
        Generate name in specific style
        Args:
            style: Style to use
            min_length: Minimum name length
            max_length: Maximum name length
        Returns:
            Generated name
        """
        if style not in self.generators:
            # Fallback to any available style
            if self.generators:
                style = random.choice(list(self.generators.keys()))
            else:
                return "Unknown"

        return self.generators[style].generate(min_length, max_length)


# Predefined name databases for different genres
FANTASY_FIRST_NAMES = [
    "Aldric", "Aelwyn", "Bran", "Cael", "Darian", "Elara", "Fenris", "Galen",
    "Isolde", "Kael", "Lyra", "Mira", "Nyx", "Orin", "Theron", "Vex",
    "Zara", "Aria", "Rowan", "Sable", "Rook", "Ember", "Ash", "Raven",
    "Thorn", "Wren", "Quinn", "Vale", "Storm", "Frost", "Blaze", "Shadow"
]

FANTASY_LAST_NAMES = [
    "Blackwood", "Stormwind", "Ironforge", "Silverbrook", "Nightshade",
    "Thornheart", "Ravencrest", "Wolfsbane", "Dragonborn", "Moonwhisper",
    "Starfall", "Ashenheart", "Frostborn", "Fireforge", "Stormblade"
]

CYBERPUNK_HANDLES = [
    "Neon", "Chrome", "Cipher", "Ghost", "Razor", "Vex", "Pulse", "Nova",
    "Zero", "Hex", "Crash", "Glitch", "Frost", "Burn", "Wire", "Spike",
    "Echo", "Raven", "Shade", "Volt", "Static", "Nyx", "Ash", "Sparks"
]

CYBERPUNK_SUFFIXES = [
    "Runner", "Jockey", "Blade", "Wire", "Ghost", "Shadow", "Punk",
    "Tech", "Chrome", "Jack", "Ace", "Prime", "Zero"
]

NOIR_FIRST_NAMES = [
    "Jack", "Sam", "Marlowe", "Nick", "Eddie", "Frank", "Tony", "Mike",
    "Vera", "Lola", "Rita", "Gilda", "Mae", "Kitty", "Dolly", "Betty"
]

NOIR_LAST_NAMES = [
    "Malone", "Spade", "Marlowe", "Diamond", "Stone", "Steel", "Cross",
    "Black", "Wilde", "Sharpe", "Kane", "Drake", "Fox", "Valentine"
]

WESTERN_FIRST_NAMES = [
    "Jesse", "Cole", "Buck", "Wyatt", "Doc", "Clint", "Hank", "Wade",
    "Annie", "Belle", "Cassidy", "Rose", "Sadie", "Pearl", "Josie"
]

WESTERN_LAST_NAMES = [
    "McCall", "Cassidy", "Holliday", "Morgan", "Earp", "Oakley", "James",
    "Dalton", "Younger", "Starr", "Hickok", "Carson", "Boone", "Crockett"
]

HORROR_FIRST_NAMES = [
    "Randolph", "Herbert", "Ambrose", "Wilbur", "Ezra", "Silas", "Phineas",
    "Lavinia", "Asenath", "Morgana", "Rowena", "Lenore", "Annabel", "Carmilla"
]

HORROR_LAST_NAMES = [
    "Whateley", "Armitage", "Marsh", "Waite", "Curwen", "Ward", "Tillinghast",
    "Carter", "Dexter", "Pickman", "Gilman", "Blake", "Peaslee"
]


def create_default_generator() -> NameGenerator:
    """Create name generator with default styles"""
    gen = NameGenerator()

    # Fantasy names
    gen.add_style('fantasy_first', FANTASY_FIRST_NAMES, order=2)
    gen.add_style('fantasy_last', FANTASY_LAST_NAMES, order=3)

    # Cyberpunk handles
    gen.add_style('cyberpunk_handle', CYBERPUNK_HANDLES, order=2)
    gen.add_style('cyberpunk_suffix', CYBERPUNK_SUFFIXES, order=2)

    # Noir names
    gen.add_style('noir_first', NOIR_FIRST_NAMES, order=2)
    gen.add_style('noir_last', NOIR_LAST_NAMES, order=2)

    # Western names
    gen.add_style('western_first', WESTERN_FIRST_NAMES, order=2)
    gen.add_style('western_last', WESTERN_LAST_NAMES, order=2)

    # Horror names
    gen.add_style('horror_first', HORROR_FIRST_NAMES, order=2)
    gen.add_style('horror_last', HORROR_LAST_NAMES, order=3)

    return gen
