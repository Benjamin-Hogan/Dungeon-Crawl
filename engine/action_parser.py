"""
Action Parser
Natural language parser for player input.
"""

from typing import Dict, List, Optional, Tuple
import re


class ActionParser:
    """Parse natural language player input into game actions."""

    # Keyword categories for action parsing
    ACTION_KEYWORDS = {
        "attack": ["attack", "hit", "strike", "fight", "stab", "slash", "shoot", "kill"],
        "persuade": ["convince", "persuade", "charm", "talk", "negotiate", "reason", "beg"],
        "intimidate": ["intimidate", "threaten", "menace", "scare", "frighten", "bully"],
        "sneak": ["sneak", "hide", "stealth", "creep", "lurk", "slip"],
        "investigate": ["examine", "look", "search", "investigate", "inspect", "study", "check"],
        "athletics": ["climb", "jump", "swim", "run", "leap", "scale", "vault"],
        "acrobatics": ["dodge", "tumble", "flip", "dive", "roll", "evade"],
        "perception": ["listen", "watch", "notice", "spot", "observe", "hear"],
        "sleight_of_hand": ["steal", "pickpocket", "palm", "swipe", "take"],
        "deception": ["lie", "deceive", "bluff", "fake", "trick", "fool"],
        "insight": ["read", "sense", "discern", "detect", "gauge"],
        "hacking": ["hack", "breach", "crack", "decrypt", "access", "infiltrate"],
        "technology": ["repair", "fix", "build", "craft", "engineer"],
    }

    # Movement/navigation verbs
    MOVEMENT_VERBS = ["go", "visit", "enter", "head", "walk", "travel", "move", "leave", "exit"]

    # Common action verbs
    VERBS = {
        "use": ["use", "apply", "activate", "employ"],
        "take": ["take", "grab", "get", "pick up", "acquire"],
        "give": ["give", "hand", "offer", "present"],
        "open": ["open", "unlock", "unseal"],
        "close": ["close", "shut", "lock", "seal"],
        "break": ["break", "smash", "destroy", "shatter"],
        "drink": ["drink", "consume", "quaff", "sip"],
        "eat": ["eat", "consume", "devour"],
        "wait": ["wait", "rest", "pause", "stand"],
        "flee": ["flee", "escape", "run away", "retreat"],
    }

    # Common targets
    TARGETS = {
        "guard": ["guard", "soldier", "sentry", "watchman"],
        "door": ["door", "gate", "entrance", "exit"],
        "chest": ["chest", "box", "container", "crate"],
        "npc": ["person", "figure", "stranger", "man", "woman"],
    }

    def __init__(self):
        """Initialize the action parser."""
        self.last_parse = None

    def parse_input(
        self,
        text: str,
        available_skills: List[str],
        scene_context: Optional[Dict] = None
    ) -> Dict:
        """
        Parse free-form player input into an action.

        Args:
            text: Player input text
            available_skills: List of skills character has
            scene_context: Optional scene data for context

        Returns:
            Dictionary with parsed action:
            {
                'action_type': str,  # 'skill_check', 'use_item', 'dialogue', etc.
                'skill': str,        # If skill check
                'target': str,       # Target of action
                'confidence': float, # How confident the parse is (0-1)
                'suggestions': List[str]  # Alternative interpretations
            }
        """
        text = text.lower().strip()

        if not text:
            return {'action_type': 'none', 'confidence': 0.0}

        # Check for location navigation first (high priority)
        location_match = self._match_to_location(text)
        if location_match['confidence'] > 0.6:
            return location_match

        # Try to match to skill keywords
        skill_match = self._match_to_skill(text, available_skills)

        if skill_match['confidence'] > 0.6:
            return skill_match

        # Try to match to common verbs
        verb_match = self._match_to_verb(text)

        if verb_match['confidence'] > 0.6:
            return verb_match

        # Try to match to scene-specific keywords
        if scene_context:
            scene_match = self._match_to_scene_keywords(text, scene_context)
            if scene_match['confidence'] > 0.6:
                return scene_match

        # If nothing matches well, return low confidence with suggestions
        return {
            'action_type': 'unclear',
            'text': text,
            'confidence': 0.0,
            'suggestions': self._generate_suggestions(text, available_skills)
        }

    def _match_to_skill(self, text: str, available_skills: List[str]) -> Dict:
        """
        Match input text to a skill check.

        Args:
            text: Input text
            available_skills: Skills the character has

        Returns:
            Match result dictionary
        """
        best_match = None
        best_score = 0.0

        for skill, keywords in self.ACTION_KEYWORDS.items():
            # Skip if character doesn't have this skill
            if skill not in available_skills and skill != "attack":
                continue

            # Check if any keyword appears in text
            for keyword in keywords:
                if keyword in text:
                    # Calculate confidence based on word match quality
                    words = text.split()
                    if keyword in words:
                        score = 0.9  # Exact word match
                    else:
                        score = 0.7  # Substring match

                    if score > best_score:
                        best_score = score
                        best_match = skill

        if best_match:
            return {
                'action_type': 'skill_check',
                'skill': best_match,
                'target': self._extract_target(text),
                'confidence': best_score,
                'raw_text': text
            }

        return {'action_type': 'none', 'confidence': 0.0}

    def _match_to_verb(self, text: str) -> Dict:
        """
        Match input text to a common verb action.

        Args:
            text: Input text

        Returns:
            Match result dictionary
        """
        for verb_type, keywords in self.VERBS.items():
            for keyword in keywords:
                if text.startswith(keyword) or f" {keyword} " in f" {text} ":
                    return {
                        'action_type': 'verb_action',
                        'verb': verb_type,
                        'target': self._extract_target(text),
                        'confidence': 0.8,
                        'raw_text': text
                    }

        return {'action_type': 'none', 'confidence': 0.0}

    def _match_to_location(self, text: str) -> Dict:
        """
        Match input text to location navigation command.

        Handles: "go to X", "visit Y", "enter Z", "head to W"

        Args:
            text: Input text

        Returns:
            Match result dictionary with location_input extracted
        """
        # Check for movement verbs
        has_movement_verb = False
        for verb in self.MOVEMENT_VERBS:
            if text.startswith(verb) or f" {verb} " in f" {text} ":
                has_movement_verb = True
                break

        if not has_movement_verb:
            return {'action_type': 'none', 'confidence': 0.0}

        # Extract location from text
        location_input = self._extract_location(text)

        if not location_input:
            return {'action_type': 'none', 'confidence': 0.0}

        return {
            'action_type': 'location_navigation',
            'location_input': location_input,
            'raw_text': text,
            'confidence': 0.9
        }

    def _extract_location(self, text: str) -> Optional[str]:
        """
        Extract location name from navigation command.

        Examples:
            "go to the market" → "market"
            "visit church" → "church"
            "enter the old tavern" → "old tavern"

        Args:
            text: Input text

        Returns:
            Location string or None
        """
        # Remove movement verbs
        cleaned = text
        for verb in self.MOVEMENT_VERBS:
            cleaned = cleaned.replace(verb, "")

        # Remove common prepositions and articles
        remove_words = ["to", "the", "a", "an", "into", "in"]
        for word in remove_words:
            cleaned = cleaned.replace(f" {word} ", " ")
            if cleaned.startswith(f"{word} "):
                cleaned = cleaned[len(word)+1:]

        # Clean up whitespace
        cleaned = cleaned.strip()

        return cleaned if cleaned else None

    def _match_to_scene_keywords(self, text: str, scene: Dict) -> Dict:
        """
        Match input to scene-specific natural language mappings.

        Args:
            text: Input text
            scene: Scene data with natural_language section

        Returns:
            Match result dictionary
        """
        nl_config = scene.get('natural_language', {})
        mappings = nl_config.get('mappings', [])

        for mapping in mappings:
            keywords = mapping.get('keywords', [])
            maps_to = mapping.get('maps_to')

            # Check if all keywords appear in text
            if all(kw in text for kw in keywords):
                return {
                    'action_type': 'scene_option',
                    'option_id': maps_to,
                    'confidence': 0.9,
                    'raw_text': text
                }

        return {'action_type': 'none', 'confidence': 0.0}

    def _extract_target(self, text: str) -> Optional[str]:
        """
        Extract the target of an action from text.

        Args:
            text: Input text

        Returns:
            Target string or None
        """
        # Look for known targets
        for target_type, keywords in self.TARGETS.items():
            for keyword in keywords:
                if keyword in text:
                    return keyword

        # Try to extract noun after preposition
        prepositions = ["the", "at", "to", "on", "in", "with"]
        for prep in prepositions:
            pattern = f"{prep} (\\w+)"
            match = re.search(pattern, text)
            if match:
                return match.group(1)

        return None

    def _generate_suggestions(
        self,
        text: str,
        available_skills: List[str]
    ) -> List[str]:
        """
        Generate suggestions when input is unclear.

        Args:
            text: Input text
            available_skills: Skills character has

        Returns:
            List of suggestion strings
        """
        suggestions = []

        # Suggest similar skills
        for skill in available_skills:
            if skill in text:
                suggestions.append(f"Try: '{skill} check'")

        # Suggest common actions
        suggestions.extend([
            "Try: 'attack [target]'",
            "Try: 'examine [object]'",
            "Try: 'talk to [person]'",
        ])

        return suggestions[:3]  # Limit to top 3

    def fuzzy_match(self, word: str, options: List[str], threshold: float = 0.6) -> Optional[str]:
        """
        Find closest match to a word from a list of options.

        Args:
            word: Word to match
            options: List of valid options
            threshold: Minimum similarity score (0-1)

        Returns:
            Best matching option or None
        """
        word = word.lower()
        best_match = None
        best_score = 0.0

        for option in options:
            option_lower = option.lower()

            # Exact match
            if word == option_lower:
                return option

            # Substring match
            if word in option_lower or option_lower in word:
                score = len(word) / max(len(word), len(option_lower))
                if score > best_score:
                    best_score = score
                    best_match = option

        if best_score >= threshold:
            return best_match

        return None

    def suggest_action(self, text: str, scene: Dict) -> str:
        """
        Suggest a valid action based on unclear input.

        Args:
            text: Player input
            scene: Current scene data

        Returns:
            Suggestion string
        """
        options = scene.get('options', [])

        if not options:
            return "No actions available in this scene."

        # Try to find similar option text
        for option in options:
            option_text = option.get('text', '').lower()
            if any(word in option_text for word in text.split()):
                return f"Did you mean: {option['text']}?"

        # Default suggestion
        return "I didn't understand that. Try choosing from the menu or be more specific."


# Example usage
if __name__ == "__main__":
    parser = ActionParser()

    test_inputs = [
        "I want to attack the guard",
        "try to persuade him",
        "sneak past the door",
        "examine the chest",
        "use my lockpicks"
    ]

    available_skills = ["attack", "persuade", "sneak", "investigate", "sleight_of_hand"]

    print("Testing action parser:")
    for input_text in test_inputs:
        result = parser.parse_input(input_text, available_skills)
        print(f"\nInput: '{input_text}'")
        print(f"Result: {result}")
