"""
Story Validator CLI
Validates story structure, references, and consistency.

Usage:
    python -m tools.story_validator <story_id>
    python -m tools.story_validator --all
"""

import sys
import yaml
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Set, Tuple


class StoryValidator:
    """Validates story structure and content."""

    def __init__(self, stories_path: str = "data/stories"):
        self.stories_path = Path(stories_path)
        self.errors = []
        self.warnings = []
        self.info = []

    def validate_story(self, story_id: str) -> bool:
        """
        Validate a story and report issues.

        Args:
            story_id: Story identifier (directory name)

        Returns:
            True if validation passed (no errors)
        """
        print(f"\n{'='*60}")
        print(f"VALIDATING STORY: {story_id}")
        print(f"{'='*60}\n")

        self.errors = []
        self.warnings = []
        self.info = []

        story_dir = self.stories_path / story_id

        # Check if story exists
        if not story_dir.exists():
            self.errors.append(f"Story directory not found: {story_dir}")
            self._print_results()
            return False

        # Load story components
        try:
            metadata = self._load_metadata(story_dir)
            scenes = self._load_scenes(story_dir)

            self.info.append(f"Loaded {len(scenes)} scenes from {story_dir.name}")

            # Run validation checks
            self._validate_scene_references(scenes)
            self._validate_state_flags(scenes)
            self._validate_dead_ends(scenes)
            self._validate_skill_checks(scenes)
            self._validate_reachability(scenes)
            self._validate_multiverse_checks(scenes)

        except Exception as e:
            self.errors.append(f"Failed to load story: {e}")

        # Print results
        self._print_results()

        return len(self.errors) == 0

    def _load_metadata(self, story_dir: Path) -> Dict:
        """Load story metadata."""
        metadata_file = story_dir / 'metadata.yaml'

        if not metadata_file.exists():
            self.errors.append(f"Missing metadata.yaml in {story_dir.name}")
            return {}

        with open(metadata_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def _load_scenes(self, story_dir: Path) -> List[Dict]:
        """Load all scene files from story directory."""
        scenes = []
        scenes_dir = story_dir / 'scenes'

        if not scenes_dir.exists():
            self.errors.append(f"Missing scenes/ directory in {story_dir.name}")
            return scenes

        # Load from act directories
        for act_dir in sorted(scenes_dir.iterdir()):
            if act_dir.is_dir():
                for scene_file in sorted(act_dir.glob('*.yaml')):
                    try:
                        with open(scene_file, 'r', encoding='utf-8') as f:
                            scene_data = yaml.safe_load(f)
                            scene_data['_source_file'] = scene_file.name
                            scene_data['_act'] = act_dir.name
                            scenes.append(scene_data)
                    except Exception as e:
                        self.errors.append(f"Failed to load {scene_file.name}: {e}")

        return scenes

    def _validate_scene_references(self, scenes: List[Dict]):
        """Validate that all goto references point to existing scenes."""
        print("Checking scene references...")

        scene_ids = {scene['id'] for scene in scenes}
        referenced_scenes = set()

        for scene in scenes:
            options = scene.get('options', [])

            for option in options:
                goto = option.get('goto')

                if goto:
                    referenced_scenes.add(goto)

                    if goto not in scene_ids:
                        self.errors.append(
                            f"Scene '{scene['id']}' [{scene.get('_source_file')}] "
                            f"references non-existent scene '{goto}' in option '{option.get('id', 'unnamed')}'"
                        )

                # Check skill check branches
                skill_check = option.get('skill_check', {})
                if skill_check:
                    for branch in ['on_success', 'on_failure']:
                        target = skill_check.get(branch)
                        if target and target not in scene_ids:
                            self.errors.append(
                                f"Scene '{scene['id']}' [{scene.get('_source_file')}] "
                                f"skill check references non-existent scene '{target}' in {branch}"
                            )

        print(f"  Found {len(scene_ids)} scenes, {len(referenced_scenes)} referenced")

    def _validate_state_flags(self, scenes: List[Dict]):
        """Validate state flag consistency."""
        print("Checking state flags...")

        flags_set = defaultdict(list)  # flag -> scenes that set it
        flags_checked = defaultdict(list)  # flag -> scenes that check it

        for scene in scenes:
            # Collect flags from state_changes
            state_changes = scene.get('state_changes', {})
            for flag in state_changes.keys():
                flags_set[flag].append(scene['id'])

            # Collect flags from option requirements
            options = scene.get('options', [])
            for option in options:
                requirements = option.get('requirements', {})
                if 'flag' in requirements:
                    flag = requirements['flag']
                    flags_checked[flag].append(scene['id'])

        # Check for flags that are set but never checked
        for flag, scenes_setting in flags_set.items():
            if flag not in flags_checked:
                self.warnings.append(
                    f"Flag '{flag}' is set in {len(scenes_setting)} scene(s) but never checked"
                )

        # Check for flags that are checked but never set
        for flag, scenes_checking in flags_checked.items():
            if flag not in flags_set:
                self.warnings.append(
                    f"Flag '{flag}' is checked in {len(scenes_checking)} scene(s) but never set"
                )

        print(f"  Flags set: {len(flags_set)}, Flags checked: {len(flags_checked)}")

    def _validate_dead_ends(self, scenes: List[Dict]):
        """Check for scenes with no options (dead ends)."""
        print("Checking for dead ends...")

        dead_ends = []

        for scene in scenes:
            options = scene.get('options', [])

            # Scene has no options and isn't marked as story_complete
            if not options and not scene.get('story_complete'):
                dead_ends.append(scene['id'])
                self.warnings.append(
                    f"Scene '{scene['id']}' [{scene.get('_source_file')}] "
                    f"has no options and is not marked as story_complete (potential dead end)"
                )

        print(f"  Found {len(dead_ends)} potential dead ends")

    def _validate_skill_checks(self, scenes: List[Dict]):
        """Validate skill checks reference valid skills."""
        print("Checking skill checks...")

        # D&D 5e standard skills
        valid_skills = {
            'athletics', 'acrobatics', 'sleight_of_hand', 'stealth',
            'arcana', 'history', 'investigation', 'nature', 'religion',
            'animal_handling', 'insight', 'medicine', 'perception', 'survival',
            'deception', 'intimidation', 'performance', 'persuasion'
        }

        skill_check_count = 0

        for scene in scenes:
            options = scene.get('options', [])

            for option in options:
                skill_check = option.get('skill_check')

                if skill_check:
                    skill_check_count += 1
                    skills = skill_check.get('skills', [])

                    for skill in skills:
                        if skill not in valid_skills:
                            self.errors.append(
                                f"Scene '{scene['id']}' [{scene.get('_source_file')}] "
                                f"references invalid skill '{skill}'"
                            )

                    # Check DC is reasonable (5-30)
                    dc = skill_check.get('dc')
                    if dc and (dc < 5 or dc > 30):
                        self.warnings.append(
                            f"Scene '{scene['id']}' [{scene.get('_source_file')}] "
                            f"has unusual DC value: {dc} (expected 5-30)"
                        )

        print(f"  Validated {skill_check_count} skill checks")

    def _validate_reachability(self, scenes: List[Dict]):
        """Check for unreachable scenes."""
        print("Checking scene reachability...")

        if not scenes:
            return

        # Build graph of scene connections
        scene_ids = {scene['id'] for scene in scenes}
        reachable = set()

        # Start from first scene
        first_scene = scenes[0]['id']
        to_visit = [first_scene]

        while to_visit:
            current = to_visit.pop()
            if current in reachable:
                continue

            reachable.add(current)

            # Find scene
            scene = next((s for s in scenes if s['id'] == current), None)
            if not scene:
                continue

            # Add all reachable scenes from options
            options = scene.get('options', [])
            for option in options:
                goto = option.get('goto')
                if goto and goto not in reachable:
                    to_visit.append(goto)

                # Check skill check branches
                skill_check = option.get('skill_check', {})
                for branch in ['on_success', 'on_failure']:
                    target = skill_check.get(branch)
                    if target and target not in reachable:
                        to_visit.append(target)

        # Find unreachable scenes
        unreachable = scene_ids - reachable

        for scene_id in unreachable:
            scene = next((s for s in scenes if s['id'] == scene_id), None)
            self.warnings.append(
                f"Scene '{scene_id}' [{scene.get('_source_file')}] is unreachable from start"
            )

        print(f"  Reachable: {len(reachable)}/{len(scene_ids)} scenes")

    def _validate_multiverse_checks(self, scenes: List[Dict]):
        """Validate multiverse check conditions."""
        print("Checking multiverse conditions...")

        multiverse_count = 0

        for scene in scenes:
            multiverse_checks = scene.get('multiverse_checks', [])

            for check in multiverse_checks:
                multiverse_count += 1

                if 'condition' not in check:
                    self.errors.append(
                        f"Scene '{scene['id']}' [{scene.get('_source_file')}] "
                        f"has multiverse check without 'condition' field"
                    )

                if 'reference_text' not in check:
                    self.warnings.append(
                        f"Scene '{scene['id']}' [{scene.get('_source_file')}] "
                        f"has multiverse check without 'reference_text'"
                    )

        print(f"  Validated {multiverse_count} multiverse checks")

    def _print_results(self):
        """Print validation results."""
        print(f"\n{'='*60}")
        print("VALIDATION RESULTS")
        print(f"{'='*60}\n")

        # Info messages
        for msg in self.info:
            print(f"[INFO] {msg}")

        # Warnings
        if self.warnings:
            print(f"\n[!] {len(self.warnings)} WARNING(S):")
            for warning in self.warnings:
                print(f"  - {warning}")

        # Errors
        if self.errors:
            print(f"\n[X] {len(self.errors)} ERROR(S):")
            for error in self.errors:
                print(f"  - {error}")

        # Summary
        print(f"\n{'='*60}")
        if self.errors:
            print("[FAILED] Validation failed with errors")
        elif self.warnings:
            print("[WARNING] Validation passed with warnings")
        else:
            print("[OK] Validation passed!")
        print(f"{'='*60}\n")


def main():
    """Main CLI entry point."""
    if len(sys.argv) < 2:
        print("Usage: python -m tools.story_validator <story_id>")
        print("       python -m tools.story_validator --all")
        print("\nExample: python -m tools.story_validator pirate_adventure")
        sys.exit(1)

    validator = StoryValidator()

    if sys.argv[1] == '--all':
        # Validate all stories
        stories_path = Path("data/stories")
        story_dirs = [d for d in stories_path.iterdir() if d.is_dir()]

        if not story_dirs:
            print("No stories found in data/stories/")
            sys.exit(1)

        results = {}
        for story_dir in story_dirs:
            passed = validator.validate_story(story_dir.name)
            results[story_dir.name] = passed

        # Print summary
        print(f"\n{'='*60}")
        print("SUMMARY")
        print(f"{'='*60}")
        for story, passed in results.items():
            status = "[OK]" if passed else "[FAILED]"
            print(f"{status} {story}")
        print(f"{'='*60}\n")

        # Exit with error if any failed
        sys.exit(0 if all(results.values()) else 1)
    else:
        # Validate single story
        story_id = sys.argv[1]
        passed = validator.validate_story(story_id)
        sys.exit(0 if passed else 1)


if __name__ == '__main__':
    main()
