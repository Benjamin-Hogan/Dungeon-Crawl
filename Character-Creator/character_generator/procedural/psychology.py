"""
BDI (Beliefs, Desires, Intentions) psychology generation
"""

import random
from typing import Dict, List, Any
from ..utils.randomization import random_float, weighted_choice, select_n_random


class PsychologyGenerator:
    """Generate character psychology using BDI model"""

    def __init__(self, archetype_template: Dict, genre_data: Dict,
                 theme_data: List[Dict], narrative_role: str):
        """
        Initialize psychology generator
        Args:
            archetype_template: Archetype template
            genre_data: Genre data
            theme_data: List of theme dictionaries
            narrative_role: protagonist/antagonist/support
        """
        self.archetype = archetype_template
        self.genre = genre_data
        self.themes = theme_data
        self.role = narrative_role

    def generate_beliefs(self) -> List[Dict[str, Any]]:
        """Generate character beliefs"""
        beliefs = []

        # Add theme-based beliefs
        for theme in self.themes:
            theme_beliefs = theme.get('data', {}).get('belief_templates', [])
            if theme_beliefs:
                # Select 1-2 beliefs from each theme
                num_beliefs = random.randint(1, min(2, len(theme_beliefs)))
                selected = select_n_random(theme_beliefs, num_beliefs)

                for belief_text in selected:
                    beliefs.append({
                        'statement': belief_text,
                        'certainty': random_float(0.6, 0.95),
                        'domain': theme.get('name', 'general'),
                        'source': 'life experience'
                    })

        # Add archetype-based beliefs
        archetype_beliefs = self._get_archetype_beliefs()
        beliefs.extend(archetype_beliefs)

        # Add role-based beliefs
        role_beliefs = self._get_role_beliefs()
        beliefs.extend(role_beliefs)

        return beliefs[:8]  # Cap at 8 beliefs

    def generate_desires(self) -> List[Dict[str, Any]]:
        """Generate character desires/goals"""
        desires = []

        # Add theme-based desires
        for theme in self.themes:
            desire_templates = theme.get('data', {}).get('desire_templates', [])
            if desire_templates:
                # Select 1-2 desires from theme
                num_desires = random.randint(1, min(2, len(desire_templates)))
                selected = select_n_random(desire_templates, num_desires)

                for desire_template in selected:
                    priority_range = desire_template.get('priority', [5, 7])
                    desires.append({
                        'goal': desire_template['goal'],
                        'priority': random.randint(priority_range[0], priority_range[1]),
                        'type': desire_template.get('type', 'achievement'),
                        'conditions': {
                            'success': self._generate_success_conditions(desire_template['goal']),
                            'failure': self._generate_failure_conditions(desire_template['goal'])
                        }
                    })

        # Add role-based desires
        role_desires = self._get_role_desires()
        desires.extend(role_desires)

        # Sort by priority
        desires.sort(key=lambda x: x['priority'], reverse=True)

        return desires[:5]  # Cap at 5 desires

    def generate_intentions(self, desires: List[Dict]) -> List[Dict[str, Any]]:
        """Generate active intentions from desires"""
        intentions = []

        # Create intentions for top 1-3 desires
        top_desires = desires[:3]

        for desire in top_desires:
            if random.random() < 0.7:  # 70% chance to have active plan
                intention = {
                    'plan': self._generate_plan_for_desire(desire),
                    'goal_ref': desire['goal'],
                    'steps': self._generate_plan_steps(desire),
                    'commitment': random_float(0.5, 0.95)
                }
                intentions.append(intention)

        return intentions

    def generate_personality_traits(self) -> Dict[str, Dict[str, Any]]:
        """Generate personality traits"""
        traits = {}

        # Get archetype personality defaults
        archetype_traits = self.archetype.get('personality_defaults', {})

        for trait_name, value_range in archetype_traits.items():
            value = random_float(value_range[0], value_range[1])
            manifestations = self._get_trait_manifestations(trait_name)

            traits[trait_name] = {
                'value': value,
                'manifestations': manifestations
            }

        # Add theme-modified traits
        for theme in self.themes:
            theme_mods = theme.get('data', {}).get('personality_modifiers', {})
            for trait_name, mod_range in theme_mods.items():
                modifier = random_float(mod_range[0], mod_range[1])

                if trait_name in traits:
                    traits[trait_name]['value'] = min(1.0, traits[trait_name]['value'] + modifier)
                else:
                    traits[trait_name] = {
                        'value': modifier,
                        'manifestations': self._get_trait_manifestations(trait_name)
                    }

        return traits

    def generate_emotional_state(self) -> Dict[str, Any]:
        """Generate current emotional state"""
        # Determine current emotion based on themes and role
        emotions = ['neutral', 'determined', 'anxious', 'angry', 'hopeful', 'fearful']

        # Weight emotions based on themes
        weighted_emotions = []
        for theme in self.themes:
            theme_name = theme.get('name', '')
            if theme_name == 'revenge':
                weighted_emotions.append(('angry', 0.4))
                weighted_emotions.append(('determined', 0.3))
            elif theme_name == 'redemption':
                weighted_emotions.append(('hopeful', 0.3))
                weighted_emotions.append(('guilty', 0.3))
            elif theme_name == 'survival':
                weighted_emotions.append(('fearful', 0.3))
                weighted_emotions.append(('anxious', 0.3))
            elif theme_name == 'betrayal':
                weighted_emotions.append(('angry', 0.3))
                weighted_emotions.append(('distrustful', 0.3))

        if not weighted_emotions:
            current_emotion = random.choice(emotions)
        else:
            current_emotion = weighted_choice(weighted_emotions)

        # Generate triggers
        triggers = self._generate_emotional_triggers(current_emotion)

        # Baseline mood
        baseline = random_float(-0.3, 0.3)

        return {
            'current_emotion': current_emotion,
            'intensity': random_float(0.4, 0.8),
            'triggers': triggers,
            'baseline_mood': baseline
        }

    def _get_archetype_beliefs(self) -> List[Dict]:
        """Generate archetype-specific beliefs"""
        # Generic beliefs based on common archetypes
        return []

    def _get_role_beliefs(self) -> List[Dict]:
        """Generate role-based beliefs"""
        beliefs = []

        if self.role == 'protagonist':
            beliefs.append({
                'statement': 'I can make a difference',
                'certainty': random_float(0.5, 0.8),
                'domain': 'self',
                'source': 'personal conviction'
            })
        elif self.role == 'antagonist':
            beliefs.append({
                'statement': 'The ends justify the means',
                'certainty': random_float(0.6, 0.9),
                'domain': 'morality',
                'source': 'worldview'
            })

        return beliefs

    def _get_role_desires(self) -> List[Dict]:
        """Generate role-based desires"""
        desires = []

        if self.role == 'protagonist':
            desires.append({
                'goal': 'Overcome the challenge ahead',
                'priority': random.randint(7, 9),
                'type': 'achievement',
                'conditions': {
                    'success': ['challenge is overcome'],
                    'failure': ['give up', 'defeated']
                }
            })
        elif self.role == 'antagonist':
            desires.append({
                'goal': 'Achieve their grand ambition',
                'priority': random.randint(8, 10),
                'type': 'achievement',
                'conditions': {
                    'success': ['ambition realized'],
                    'failure': ['stopped by opposition']
                }
            })

        return desires

    def _generate_success_conditions(self, goal: str) -> List[str]:
        """Generate success conditions for a goal"""
        # Generic success conditions
        return [f'{goal.lower()} is achieved', 'objective complete']

    def _generate_failure_conditions(self, goal: str) -> List[str]:
        """Generate failure conditions for a goal"""
        return ['give up on goal', 'prevented by circumstances', 'goal becomes impossible']

    def _generate_plan_for_desire(self, desire: Dict) -> str:
        """Generate a plan description for a desire"""
        goal = desire['goal']
        desire_type = desire.get('type', 'achievement')

        if desire_type == 'achievement':
            return f"Working to {goal.lower()}"
        elif desire_type == 'maintenance':
            return f"Actively maintaining: {goal.lower()}"
        else:  # avoidance
            return f"Taking steps to {goal.lower()}"

    def _generate_plan_steps(self, desire: Dict) -> List[str]:
        """Generate concrete steps for a plan"""
        # Generic steps based on desire type
        goal = desire['goal'].lower()

        steps = [
            f"Assess current situation regarding {goal}",
            f"Identify obstacles to {goal}",
            f"Take action toward {goal}"
        ]

        return steps

    def _get_trait_manifestations(self, trait_name: str) -> List[str]:
        """Get behavioral manifestations of a trait"""
        manifestations = {
            'honor': ['keeps promises', 'values reputation', 'follows code'],
            'courage': ['faces danger', 'protects others', 'stands firm'],
            'cunning': ['plans ahead', 'exploits weaknesses', 'uses misdirection'],
            'cynicism': ['distrusts motives', 'expects worst', 'sarcastic'],
            'determination': ['persists despite obstacles', 'focused on goals', 'resilient'],
            'loyalty': ['stands by allies', 'keeps commitments', 'defends companions'],
            'ambition': ['seeks advancement', 'takes risks for gain', 'eyes opportunities'],
            'curiosity': ['asks questions', 'investigates', 'seeks knowledge'],
            'ruthlessness': ['does what\'s necessary', 'no mercy', 'pragmatic'],
            'compassion': ['helps others', 'shows mercy', 'empathizes'],
            'paranoia': ['suspicious of others', 'checks for threats', 'trusts no one'],
            'greed': ['hoards resources', 'seeks profit', 'materialistic']
        }

        return manifestations.get(trait_name, [f'exhibits {trait_name}'])

    def _generate_emotional_triggers(self, emotion: str) -> List[str]:
        """Generate triggers for an emotional state"""
        triggers = {
            'angry': ['perceived injustice', 'betrayal', 'frustration'],
            'fearful': ['perceived threat', 'uncertainty', 'past trauma'],
            'hopeful': ['new opportunity', 'positive development', 'support from others'],
            'anxious': ['upcoming challenge', 'unknown factors', 'high stakes'],
            'determined': ['clear goal', 'recent setback to overcome', 'sense of purpose'],
            'guilty': ['past mistake', 'harm caused', 'responsibility']
        }

        return triggers.get(emotion, ['recent events'])


def generate_psychology(archetype_template: Dict, genre_data: Dict,
                       theme_data: List[Dict], narrative_role: str) -> Dict[str, Any]:
    """
    Generate complete character psychology
    Args:
        archetype_template: Archetype template
        genre_data: Genre data
        theme_data: List of theme dictionaries
        narrative_role: Character's narrative role
    Returns:
        Psychology dictionary with beliefs, desires, intentions, traits, emotions
    """
    generator = PsychologyGenerator(archetype_template, genre_data, theme_data, narrative_role)

    beliefs = generator.generate_beliefs()
    desires = generator.generate_desires()
    intentions = generator.generate_intentions(desires)
    personality_traits = generator.generate_personality_traits()
    emotional_state = generator.generate_emotional_state()

    return {
        'beliefs': beliefs,
        'desires': desires,
        'intentions': intentions,
        'personality_traits': personality_traits,
        'emotional_state': emotional_state
    }
