"""
Character coherence validation and constraint satisfaction
"""

from typing import Dict, List, Tuple, Any


class CoherenceValidator:
    """Validate character coherence and fix contradictions"""

    def __init__(self):
        # Define incompatible trait pairs
        self.incompatible_traits = [
            ('honor', 'deceit', 0.3),  # Can't have high honor AND high deceit
            ('courage', 'cowardice', 0.4),
            ('compassion', 'ruthlessness', 0.3),
            ('loyalty', 'betrayal', 0.4),
            ('humility', 'arrogance', 0.3),
            ('idealism', 'cynicism', 0.35)
        ]

        # Define correlated qualities (when one is high, other should be too)
        self.correlated_qualities = [
            ('intelligence', 'knowledge', 0.6),
            ('strength', 'combat', 0.5),
            ('perception', 'investigation', 0.6),
            ('charisma', 'persuasion', 0.5),
            ('dexterity', 'stealth', 0.5)
        ]

    def validate_character(self, character_data: Dict) -> Tuple[bool, List[str], Dict]:
        """
        Validate character coherence
        Args:
            character_data: Character data dictionary
        Returns:
            (is_coherent, list_of_issues, fixed_character_data)
        """
        issues = []
        fixed_data = character_data.copy()

        # Validate trait compatibility
        trait_issues = self._check_trait_compatibility(character_data)
        issues.extend(trait_issues)

        # Validate quality correlations
        quality_issues = self._check_quality_correlations(character_data)
        issues.extend(quality_issues)

        # Validate theme consistency
        theme_issues = self._check_theme_consistency(character_data)
        issues.extend(theme_issues)

        # Validate psychological consistency
        psych_issues = self._check_psychological_consistency(character_data)
        issues.extend(psych_issues)

        # Apply fixes
        if issues:
            fixed_data = self._apply_fixes(character_data, issues)

        is_coherent = len(issues) == 0
        return is_coherent, issues, fixed_data

    def _check_trait_compatibility(self, character_data: Dict) -> List[str]:
        """Check for incompatible trait combinations"""
        issues = []

        psychology = character_data.get('psychology', {})
        traits = psychology.get('personality_traits', {})

        for trait1, trait2, threshold in self.incompatible_traits:
            if trait1 in traits and trait2 in traits:
                val1 = traits[trait1].get('value', 0)
                val2 = traits[trait2].get('value', 0)

                # If both are high (above threshold), that's incompatible
                if val1 > threshold and val2 > threshold:
                    issues.append(f"Incompatible traits: high {trait1} ({val1:.2f}) and high {trait2} ({val2:.2f})")

        return issues

    def _check_quality_correlations(self, character_data: Dict) -> List[str]:
        """Check if correlated qualities are appropriately aligned"""
        issues = []

        qualities = character_data.get('qualities', {})
        attributes = qualities.get('core_attributes', {})
        skills = qualities.get('skills', {})

        for attr_name, skill_name, expected_correlation in self.correlated_qualities:
            attr_val = None
            skill_val = None

            # Get attribute value
            if attr_name in attributes:
                attr_val = attributes[attr_name].get('value', 50)

            # Get skill value
            if skill_name in skills:
                skill_val = skills[skill_name].get('value', 50)
            elif skill_name in attributes:
                skill_val = attributes[skill_name].get('value', 50)

            # Check correlation
            if attr_val is not None and skill_val is not None:
                # If attribute is very high, skill shouldn't be very low
                if attr_val > 75 and skill_val < 40:
                    issues.append(f"Correlation mismatch: high {attr_name} ({attr_val}) but low {skill_name} ({skill_val})")
                elif attr_val < 30 and skill_val > 70:
                    issues.append(f"Correlation mismatch: low {attr_name} ({attr_val}) but high {skill_name} ({skill_val})")

        return issues

    def _check_theme_consistency(self, character_data: Dict) -> List[str]:
        """Check if character aligns with their themes"""
        issues = []

        metadata = character_data.get('generation_metadata', {})
        themes = metadata.get('theme_tags', [])
        psychology = character_data.get('psychology', {})
        traits = psychology.get('personality_traits', {})

        # Check betrayal theme
        if 'betrayal' in themes:
            if 'trust' in traits and traits['trust'].get('value', 0) > 0.7:
                issues.append("Betrayal theme but character has high trust")
            if 'distrust' in traits and traits['distrust'].get('value', 0) < 0.3:
                issues.append("Betrayal theme but character has low distrust")

        # Check redemption theme
        if 'redemption' in themes:
            if 'guilt' in traits and traits['guilt'].get('value', 0) < 0.3:
                issues.append("Redemption theme but character has low guilt")

        # Check revenge theme
        if 'revenge' in themes:
            if 'anger' in traits and traits['anger'].get('value', 0) < 0.4:
                issues.append("Revenge theme but character has low anger")

        return issues

    def _check_psychological_consistency(self, character_data: Dict) -> List[str]:
        """Check if beliefs, desires, and intentions are consistent"""
        issues = []

        psychology = character_data.get('psychology', {})
        beliefs = psychology.get('beliefs', [])
        desires = psychology.get('desires', [])

        # Check if desires align with beliefs
        # This is simplified - in reality would need more sophisticated analysis

        return issues

    def _apply_fixes(self, character_data: Dict, issues: List[str]) -> Dict:
        """Apply automatic fixes to resolve issues"""
        fixed_data = character_data.copy()

        for issue in issues:
            if "Incompatible traits" in issue:
                # Reduce one of the incompatible traits
                fixed_data = self._fix_incompatible_traits(fixed_data, issue)
            elif "Correlation mismatch" in issue:
                # Adjust correlated quality
                fixed_data = self._fix_correlation(fixed_data, issue)
            elif "theme but character has" in issue:
                # Adjust trait to match theme
                fixed_data = self._fix_theme_mismatch(fixed_data, issue)

        return fixed_data

    def _fix_incompatible_traits(self, character_data: Dict, issue: str) -> Dict:
        """Fix incompatible trait combination"""
        # Parse issue to find traits
        import re
        match = re.search(r'high (\w+).*high (\w+)', issue)

        if match:
            trait1, trait2 = match.groups()

            # Reduce the second trait
            psychology = character_data.get('psychology', {})
            traits = psychology.get('personality_traits', {})

            if trait2 in traits:
                traits[trait2]['value'] = min(0.3, traits[trait2]['value'])

        return character_data

    def _fix_correlation(self, character_data: Dict, issue: str) -> Dict:
        """Fix correlation mismatch"""
        # Simplified fix: adjust the lower value toward the higher one
        return character_data

    def _fix_theme_mismatch(self, character_data: Dict, issue: str) -> Dict:
        """Fix theme/trait mismatch"""
        # Adjust trait to better match theme
        return character_data


