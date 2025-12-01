"""
Test script for character generator
"""

import sys
import json
from character_generator import create_character

# Test prompts from requirements
test_prompts = [
    "Create a hardboiled detective for a noir mystery",
    "Generate a disgraced knight seeking redemption in a dark fantasy setting",
    "Make a rogue AI researcher for a cyberpunk corporate espionage story",
    "Create a desperate gunslinger in a revenge western",
    "Generate an occult investigator for a Lovecraftian horror game"
]

def test_single_prompt(prompt: str):
    """Test a single prompt"""
    print(f"\n{'='*80}")
    print(f"PROMPT: {prompt}")
    print('='*80)

    try:
        # Generate character
        character = create_character(prompt)

        # Display key info
        print(f"\nCharacter ID: {character.character_id}")
        print(f"Name: {character.identity.name}")
        print(f"Pronouns: {'/'.join(character.identity.pronouns)}")
        print(f"Archetype: {character.identity.archetype}")
        print(f"Essence: {character.identity.essence}")

        print(f"\nGenre Tags: {', '.join(character.generation_metadata.genre_tags)}")
        print(f"Theme Tags: {', '.join(character.generation_metadata.theme_tags)}")
        print(f"Narrative Role: {character.generation_metadata.narrative_role}")

        print(f"\nCore Attributes:")
        for attr, data in list(character.qualities.core_attributes.items())[:5]:
            print(f"  {attr}: {data['value']} ({data['category']})")

        print(f"\nTop Skills:")
        for skill, data in list(character.qualities.skills.items())[:5]:
            specialty = f" [{data.get('specialty')}]" if data.get('specialty') else ""
            print(f"  {skill}: {data['value']}{specialty}")

        print(f"\nResources:")
        for resource, data in character.qualities.resources.items():
            print(f"  {resource}: {data['current']}/{data['maximum']} (regen: {data['regeneration_rate']})")

        print(f"\nTop Personality Traits:")
        traits = character.psychology.personality_traits
        sorted_traits = sorted(traits.items(), key=lambda x: x[1].get('value', 0), reverse=True)
        for trait, data in sorted_traits[:5]:
            print(f"  {trait}: {data['value']:.2f}")

        print(f"\nBeliefs ({len(character.psychology.beliefs)}):")
        for belief in character.psychology.beliefs[:3]:
            print(f"  - {belief['statement']} (certainty: {belief['certainty']:.2f})")

        print(f"\nDesires ({len(character.psychology.desires)}):")
        for desire in character.psychology.desires[:3]:
            print(f"  [{desire['priority']}] {desire['goal']} ({desire['type']})")

        print(f"\nIntentions ({len(character.psychology.intentions)}):")
        for intention in character.psychology.intentions:
            print(f"  - {intention['plan']} (commitment: {intention['commitment']:.2f})")

        print(f"\nBackground: {character.history.background_summary}")

        print(f"\nKey Events ({len(character.history.key_events)}):")
        for event in character.history.key_events[:2]:
            print(f"  - {event['event']} ({event['when']})")
            print(f"    Impact: {event['impact']}")

        print(f"\nSecrets ({len(character.history.secrets)}):")
        for secret in character.history.secrets:
            print(f"  - {secret['secret']}")

        print(f"\nNarrative Hooks:")
        for hook in character.history.narrative_hooks:
            print(f"  - {hook}")

        print(f"\nRelationships ({len(character.social.relationships)}):")
        for rel_id, rel_data in list(character.social.relationships.items())[:2]:
            print(f"  {rel_id}: {rel_data['type']}")
            print(f"    Trust: {rel_data['qualities']['trust']}, Affection: {rel_data['qualities']['affection']}")

        print(f"\nReputation:")
        for faction, rep in character.social.reputation.items():
            print(f"  {faction}: {rep['standing']}")
            print(f"    Known for: {', '.join(rep['known_for'])}")

        print(f"\nLorebook Entry:")
        print(f"  {character.context_injection.lorebook_entry}")

        print(f"\n{'='*80}")
        print("[SUCCESS] Character generated successfully!")
        print('='*80)

        return True

    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run tests"""
    print("CHARACTER GENERATOR TEST SUITE")
    print("="*80)

    if len(sys.argv) > 1:
        # Test specific prompt
        prompt = ' '.join(sys.argv[1:])
        test_single_prompt(prompt)
    else:
        # Test all prompts
        results = []
        for i, prompt in enumerate(test_prompts, 1):
            print(f"\n\nTEST {i}/{len(test_prompts)}")
            success = test_single_prompt(prompt)
            results.append((prompt, success))

            if i < len(test_prompts):
                input("\nPress Enter to continue to next test...")

        # Summary
        print("\n\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)

        passed = sum(1 for _, success in results if success)
        failed = len(results) - passed

        for i, (prompt, success) in enumerate(results, 1):
            status = "[PASS]" if success else "[FAIL]"
            print(f"{status} - Test {i}: {prompt[:60]}...")

        print(f"\nTotal: {passed}/{len(results)} passed, {failed} failed")


if __name__ == '__main__':
    main()
