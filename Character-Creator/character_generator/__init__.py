"""
Character Generator - Procedural character generation system
"""

from .generator import CharacterGenerator, create_character, create_character_json
from .schema import Character, validate_character
from .inference import create_inference_engine

__version__ = "1.0.0"

__all__ = [
    'CharacterGenerator',
    'create_character',
    'create_character_json',
    'Character',
    'validate_character',
    'create_inference_engine'
]
