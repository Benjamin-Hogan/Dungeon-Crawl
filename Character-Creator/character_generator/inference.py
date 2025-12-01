"""
Genre and theme inference from natural language prompts
"""

import yaml
import re
from typing import Dict, List, Tuple, Set
from pathlib import Path


class InferenceEngine:
    """Infer genre, themes, archetypes, and narrative roles from text"""

    def __init__(self, templates_dir: Path):
        """
        Initialize inference engine
        Args:
            templates_dir: Path to templates directory
        """
        self.templates_dir = templates_dir
        self.genres = self._load_yaml('genres.yaml')
        self.archetypes = self._load_yaml('archetypes.yaml')
        self.themes = self._load_yaml('themes.yaml')

    def _load_yaml(self, filename: str) -> Dict:
        """Load YAML template file"""
        path = self.templates_dir / filename
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}

    def infer_from_prompt(self, prompt: str) -> Dict:
        """
        Infer all context from a prompt
        Args:
            prompt: Natural language prompt
        Returns:
            Dictionary with genre, themes, archetype, role, etc.
        """
        prompt_lower = prompt.lower()

        # Detect genres
        genres = self._detect_genres(prompt_lower)

        # Detect themes
        themes = self._detect_themes(prompt_lower)

        # Detect archetype
        archetype = self._detect_archetype(prompt_lower, genres)

        # Detect narrative role
        role = self._detect_narrative_role(prompt_lower)

        # Detect pronouns
        pronouns = self._detect_pronouns(prompt_lower, genres)

        # Detect tone
        tone = self._detect_tone(prompt_lower)

        return {
            'genres': genres,
            'primary_genre': genres[0] if genres else 'fantasy',
            'themes': themes,
            'primary_theme': themes[0] if themes else None,
            'archetype': archetype,
            'narrative_role': role,
            'pronouns': pronouns,
            'tone': tone,
            'raw_prompt': prompt
        }

    def _detect_genres(self, prompt: str) -> List[str]:
        """
        Detect genres from prompt
        Returns list of genres sorted by match score
        """
        scores = {}

        for genre_name, genre_data in self.genres.items():
            keywords = genre_data.get('keywords', [])
            score = sum(1 for keyword in keywords if keyword.lower() in prompt)
            if score > 0:
                scores[genre_name] = score

        # Sort by score, return top matches
        sorted_genres = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [genre for genre, score in sorted_genres if score > 0]

    def _detect_themes(self, prompt: str) -> List[str]:
        """
        Detect themes from prompt
        Returns list of themes sorted by match score
        """
        scores = {}

        for theme_name, theme_data in self.themes.items():
            keywords = theme_data.get('keywords', [])
            score = sum(1 for keyword in keywords if keyword.lower() in prompt)
            if score > 0:
                scores[theme_name] = score

        # Sort by score
        sorted_themes = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [theme for theme, score in sorted_themes if score > 0]

    def _detect_archetype(self, prompt: str, genres: List[str]) -> Tuple[str, str]:
        """
        Detect archetype from prompt
        Returns (genre, archetype_name) tuple
        """
        # Look for archetype keywords in the prompt
        for genre in genres:
            if genre in self.archetypes:
                genre_archetypes = self.archetypes[genre]

                # Check for explicit archetype mentions
                for archetype_name in genre_archetypes.keys():
                    # Check if archetype name appears in prompt
                    if archetype_name in prompt or archetype_name.replace('_', ' ') in prompt:
                        return (genre, archetype_name)

                # Check for archetype-related keywords
                archetype_scores = {}
                for archetype_name, archetype_data in genre_archetypes.items():
                    score = 0

                    # Check essence and options
                    for option_key in ['adjective_options', 'motivation_options']:
                        if option_key in archetype_data:
                            options = archetype_data[option_key]
                            score += sum(1 for opt in options if opt.lower() in prompt)

                    # Check skills
                    if 'skills' in archetype_data:
                        for skill in archetype_data['skills'].keys():
                            if skill.replace('_', ' ') in prompt:
                                score += 2

                    if score > 0:
                        archetype_scores[archetype_name] = score

                if archetype_scores:
                    best_archetype = max(archetype_scores.items(), key=lambda x: x[1])[0]
                    return (genre, best_archetype)

        # Default archetypes for each genre
        default_archetypes = {
            'fantasy': 'knight',
            'cyberpunk': 'netrunner',
            'noir': 'detective',
            'western': 'gunslinger',
            'horror': 'investigator',
            'scifi': 'explorer',
            'historical': 'noble',
            'modern': 'professional',
            'supernatural': 'hunter',
            'postapocalyptic': 'survivor'
        }

        # Return default for primary genre
        if genres:
            primary_genre = genres[0]
            return (primary_genre, default_archetypes.get(primary_genre, 'adventurer'))

        return ('fantasy', 'knight')

    def _detect_narrative_role(self, prompt: str) -> str:
        """Detect narrative role from prompt"""
        protagonist_keywords = [
            'hero', 'protagonist', 'main character', 'player character',
            'champion', 'chosen one'
        ]

        antagonist_keywords = [
            'villain', 'antagonist', 'enemy', 'dark lord', 'crime boss',
            'corrupt', 'evil', 'nemesis', 'adversary'
        ]

        # Check for explicit role mentions
        for keyword in protagonist_keywords:
            if keyword in prompt:
                return 'protagonist'

        for keyword in antagonist_keywords:
            if keyword in prompt:
                return 'antagonist'

        # Default to protagonist for most creation requests
        if any(word in prompt for word in ['create', 'generate', 'make', 'build']):
            return 'protagonist'

        return 'support'

    def _detect_pronouns(self, prompt: str, genres: List[str]) -> List[str]:
        """Detect preferred pronouns from prompt"""
        # Check for explicit pronoun mentions
        if any(word in prompt for word in ['she', 'her', 'woman', 'female', 'lady', 'dame']):
            return ['she', 'her']

        if any(word in prompt for word in ['he', 'him', 'man', 'male', 'guy']):
            return ['he', 'him']

        if any(word in prompt for word in ['they', 'them', 'non-binary', 'enby']):
            return ['they', 'them']

        # Default to neutral
        return ['they', 'them']

    def _detect_tone(self, prompt: str) -> List[str]:
        """Detect tonal cues from prompt"""
        tones = []

        tone_keywords = {
            'dark': ['dark', 'grim', 'gritty', 'noir', 'bleak', 'brutal', 'harsh', 'tragic'],
            'heroic': ['heroic', 'noble', 'epic', 'legendary', 'champion'],
            'comedic': ['funny', 'humorous', 'comedic', 'silly', 'absurd'],
            'serious': ['serious', 'realistic', 'grounded', 'authentic'],
            'mysterious': ['mysterious', 'enigmatic', 'cryptic', 'hidden', 'secret'],
            'action': ['action', 'fast-paced', 'exciting', 'dynamic', 'intense'],
            'horror': ['horror', 'scary', 'terrifying', 'dread', 'creepy', 'lovecraftian'],
            'romantic': ['romantic', 'love', 'passion', 'relationship'],
            'political': ['political', 'intrigue', 'conspiracy', 'power struggle'],
            'survival': ['survival', 'desperate', 'harsh', 'dangerous']
        }

        for tone_name, keywords in tone_keywords.items():
            if any(keyword in prompt for keyword in keywords):
                tones.append(tone_name)

        return tones if tones else ['serious']

    def get_archetype_template(self, genre: str, archetype: str) -> Dict:
        """Get archetype template data"""
        if genre in self.archetypes and archetype in self.archetypes[genre]:
            return self.archetypes[genre][archetype]
        return {}

    def get_genre_data(self, genre: str) -> Dict:
        """Get genre data"""
        return self.genres.get(genre, {})

    def get_theme_data(self, theme: str) -> Dict:
        """Get theme data"""
        return self.themes.get(theme, {})

    def get_all_themes_for_prompt(self, prompt: str) -> List[Dict]:
        """Get full theme data for all detected themes"""
        themes = self._detect_themes(prompt.lower())
        return [
            {
                'name': theme,
                'data': self.get_theme_data(theme)
            }
            for theme in themes
        ]


def create_inference_engine() -> InferenceEngine:
    """Create inference engine with default template path"""
    # Determine templates directory
    script_dir = Path(__file__).parent
    templates_dir = script_dir / 'templates'

    return InferenceEngine(templates_dir)
