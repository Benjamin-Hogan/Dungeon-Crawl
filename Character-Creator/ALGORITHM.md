# Character Generation Algorithm

This document explains the detailed algorithmic process for generating characters.

## Overview

The character generator uses a multi-stage pipeline that transforms a natural language prompt into a complete, coherent character following the JSON schema.

## Stage 1: Inference (inference.py)

### Input
Natural language prompt: "Create a hardboiled detective for a noir mystery"

### Process
1. **Genre Detection**
   - Tokenize and lowercase prompt
   - Match keywords against genre keyword dictionaries
   - Score each genre by keyword matches
   - Return sorted list of genres

2. **Theme Detection**
   - Match prompt against theme keywords
   - Identify applicable themes (betrayal, revenge, mystery, etc.)
   - Return sorted list of themes

3. **Archetype Detection**
   - For each detected genre, check archetype names
   - Match archetype-related keywords in prompt
   - Score archetypes by relevance
   - Return (genre, archetype) tuple

4. **Narrative Role Detection**
   - Check for protagonist keywords (hero, champion, etc.)
   - Check for antagonist keywords (villain, evil, etc.)
   - Default to protagonist for generation requests
   - Return role: protagonist|antagonist|support

5. **Pronoun Detection**
   - Check for explicit pronoun mentions
   - Check for gendered words (she, he, woman, man, etc.)
   - Default to neutral ["they", "them"]

6. **Tone Detection**
   - Identify tonal keywords (dark, heroic, comedic, etc.)
   - Return list of applicable tones

### Output
```python
{
    'genres': ['noir'],
    'primary_genre': 'noir',
    'themes': ['mystery'],
    'primary_theme': 'mystery',
    'archetype': ('noir', 'detective'),
    'narrative_role': 'protagonist',
    'pronouns': ['they', 'them'],
    'tone': ['dark', 'serious']
}
```

## Stage 2: Name Generation (procedural/names.py)

### Process
1. **Determine Name Style**
   - Genre: cyberpunk + archetype: netrunner → handle
   - Genre: fantasy + archetype: wizard → 30% chance mononym
   - Genre: western → 20% chance mononym
   - Default: full name (first + last)

2. **Markov Chain Generation**
   - Load trained Markov chains for genre
   - Generate first name (order-2 chain, 3-10 chars)
   - Generate last name (order-3 chain, 4-12 chars)
   - Capitalize appropriately

3. **Fallback Database**
   - If Markov generation fails, use curated name lists
   - Random selection from genre-appropriate names
   - Combine first + last or return single name

### Output
- Noir: "Frank Diamond", "Jack Malone"
- Fantasy: "Aldric Stormwind", "Nyx"
- Cyberpunk: "GhostRunner", "Cipher"
- Western: "Doc Cassidy", "Buck Morgan"

## Stage 3: Quality Generation (procedural/qualities.py)

### Attributes

1. **Base Value Assignment**
   - Get attribute ranges from archetype template
   - Example: detective has perception: [75, 95]

2. **Theme Modification**
   - Apply theme modifiers to ranges
   - Betrayal theme: trust [-30, -10], paranoia [+10, +30]
   - Adjust min/max, clamp to [0, 100]

3. **Value Generation**
   - Use Gaussian distribution within modified range
   - Mean = midpoint of range
   - Std dev = range / 6
   - Produces natural clustering around archetype expectations

4. **Categorization**
   - Analyze attribute name
   - Assign category: physical, mental, social, supernatural, custom

### Skills

1. **Base Assignment**
   - Get skill ranges from archetype
   - Detective: investigation [80, 95], deduction [75, 90]

2. **Value Generation**
   - Gaussian distribution within range

3. **Experience Calculation**
   - Experience = value × random(0.8, 1.5)
   - Represents practice history

4. **Specialty Assignment**
   - If skill value ≥ 75 and random < 0.4:
     - Assign specialty from predefined list
     - Investigation → ["forensics", "interrogation", "research"]

### Resources

1. **Identify Common Resources**
   - Get from genre data (health, mana, stamina, etc.)

2. **Scale Maximum**
   - Health: scale with constitution/toughness
   - Mana: scale with intelligence/wisdom
   - Calculate maximum = base × attribute_factor

