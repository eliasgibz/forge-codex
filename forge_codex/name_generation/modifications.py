"""
Name modification pipeline.
Applies sound shifts, vowel drift, gemination, and other phonological changes.
"""

import random
from typing import Dict


def apply_sound_shifts(name: str, sound_shifts: Dict[str, str]) -> str:
    """
    Apply sound shift rules (e.g., s -> sh, k -> kh).

    Args:
        name: Name to modify
        sound_shifts: Dict mapping old sound to new sound

    Returns:
        Modified name
    """
    for old, new in sound_shifts.items():
        name = name.replace(old, new)

    return name


def apply_vowel_drift(name: str, vowel_drift: Dict) -> str:
    """
    Apply vowel drift rules (e.g., lengthen final vowels).

    Args:
        name: Name to modify
        vowel_drift: Dict with drift rules

    Returns:
        Modified name
    """
    if not name:
        return name

    # Handle final vowel lengthening
    if 'final_a' in vowel_drift and name.endswith('a'):
        name = name[:-1] + vowel_drift['final_a']

    if 'final_i' in vowel_drift and name.endswith('i'):
        name = name[:-1] + vowel_drift['final_i']

    if 'final_e' in vowel_drift and name.endswith('e'):
        name = name[:-1] + vowel_drift['final_e']

    if 'final_o' in vowel_drift and name.endswith('o'):
        name = name[:-1] + vowel_drift['final_o']

    if 'final_u' in vowel_drift and name.endswith('u'):
        name = name[:-1] + vowel_drift['final_u']

    return name


def apply_gemination(name: str, phonetic_inventory: Dict) -> str:
    """
    Apply consonant gemination (doubling).

    Args:
        name: Name to modify
        phonetic_inventory: Dict with consonants list

    Returns:
        Modified name with possible geminated consonant
    """
    if not name or len(name) < 2:
        return name

    consonants = phonetic_inventory.get('consonants', [])
    vowels = set(phonetic_inventory.get('vowels', ['a', 'e', 'i', 'o', 'u']))

    # Find consonants in the name
    name_consonants = [c for c in name.lower() if c in consonants and c not in vowels]

    if not name_consonants:
        return name

    # 20% chance to geminate a consonant
    if random.random() < 0.2:
        target = random.choice(name_consonants)
        pos = name.lower().find(target)

        if pos != -1 and pos < len(name) - 1:
            # Double the consonant
            name = name[:pos + 1] + name[pos] + name[pos + 1:]

    return name


def apply_consonant_softening(name: str) -> str:
    """
    Apply consonant softening (hard consonants become soft).

    Args:
        name: Name to modify

    Returns:
        Modified name with softened consonants
    """
    # Common softening patterns
    softenings = {
        'k': 'g',
        'p': 'b',
        't': 'd',
        'kh': 'gh'
    }

    # Apply softening to middle consonants (20% chance)
    if len(name) > 2 and random.random() < 0.2:
        for hard, soft in softenings.items():
            if hard in name[1:-1]:  # Not at start or end
                name = name.replace(hard, soft, 1)
                break

    return name


def apply_modifications(name: str, modification_rules: Dict, phonetic_inventory: Dict = None) -> str:
    """
    Apply all modification rules to a name.

    Args:
        name: Name to modify
        modification_rules: Dict with modification rules
        phonetic_inventory: Optional phonetic inventory for gemination

    Returns:
        Modified name
    """
    if not name:
        return name

    # Apply sound shifts
    if 'sound_shifts' in modification_rules and modification_rules['sound_shifts']:
        name = apply_sound_shifts(name, modification_rules['sound_shifts'])

    # Apply vowel drift
    if 'vowel_drift' in modification_rules and modification_rules['vowel_drift']:
        name = apply_vowel_drift(name, modification_rules['vowel_drift'])

    # Apply gemination
    if modification_rules.get('gemination') and phonetic_inventory:
        name = apply_gemination(name, phonetic_inventory)

    # Apply consonant softening
    if modification_rules.get('consonant_softening'):
        name = apply_consonant_softening(name)

    return name