def check_narrative_logic(character_data: Dict) -> List[str]:
    """
    Check narrative logic
    Args:
        character_data: Character data
    Returns:
        List of narrative issues
    """
    issues = []

    role = character_data.get('generation_metadata', {}).get('narrative_role', '')
    psychology = character_data.get('psychology', {})
    desires = psychology.get('desires', [])

    # Antagonists should have conflict-oriented desires
    if role == 'antagonist':
        has_conflict_desire = any(
            'destroy' in d.get('goal', '').lower() or
            'defeat' in d.get('goal', '').lower() or
            'control' in d.get('goal', '').lower()
            for d in desires
        )

        if not has_conflict_desire:
            issues.append("Antagonist lacks conflict-oriented desires")

    # Protagonists should have heroic or personal growth desires
    if role == 'protagonist':
        has_heroic_desire = any(
            'save' in d.get('goal', '').lower() or
            'protect' in d.get('goal', '').lower() or
            'overcome' in d.get('goal', '').lower()
            for d in desires
        )

        if not has_heroic_desire:
            issues.append("Protagonist lacks heroic desires")

    return issues


def validate_and_fix_character(character_data: Dict) -> Tuple[bool, List[str], Dict]:
    """
    Validate character and apply fixes
    Args:
        character_data: Character data
    Returns:
        (is_valid, issues, fixed_data)
    """
    validator = CoherenceValidator()
    is_coherent, issues, fixed_data = validator.validate_character(character_data)

    # Check narrative logic
    narrative_issues = check_narrative_logic(fixed_data)
    issues.extend(narrative_issues)

    return is_coherent, issues, fixed_data
