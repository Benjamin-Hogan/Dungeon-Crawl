"""
Character JSON Schema Definition and Validation
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field, asdict
import json

# Optional YAML support
try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


@dataclass
class Attribute:
    value: int
    min: int = 0
    max: int = 100
    category: str = "custom"


@dataclass
class Skill:
    value: int
    experience: int = 0
    specialty: Optional[str] = None


@dataclass
class Resource:
    current: int
    maximum: int = 100
    regeneration_rate: int = 0


@dataclass
class State:
    active: bool
    intensity: int = 0
    duration: int = -1
    tags: List[str] = field(default_factory=list)


@dataclass
class Belief:
    statement: str
    certainty: float
    domain: str
    source: str


@dataclass
class Desire:
    goal: str
    priority: int
    type: str  # achievement|maintenance|avoidance
    conditions: Dict[str, List[str]] = field(default_factory=dict)


@dataclass
class Intention:
    plan: str
    goal_ref: str
    steps: List[str] = field(default_factory=list)
    commitment: float = 0.0


@dataclass
class PersonalityTrait:
    value: float
    manifestations: List[str] = field(default_factory=list)


@dataclass
class EmotionalState:
    current_emotion: str
    intensity: float
    triggers: List[str] = field(default_factory=list)
    baseline_mood: float = 0.0


@dataclass
class RelationshipQualities:
    affection: int = 0
    trust: int = 0
    respect: int = 0
    familiarity: int = 0
    power_dynamic: int = 0


@dataclass
class Relationship:
    type: str  # ally|enemy|family|romantic|neutral|complex
    qualities: RelationshipQualities
    history: List[str] = field(default_factory=list)
    active_context: str = ""


@dataclass
class Reputation:
    standing: int = 0
    known_for: List[str] = field(default_factory=list)
    titles: List[str] = field(default_factory=list)


@dataclass
class KeyEvent:
    event: str
    when: str
    impact: str
    related_characters: List[str] = field(default_factory=list)
    related_qualities: Dict[str, str] = field(default_factory=dict)


@dataclass
class Secret:
    secret: str
    knows: List[str] = field(default_factory=list)
    discovery_conditions: str = ""


@dataclass
class Identity:
    name: str
    pronouns: List[str]
    archetype: str
    essence: str


@dataclass
class Qualities:
    core_attributes: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    skills: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    resources: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    states: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class Psychology:
    beliefs: List[Dict[str, Any]] = field(default_factory=list)
    desires: List[Dict[str, Any]] = field(default_factory=list)
    intentions: List[Dict[str, Any]] = field(default_factory=list)
    personality_traits: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    emotional_state: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Social:
    relationships: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    reputation: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    social_roles: List[str] = field(default_factory=list)


@dataclass
class History:
    background_summary: str = ""
    key_events: List[Dict[str, Any]] = field(default_factory=list)
    secrets: List[Dict[str, Any]] = field(default_factory=list)
    narrative_hooks: List[str] = field(default_factory=list)


@dataclass
class ContextInjection:
    lorebook_entry: str = ""
    activation_keywords: List[str] = field(default_factory=list)
    importance_weight: int = 0
    injection_position: int = 0
    token_budget: int = 150
    cascade_dependencies: List[str] = field(default_factory=list)


@dataclass
class GenerationMetadata:
    genre_tags: List[str] = field(default_factory=list)
    theme_tags: List[str] = field(default_factory=list)
    narrative_role: str = "support"
    complexity_level: int = 5
    generation_constraints: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Character:
    character_id: str
    version: str = "1.0"
    identity: Identity = None
    qualities: Qualities = field(default_factory=Qualities)
    psychology: Psychology = field(default_factory=Psychology)
    social: Social = field(default_factory=Social)
    history: History = field(default_factory=History)
    context_injection: ContextInjection = field(default_factory=ContextInjection)
    generation_metadata: GenerationMetadata = field(default_factory=GenerationMetadata)

    def to_dict(self) -> Dict[str, Any]:
        """Convert character to dictionary for JSON serialization"""
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        """Convert character to JSON string"""
        return json.dumps(self.to_dict(), indent=indent)

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'Character':
        """Create character from dictionary"""
        # Reconstruct nested structures
        identity = Identity(**data.get('identity', {}))
        qualities = Qualities(**data.get('qualities', {}))
        psychology = Psychology(**data.get('psychology', {}))
        social = Social(**data.get('social', {}))
        history = History(**data.get('history', {}))
        context_injection = ContextInjection(**data.get('context_injection', {}))
        generation_metadata = GenerationMetadata(**data.get('generation_metadata', {}))

        return Character(
            character_id=data['character_id'],
            version=data.get('version', '1.0'),
            identity=identity,
            qualities=qualities,
            psychology=psychology,
            social=social,
            history=history,
            context_injection=context_injection,
            generation_metadata=generation_metadata
        )


def validate_character(character: Character) -> tuple[bool, List[str]]:
    """
    Validate a character against schema requirements
    Returns: (is_valid, list_of_errors)
    """
    errors = []

    # Validate required fields
    if not character.character_id:
        errors.append("character_id is required")

    if not character.identity or not character.identity.name:
        errors.append("identity.name is required")

    if not character.identity or not character.identity.archetype:
        errors.append("identity.archetype is required")

    # Validate attribute values are in range
    for attr_name, attr_data in character.qualities.core_attributes.items():
        if 'value' in attr_data:
            min_val = attr_data.get('min', 0)
            max_val = attr_data.get('max', 100)
            value = attr_data['value']
            if not (min_val <= value <= max_val):
                errors.append(f"Attribute {attr_name} value {value} out of range [{min_val}, {max_val}]")

    # Validate skill values
    for skill_name, skill_data in character.qualities.skills.items():
        if 'value' in skill_data:
            if skill_data['value'] < 0:
                errors.append(f"Skill {skill_name} has negative value")

    # Validate resource values
    for resource_name, resource_data in character.qualities.resources.items():
        if 'current' in resource_data and 'maximum' in resource_data:
            if resource_data['current'] > resource_data['maximum']:
                errors.append(f"Resource {resource_name} current exceeds maximum")

    # Validate belief certainties
    for belief in character.psychology.beliefs:
        if 'certainty' in belief:
            if not (0.0 <= belief['certainty'] <= 1.0):
                errors.append(f"Belief certainty must be between 0.0 and 1.0")

    # Validate desire types
    valid_desire_types = ['achievement', 'maintenance', 'avoidance']
    for desire in character.psychology.desires:
        if 'type' in desire:
            if desire['type'] not in valid_desire_types:
                errors.append(f"Invalid desire type: {desire['type']}")

    # Validate relationship types
    valid_relationship_types = ['ally', 'enemy', 'family', 'romantic', 'neutral', 'complex']
    for rel_id, rel_data in character.social.relationships.items():
        if 'type' in rel_data:
            if rel_data['type'] not in valid_relationship_types:
                errors.append(f"Invalid relationship type: {rel_data['type']}")

    # Validate narrative role
    valid_roles = ['protagonist', 'antagonist', 'support']
    if character.generation_metadata.narrative_role not in valid_roles:
        errors.append(f"Invalid narrative role: {character.generation_metadata.narrative_role}")

    return len(errors) == 0, errors


def create_empty_character(character_id: str, name: str, archetype: str) -> Character:
    """Create a minimal valid character structure"""
    return Character(
        character_id=character_id,
        identity=Identity(
            name=name,
            pronouns=["they", "them"],
            archetype=archetype,
            essence="A character in development"
        )
    )
