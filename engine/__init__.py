"""
Multiverse RPG - Game Engine
Core game systems for RPG mechanics, story management, and multiverse persistence.
"""

__version__ = "0.1.0"
__author__ = "Multiverse RPG Team"

from .rpg_mechanics import RPGEngine
from .story_engine import StoryEngine
from .action_parser import ActionParser
from .character_manager import CharacterManager
from .multiverse_manager import MultiverseManager
from .item_manager import ItemManager
from .generator import StoryGenerator
from .location_manager import LocationManager
from .quest_manager import QuestManager

__all__ = [
    "RPGEngine",
    "StoryEngine",
    "ActionParser",
    "CharacterManager",
    "MultiverseManager",
    "ItemManager",
    "StoryGenerator",
    "LocationManager",
    "QuestManager",
]
