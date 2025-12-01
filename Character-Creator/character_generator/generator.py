"""
Main character generation orchestration engine
"""

import uuid
import random
from pathlib import Path
from typing import Dict, Any, Optional

from .schema import Character, Identity, Qualities, Psychology, Social, History, ContextInjection, GenerationMetadata
from .inference import create_inference_engine
from .procedural.names import generate_character_name
from .procedural.qualities import generate_qualities
from .procedural.psychology import generate_psychology
from .procedural.history import generate_history
from .procedural.relationships import generate_social
from .coherence.validator import validate_and_fix_character


class CharacterGenerator:
    """Main character generator orchestrating all subsystems"""

    def __init__(self, templates_dir: Optional[Path] = None):
        """
        Initialize character generator
        Args:
            templates_dir: Optional path to templates directory
        """
        if templates_dir is None:
            templates_dir = Path(__file__).parent / 'templates'

        self.inference_engine = create_inference_engine()

    def generate(self, prompt: str, validate: bool = True) -> Character:
        """
        Generate a complete character from a prompt
        Args:
            prompt: Natural language prompt
            validate: Whether to validate and fix coherence
        Returns:
            Generated Character object
        """
        # Step 1: Infer context from prompt
        context = self.inference_engine.infer_from_prompt(prompt)

        # Step 2: Generate character ID
        character_id = self._generate_id()

        # Step 3: Get templates
        archetype_genre, archetype_name = context['archetype']
        archetype_template = self.inference_engine.get_archetype_template(
            archetype_genre, archetype_name
        )
        genre_data = self.inference_engine.get_genre_data(context['primary_genre'])
        theme_data = self.inference_engine.get_all_themes_for_prompt(prompt)

        # Step 4: Generate name
        name = generate_character_name(
            context['primary_genre'],
            archetype_name,
            context['pronouns']
        )

        # Step 5: Generate essence
        essence = self._generate_essence(archetype_template, context)

        # Step 6: Create identity
        identity = Identity(
            name=name,
            pronouns=context['pronouns'],
            archetype=archetype_name,
            essence=essence
        )

        # Step 7: Generate qualities
        qualities_data = generate_qualities(
            archetype_template,
            genre_data,
            theme_data
        )
        qualities = Qualities(**qualities_data)

        # Step 8: Generate psychology
        psychology_data = generate_psychology(
            archetype_template,
            genre_data,
            theme_data,
            context['narrative_role']
        )
        psychology = Psychology(**psychology_data)

        # Step 9: Generate history
        history_data = generate_history(
            name,
            archetype_template,
            genre_data,
            theme_data,
            context['narrative_role']
        )
        history = History(**history_data)

        # Step 10: Generate social connections
        social_data = generate_social(
            character_id,
            name,
            archetype_template,
            genre_data,
            theme_data,
            context['narrative_role']
        )
        social = Social(**social_data)

        # Step 11: Generate context injection (lorebook entry)
        context_injection = self._generate_context_injection(
            identity, qualities, psychology, history, social, context
        )

        # Step 12: Create generation metadata
        generation_metadata = GenerationMetadata(
            genre_tags=context['genres'],
            theme_tags=context['themes'],
            narrative_role=context['narrative_role'],
            complexity_level=self._calculate_complexity(context),
            generation_constraints={'prompt': prompt}
        )

        # Step 13: Assemble character
        character = Character(
            character_id=character_id,
            version="1.0",
            identity=identity,
            qualities=qualities,
            psychology=psychology,
            social=social,
            history=history,
            context_injection=context_injection,
            generation_metadata=generation_metadata
        )

        # Step 14: Validate and fix coherence
        if validate:
            character = self._validate_character(character)

        return character

    def _generate_id(self) -> str:
        """Generate unique character ID"""
        return f"char_{uuid.uuid4().hex[:12]}"

    def _generate_essence(self, archetype_template: Dict, context: Dict) -> str:
        """Generate character essence from template"""
        essence_template = archetype_template.get('essence_template', '')

        if essence_template:
            # Fill in template variables
            adjectives = archetype_template.get('adjective_options', ['skilled'])
            motivations = archetype_template.get('motivation_options', ['their goals'])

            adjective = random.choice(adjectives)
            motivation = random.choice(motivations)

            essence = essence_template.replace('{adjective}', adjective)
            essence = essence.replace('{motivation}', motivation)

            return essence

        return "A character seeking their destiny"

    def _generate_context_injection(self, identity: Identity, qualities: Qualities,
                                    psychology: Psychology, history: History,
                                    social: Social, context: Dict) -> ContextInjection:
        """Generate lorebook entry for LLM context injection"""

        # Build concise lorebook entry
        name = identity.name
        archetype = identity.archetype
        essence = identity.essence

        # Key traits
        top_traits = self._get_top_traits(psychology.personality_traits)

        # Primary goal
        primary_goal = ""
        if psychology.desires:
            primary_goal = psychology.desires[0].get('goal', '')

        # Key secret
        key_secret = ""
        if history.secrets:
            key_secret = history.secrets[0].get('secret', '')

        # Build entry
        entry_parts = [
            f"{name} is {essence}.",
            f"Key traits: {', '.join(top_traits)}." if top_traits else "",
            f"Primary goal: {primary_goal}." if primary_goal else "",
            f"Secret: {key_secret}." if key_secret else "",
            history.background_summary
        ]

        lorebook_entry = " ".join(part for part in entry_parts if part)

        # Trim to token budget (roughly 150 tokens = ~600 characters)
        if len(lorebook_entry) > 600:
            lorebook_entry = lorebook_entry[:597] + "..."

        # Generate activation keywords
        activation_keywords = [
            name.lower(),
            archetype.lower(),
            *context.get('genres', [])
        ]

        return ContextInjection(
            lorebook_entry=lorebook_entry,
            activation_keywords=activation_keywords,
            importance_weight=5,
            injection_position=0,
            token_budget=150,
            cascade_dependencies=[]
        )

    def _get_top_traits(self, traits: Dict, n: int = 3) -> list:
        """Get top N personality traits by value"""
        if not traits:
            return []

        sorted_traits = sorted(
            traits.items(),
            key=lambda x: x[1].get('value', 0),
            reverse=True
        )

        return [trait[0] for trait in sorted_traits[:n]]

    def _calculate_complexity(self, context: Dict) -> int:
        """Calculate character complexity level (0-10)"""
        complexity = 5  # Base

        # More themes = more complexity
        complexity += len(context.get('themes', []))

        # Multiple genres = more complexity
        if len(context.get('genres', [])) > 1:
            complexity += 1

        # Antagonists are often more complex
        if context.get('narrative_role') == 'antagonist':
            complexity += 1

        return min(10, max(0, complexity))

    def _validate_character(self, character: Character) -> Character:
        """Validate and fix character coherence"""
        character_dict = character.to_dict()

        is_valid, issues, fixed_dict = validate_and_fix_character(character_dict)

        if issues:
            # Character had issues, use fixed version
            return Character.from_dict(fixed_dict)

        return character

    def generate_batch(self, prompts: list[str], validate: bool = True) -> list[Character]:
        """
        Generate multiple characters from prompts
        Args:
            prompts: List of prompts
            validate: Whether to validate characters
        Returns:
            List of generated characters
        """
        return [self.generate(prompt, validate) for prompt in prompts]


def create_character(prompt: str) -> Character:
    """
    Convenience function to create a character
    Args:
        prompt: Natural language prompt
    Returns:
        Generated Character
    """
    generator = CharacterGenerator()
    return generator.generate(prompt)


def create_character_json(prompt: str, indent: int = 2) -> str:
    """
    Create character and return as JSON
    Args:
        prompt: Natural language prompt
        indent: JSON indentation
    Returns:
        Character JSON string
    """
    character = create_character(prompt)
    return character.to_json(indent=indent)