3. **Set Current Value**
   - 70% chance: current = maximum (full)
   - 30% chance: current = random(0.5 × max, max)

4. **Calculate Regeneration**
   - Lookup base regeneration rates
   - Apply modifiers based on attributes

### States

1. **Theme-Based States**
   - Madness theme → "unstable" state (intensity 40-70)
   - Corruption theme → "corrupted" state
   - Survival theme → "desperate" state

2. **State Properties**
   - Active: boolean
   - Intensity: 0-100
   - Duration: -1 (permanent) or time value
   - Tags: categorization

## Stage 4: Psychology Generation (procedural/psychology.py)

### Beliefs (BDI Model)

1. **Theme-Based Beliefs**
   - Each theme provides belief templates
   - Mystery: "The truth is out there"
   - Betrayal: "Trust must be earned"
   - Select 1-2 beliefs per theme

2. **Belief Structure**
   ```python
   {
       'statement': "The truth is out there",
       'certainty': 0.85,  # random 0.6-0.95
       'domain': 'mystery',
       'source': 'life experience'
   }
   ```

3. **Role-Based Beliefs**
   - Protagonist: "I can make a difference"
   - Antagonist: "The ends justify the means"

4. **Certainty Assignment**
   - Random float 0.6-0.95
   - Represents conviction strength

### Desires (Goals)

1. **Theme-Based Desires**
   - Each theme provides desire templates
   - Mystery: "Uncover the truth" (priority 7-9)
   - Revenge: "Make them pay" (priority 8-10)
   - Select 1-2 per theme

2. **Desire Structure**
   ```python
   {
       'goal': "Uncover the truth",
       'priority': 8,  # 1-10 scale
       'type': 'achievement',  # or maintenance/avoidance
       'conditions': {
           'success': ['truth is revealed'],
           'failure': ['give up', 'prevented']
       }
   }
   ```

3. **Priority Calculation**
   - Use template priority range
   - Random integer within range
   - Sort desires by priority

### Intentions (Plans)

1. **Generate from Desires**
   - Take top 1-3 desires
   - 70% chance each becomes active intention

2. **Intention Structure**
   ```python
   {
       'plan': "Working to uncover the truth",
       'goal_ref': "Uncover the truth",
       'steps': [
           "Assess current situation",
           "Identify obstacles",
           "Take action"
       ],
       'commitment': 0.82  # random 0.5-0.95
   }
   ```

### Personality Traits

1. **Archetype Defaults**
   - Get trait ranges from archetype
   - Detective: observation [0.7, 0.9], persistence [0.7, 0.95]

2. **Theme Modifiers**
   - Add/modify traits based on themes
   - Betrayal: distrust +[0.2, 0.4], caution +[0.15, 0.3]

3. **Value Generation**
   - Random float within range
   - Represents trait strength 0.0-1.0

4. **Manifestations**
   - Lookup behavioral examples
   - Observation → ["notices details", "watchful", "perceptive"]

### Emotional State

1. **Current Emotion Selection**
   - Weight emotions by themes
   - Revenge → high weight for "angry"
   - Redemption → high weight for "guilty"
   - Use weighted random selection

2. **Intensity**
   - Random 0.4-0.8
   - Represents emotion strength

3. **Triggers**
   - Generate based on emotion
   - Angry → ["perceived injustice", "betrayal"]

4. **Baseline Mood**
   - Random -0.3 to 0.3
   - Represents general disposition

## Stage 5: History Generation (procedural/history.py)

### Background Summary

1. **Build Narrative**
   - Start: "{name} is a {adjective} {archetype}"
   - Add theme element: "marked by {theme}"
   - Add context: "with a troubled past"
   - Add current situation: "They stand at a crossroads..."

2. **Combine Parts**
   - Join with periods
   - Create coherent 2-4 sentence summary

### Key Events

1. **Theme-Based Events**
   - Get background elements from themes
   - Betrayal: "Was betrayed by someone trusted"
   - Redemption: "Committed terrible acts in past"

