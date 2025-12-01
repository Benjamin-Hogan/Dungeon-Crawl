"""
CLI interface for character generator
"""

import argparse
import json
import sys
from pathlib import Path

from .generator import CharacterGenerator, create_character_json
from .schema import validate_character


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Generate procedural characters from natural language prompts',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m character_generator.main "Create a hardboiled detective for a noir mystery"
  python -m character_generator.main "Generate a disgraced knight seeking redemption"
  python -m character_generator.main --output character.json "Create a cyberpunk netrunner"
  python -m character_generator.main --batch prompts.txt --output-dir characters/
        """
    )

    parser.add_argument(
        'prompt',
        nargs='?',
        help='Natural language prompt for character generation'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Output file path (JSON)'
    )

    parser.add_argument(
        '--batch',
        type=str,
        help='File containing prompts (one per line) for batch generation'
    )

    parser.add_argument(
        '--output-dir',
        type=str,
        default='.',
        help='Output directory for batch generation'
    )

    parser.add_argument(
        '--no-validate',
        action='store_true',
        help='Skip coherence validation'
    )

    parser.add_argument(
        '--indent',
        type=int,
        default=2,
        help='JSON indentation (default: 2)'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Verbose output'
    )

    parser.add_argument(
        '--validate-only',
        type=str,
        help='Validate an existing character JSON file'
    )

    args = parser.parse_args()

    # Validate only mode
    if args.validate_only:
        validate_file(args.validate_only, args.verbose)
        return

    # Batch mode
    if args.batch:
        batch_generate(args.batch, args.output_dir, args.indent,
                      not args.no_validate, args.verbose)
        return

    # Single generation mode
    if not args.prompt:
        parser.print_help()
        sys.exit(1)

    single_generate(args.prompt, args.output, args.indent,
                   not args.no_validate, args.verbose)


def single_generate(prompt: str, output_path: str = None,
                   indent: int = 2, validate: bool = True, verbose: bool = False):
    """Generate a single character"""
    if verbose:
        print(f"Generating character from prompt: '{prompt}'")
        print(f"Validation: {'enabled' if validate else 'disabled'}")
        print()

    try:
        generator = CharacterGenerator()
        character = generator.generate(prompt, validate=validate)

        # Convert to JSON
        character_json = character.to_json(indent=indent)

        # Output
        if output_path:
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_text(character_json, encoding='utf-8')

            if verbose:
                print(f"Character saved to: {output_path}")
                print(f"Character ID: {character.character_id}")
                print(f"Name: {character.identity.name}")
                print(f"Archetype: {character.identity.archetype}")
                print(f"Essence: {character.identity.essence}")
        else:
            print(character_json)

    except Exception as e:
        print(f"Error generating character: {e}", file=sys.stderr)
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def batch_generate(batch_file: str, output_dir: str, indent: int = 2,
                  validate: bool = True, verbose: bool = False):
    """Generate characters from batch file"""
    try:
        # Read prompts
        prompts_path = Path(batch_file)
        if not prompts_path.exists():
            print(f"Error: Batch file not found: {batch_file}", file=sys.stderr)
            sys.exit(1)

        prompts = prompts_path.read_text(encoding='utf-8').strip().split('\n')
        prompts = [p.strip() for p in prompts if p.strip()]

        if not prompts:
            print("Error: No prompts found in batch file", file=sys.stderr)
            sys.exit(1)

        if verbose:
            print(f"Loaded {len(prompts)} prompts from {batch_file}")
            print(f"Output directory: {output_dir}")
            print(f"Validation: {'enabled' if validate else 'disabled'}")
            print()

        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Generate characters
        generator = CharacterGenerator()

        for i, prompt in enumerate(prompts, 1):
            if verbose:
                print(f"[{i}/{len(prompts)}] Generating: {prompt[:60]}...")

            try:
                character = generator.generate(prompt, validate=validate)

                # Save to file
                filename = f"character_{character.character_id}.json"
                output_file = output_path / filename

                character_json = character.to_json(indent=indent)
                output_file.write_text(character_json, encoding='utf-8')

                if verbose:
                    print(f"  → Saved: {filename}")
                    print(f"     Name: {character.identity.name}")
                    print()

            except Exception as e:
                print(f"  × Error: {e}", file=sys.stderr)
                if verbose:
                    import traceback
                    traceback.print_exc()

        if verbose:
            print(f"Batch generation complete. {len(prompts)} characters generated.")

    except Exception as e:
        print(f"Error in batch generation: {e}", file=sys.stderr)
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def validate_file(file_path: str, verbose: bool = False):
    """Validate an existing character file"""
    try:
        # Load file
        path = Path(file_path)
        if not path.exists():
            print(f"Error: File not found: {file_path}", file=sys.stderr)
            sys.exit(1)

        character_json = path.read_text(encoding='utf-8')
        character_data = json.loads(character_json)

        # Reconstruct character
        from .schema import Character
        character = Character.from_dict(character_data)

        # Validate
        is_valid, errors = validate_character(character)

        if is_valid:
            print(f"✓ Character is valid: {file_path}")
            if verbose:
                print(f"  Name: {character.identity.name}")
                print(f"  ID: {character.character_id}")
                print(f"  Archetype: {character.identity.archetype}")
        else:
            print(f"× Character has errors: {file_path}")
            for error in errors:
                print(f"  - {error}")
            sys.exit(1)

    except Exception as e:
        print(f"Error validating file: {e}", file=sys.stderr)
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
