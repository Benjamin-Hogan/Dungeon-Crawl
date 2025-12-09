"""
Story Migration Tool
Converts monolithic story YAML files to modular directory structure.

Usage:
    python -m tools.migrate_story data/stories/pirate_adventure.yaml
"""

import yaml
import sys
from pathlib import Path
from collections import defaultdict


def migrate_story(story_yaml_path):
    """
    Migrate a monolithic story YAML to modular structure.

    Args:
        story_yaml_path: Path to the story YAML file
    """
    story_path = Path(story_yaml_path)

    if not story_path.exists():
        print(f"Error: {story_path} not found")
        return False

    # Load the story
    print(f"Loading story from {story_path}...")
    with open(story_path, 'r', encoding='utf-8') as f:
        story_data = yaml.safe_load(f)

    story_info = story_data.get('story', {})
    story_id = story_info.get('id', story_path.stem)

    # Create target directory
    target_dir = story_path.parent / story_id.replace('_01', '')
    target_dir.mkdir(exist_ok=True)

    print(f"Creating modular structure in {target_dir}/...")

    # 1. Extract and save metadata
    metadata = {
        'story': {
            'id': story_info.get('id'),
            'title': story_info.get('title'),
            'genre': story_info.get('genre'),
            'estimated_length': story_info.get('estimated_length'),
            'trigger_conditions': story_info.get('trigger_conditions', {})
        }
    }

    metadata_path = target_dir / 'metadata.yaml'
    with open(metadata_path, 'w', encoding='utf-8') as f:
        yaml.dump(metadata, f, default_flow_style=False, sort_keys=False)
    print(f"  [OK] Created {metadata_path.name}")

    # 2. Extract multiverse impacts
    multiverse_impacts = story_info.get('multiverse_impacts', [])
    if multiverse_impacts:
        multiverse_path = target_dir / 'multiverse_impacts.yaml'
        with open(multiverse_path, 'w', encoding='utf-8') as f:
            yaml.dump({'impacts': multiverse_impacts}, f, default_flow_style=False)
        print(f"  [OK] Created {multiverse_path.name}")

    # 3. Extract state variables and skill DCs
    scenes = story_info.get('scenes', [])

    state_vars = set()
    skill_dcs = defaultdict(dict)
    npcs_mentioned = set()

    for scene in scenes:
        # Collect state changes
        if 'state_changes' in scene:
            state_vars.update(scene['state_changes'].keys())

        # Collect skill checks
        for option in scene.get('options', []):
            if 'skill_check' in option:
                skills = option['skill_check'].get('skills', [])
                dc = option['skill_check'].get('dc')
                if skills and dc:
                    for skill in skills:
                        if skill not in skill_dcs or dc not in skill_dcs[skill].values():
                            context = f"{scene['id']}"
                            skill_dcs[skill][context] = dc

        # Collect requirements
        for option in scene.get('options', []):
            if 'requirements' in option:
                if 'flag' in option['requirements']:
                    state_vars.add(option['requirements']['flag'])

    # Save state variables
    if state_vars:
        state_vars_data = {
            'flags': {var: f"Description for {var}" for var in sorted(state_vars)},
            'initial_state': {var: False for var in sorted(state_vars)}
        }
        state_vars_path = target_dir / 'state_variables.yaml'
        with open(state_vars_path, 'w', encoding='utf-8') as f:
            yaml.dump(state_vars_data, f, default_flow_style=False)
        print(f"  [OK] Created {state_vars_path.name}")

    # Save skill DCs
    if skill_dcs:
        skill_dcs_path = target_dir / 'skill_dcs.yaml'
        with open(skill_dcs_path, 'w', encoding='utf-8') as f:
            yaml.dump(dict(skill_dcs), f, default_flow_style=False)
        print(f"  [OK] Created {skill_dcs_path.name}")

    # 4. Create scene directories and individual scene files
    scenes_dir = target_dir / 'scenes'
    scenes_dir.mkdir(exist_ok=True)

    act_dirs = {
        'act1': scenes_dir / 'act1',
        'act2': scenes_dir / 'act2',
        'act3': scenes_dir / 'act3',
    }

    for act_dir in act_dirs.values():
        act_dir.mkdir(exist_ok=True)

    # Organize scenes by act (simple heuristic for now)
    scene_count = len(scenes)
    act1_count = min(10, scene_count)
    act2_count = max(0, scene_count - act1_count)

    for idx, scene in enumerate(scenes):
        # Determine act
        if idx < act1_count:
            act = 'act1'
        else:
            act = 'act2'

        scene_id = scene.get('id', f'scene_{idx}')
        scene_num = str(idx + 1).zfill(2)

        # Create scene file
        scene_filename = f"{scene_num}_{scene_id}.yaml"
        scene_path = act_dirs[act] / scene_filename

        # Clean scene data (remove story-level info)
        scene_data = {
            'id': scene.get('id'),
            'title': scene.get('title'),
            'text': scene.get('text', ''),
        }

        # Optional fields
        if 'multiverse_checks' in scene:
            scene_data['multiverse_checks'] = scene['multiverse_checks']
        if 'options' in scene:
            scene_data['options'] = scene['options']
        if 'combat' in scene:
            scene_data['combat'] = scene['combat']
        if 'natural_language' in scene:
            scene_data['natural_language'] = scene['natural_language']
        if 'state_changes' in scene:
            scene_data['state_changes'] = scene['state_changes']
        if 'rewards' in scene:
            scene_data['rewards'] = scene['rewards']
        if 'story_complete' in scene:
            scene_data['story_complete'] = scene['story_complete']
        if 'outcome' in scene:
            scene_data['outcome'] = scene['outcome']

        with open(scene_path, 'w', encoding='utf-8') as f:
            yaml.dump(scene_data, f, default_flow_style=False, allow_unicode=True)

    print(f"  [OK] Created {len(scenes)} scene files")

    # 5. Create empty NPCs file
    npcs_path = target_dir / 'npcs.yaml'
    with open(npcs_path, 'w', encoding='utf-8') as f:
        yaml.dump({'npcs': {}}, f, default_flow_style=False)
    print(f"  [OK] Created {npcs_path.name}")

    print(f"\n[OK] Migration complete!")
    print(f"\nNew structure:")
    print(f"  {target_dir.relative_to(story_path.parent)}/")
    print(f"    - metadata.yaml")
    print(f"    - state_variables.yaml")
    print(f"    - skill_dcs.yaml")
    print(f"    - npcs.yaml")
    print(f"    - scenes/")
    print(f"        - act1/ ({sum(1 for _ in act_dirs['act1'].glob('*.yaml'))} scenes)")
    print(f"        - act2/ ({sum(1 for _ in act_dirs['act2'].glob('*.yaml'))} scenes)")
    print(f"        - act3/ ({sum(1 for _ in act_dirs['act3'].glob('*.yaml'))} scenes)")

    print(f"\nOriginal file: {story_path}")
    print(f"Backup recommended before deleting!")

    return True


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python -m tools.migrate_story <story_yaml_path>")
        print("Example: python -m tools.migrate_story data/stories/pirate_adventure.yaml")
        sys.exit(1)

    story_path = sys.argv[1]
    success = migrate_story(story_path)
    sys.exit(0 if success else 1)