2. **Event Structure**
   ```python
   {
       'event': "Was betrayed by trusted ally",
       'when': 'years ago',  # random timeframe
       'impact': "Made them distrustful and cautious",
       'related_characters': [],
       'related_qualities': {
           'trust': 'decreased',
           'perception': 'increased'
       }
   }
   ```

3. **Archetype Event**
   - Add defining event for archetype
   - Generic: "The event that made them who they are"

4. **Event Count**
   - Generate 2-5 key events
   - Cap to avoid overwhelming

### Secrets

1. **Theme-Based Secrets**
   - Betrayal: "Knows who betrayed them but hasn't revealed it"
   - Redemption: "Carries guilt over someone's death"
   - Madness: "Hears voices/sees visions"

2. **Secret Structure**
   ```python
   {
       'secret': "Hears voices no one else can hear",
       'knows': [],  # character IDs who know
       'discovery_conditions': "When they break down"
   }
   ```

3. **Role-Based Secrets**
   - Antagonist: "Has a hidden agenda"

### Narrative Hooks

1. **Theme Hooks**
   - Betrayal: "Unresolved betrayal drives actions"
   - Revenge: "On a path of vengeance"

2. **Archetype Hooks**
   - Use typical flaws
   - Detective: "Struggles with being a lone wolf"

3. **Role Hooks**
   - Protagonist: "Destined to face great challenge"

## Stage 6: Social Generation (procedural/relationships.py)

### Relationships

1. **Determine Count**
   - Random 2-5 relationships

2. **Type Selection**
   - First relationship uses role-weighted types
   - Protagonist → 40% ally, 30% family, 20% romantic
   - Antagonist → 40% enemy, 30% ally, 20% complex

3. **Quality Generation**
   ```python
   {
       'type': 'ally',
       'qualities': {
           'affection': 60 ± variation,
           'trust': 70 ± variation,
           'respect': 65 ± variation,
           'familiarity': 60 ± variation,
           'power_dynamic': 0 ± variation
       },
       'history': ["Met during shared hardship"],
       'active_context': "Working together"
   }
   ```

4. **Theme Modification**
   - Apply relationship modifiers
   - Betrayal: trust -[20, -5]

### Reputation

1. **Faction Selection**
   - Get genre-specific factions
   - Noir: "The Police", "The Mob", "High Society"
   - Select 1-3 factions

2. **Standing Calculation**
   - Base: role-dependent (-30 to +60)
   - Theme modifiers
   - Corruption + Law faction → -20
   - Justice + Law faction → +20

3. **Reputation Aspects**
   - Derive from archetype
   - Detective: "investigative skills"
   - Knight: "combat prowess"

### Social Roles

1. **Role-Based Positions**
   - Protagonist: hero, champion, protector
   - Antagonist: villain, schemer, threat

2. **Genre Roles**
   - Cyberpunk: runner, corpo, street kid
   - Fantasy: guild member, wanderer

## Stage 7: Context Injection (generator.py)

### Lorebook Entry

1. **Extract Key Information**
   - Name, archetype, essence
   - Top 3 personality traits
   - Primary goal (first desire)
   - First secret (if any)
   - Background summary

2. **Compile Entry**
   ```
   {Name} is {essence}.
   Key traits: {traits}.
   Primary goal: {goal}.
   Secret: {secret}.
   {background_summary}
   ```

3. **Trim to Budget**
   - Target: ~150 tokens (600 characters)
   - Truncate if needed with "..."

4. **Activation Keywords**
   - Character name (lowercase)
   - Archetype
   - Genre tags

## Stage 8: Coherence Validation (coherence/validator.py)

### Incompatible Traits Check

1. **Define Incompatibilities**
   ```python
   [
       ('honor', 'deceit', 0.3),
       ('courage', 'cowardice', 0.4),
       ('compassion', 'ruthlessness', 0.3)
   ]
   ```

2. **Check Combinations**
   - If both traits > threshold: incompatible
   - Flag as issue

3. **Fix**
   - Reduce second trait to ≤ threshold

### Quality Correlation Check

1. **Define Correlations**
   ```python
   [
       ('intelligence', 'knowledge', 0.6),
       ('strength', 'combat', 0.5),
       ('perception', 'investigation', 0.6)
   ]
   ```

2. **Check Alignment**
   - High attribute (>75) + low skill (<40): mismatch
   - Low attribute (<30) + high skill (>70): mismatch

3. **Fix**
   - Adjust lower value toward higher value

### Theme Consistency Check

1. **Betrayal Theme**
   - High trust (>0.7): inconsistent
   - Low distrust (<0.3): inconsistent

2. **Redemption Theme**
   - Low guilt (<0.3): inconsistent

3. **Revenge Theme**
   - Low anger (<0.4): inconsistent

4. **Fix**
   - Adjust traits to match theme expectations

### Narrative Logic Check

1. **Antagonist**
   - Should have conflict-oriented desires
   - Check for: destroy, defeat, control in goals

2. **Protagonist**
   - Should have heroic desires
   - Check for: save, protect, overcome in goals

3. **Fix**
   - Add appropriate desires if missing

## Randomization Techniques

### Gaussian Distribution
```python
def gaussian_in_range(min_val, max_val, mean=None, std_dev=None):
    if mean is None:
        mean = (min_val + max_val) / 2
    if std_dev is None:
        std_dev = (max_val - min_val) / 6

    value = random.gauss(mean, std_dev)
    return clamp(value, min_val, max_val)
```

**Why:** Produces natural clustering around expected values while allowing variation.

### Weighted Selection
```python
def weighted_choice(choices):
    items, weights = zip(*choices)
    return random.choices(items, weights=weights, k=1)[0]
```

**Why:** Allows probabilistic selection with different likelihoods.

### Bias Modes
```python
def random_in_range(min_val, max_val, bias='normal'):
    if bias == 'low':
        return min_val + (max_val - min_val) * (random.random() ** 2)
    elif bias == 'high':
        return min_val + (max_val - min_val) * (1 - (1 - random.random()) ** 2)
```

**Why:** Allows skewing distributions toward extremes when needed.

## Template System

Templates use JSON for easy extension. Each template type serves a specific purpose:

### Archetype Template
```json
{
  "essence_template": "A {adjective} knight bound by {motivation}",
  "adjective_options": ["noble", "fallen", "wandering"],
  "motivation_options": ["honor", "duty", "vengeance"],
  "attributes": {
    "strength": [60, 90],
    "charisma": [40, 70]
  },
  "skills": {
    "combat": [70, 95]
  },
  "personality_defaults": {
    "honor": [0.6, 0.9]
  },
  "typical_flaws": ["rigid thinking", "stubborn pride"]
}
```

**Use:** Defines character class expectations and value ranges.

### Theme Template
```json
{
  "keywords": ["betrayal", "betray", "traitor"],
  "attribute_modifiers": {
    "trust": [-30, -10]
  },
  "personality_modifiers": {
    "distrust": [0.2, 0.4]
  },
  "belief_templates": [
    "Trust must be earned, never given freely"
  ],
  "desire_templates": [
    {
      "goal": "Never be betrayed again",
      "type": "avoidance",
      "priority": [7, 9]
    }
  ]
}
```

**Use:** Modifies characters to fit narrative themes.

## Performance Optimization

1. **Template Caching**
   - Load JSON templates once at initialization
   - Reuse for all generations

2. **Lazy Computation**
   - Generate only requested fields
   - Skip optional enhancements if not needed

3. **Efficient Random Selection**
   - Use weighted random instead of sorting
   - Pre-compile regex patterns

4. **Memory Management**
   - Use generators for large iterations
   - Clear intermediate data structures

## Error Handling

1. **Graceful Degradation**
   - If Markov fails → use fallback database
   - If archetype not found → use generic default
   - If LLM unavailable → skip enhancement

2. **Validation Recovery**
   - Coherence issues → automatic fixes
   - Schema violations → logged but allow generation
   - Missing data → fill with defaults

## Extensibility

The system is designed for easy extension:

1. **New Genres**: Add to genres.json
2. **New Archetypes**: Add to archetypes.json under genre
3. **New Themes**: Add to themes.json
4. **New Name Styles**: Add Markov training data
5. **New Validators**: Add to coherence/validator.py

All extensions follow the same pattern: define in JSON templates, system automatically integrates.
