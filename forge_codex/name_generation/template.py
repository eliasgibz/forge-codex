"""
Template-based name generation.
Generates names following syllable structure patterns (CV, CVC, CVCV, etc.).
"""

import random
from typing import Dict, List


def generate_template_name(phonetic_inventory: Dict, syllable_structure: str) -> str:
    """
    Generate name following strict syllable structure.

    Args:
        phonetic_inventory: Dict with 'consonants', 'vowels', 'clusters', 'forbidden'
        syllable_structure: Pattern like "CVC", "CVCV", "CV, CVC" (comma-separated)

    Returns:
        Generated name string
    """
    consonants = phonetic_inventory.get('consonants', ['b', 'd', 'g', 'k', 'l', 'm', 'n', 'r', 's', 't'])
    vowels = phonetic_inventory.get('vowels', ['a', 'e', 'i', 'o', 'u'])
    clusters = phonetic_inventory.get('clusters', [])
    forbidden = set(phonetic_inventory.get('forbidden', []))

    # Filter out forbidden sounds
    consonants = [c for c in consonants if c not in forbidden]

    if not consonants or not vowels:
        return ""

    # Choose a random structure if multiple provided
    structures = [s.strip() for s in syllable_structure.split(',')]
    chosen_structure = random.choice(structures)

    name = ""

    i = 0
    while i < len(chosen_structure):
        char = chosen_structure[i]

        if char == 'C':
            # Consonant - maybe use cluster
            if clusters and random.random() < 0.3:
                name += random.choice(clusters)
            else:
                name += random.choice(consonants)

        elif char == 'V':
            # Vowel
            name += random.choice(vowels)

        elif char == ' ':
            # Space - skip
            pass

        i += 1

    return name


def generate_template_names(phonetic_inventory: Dict, syllable_structure: str, count: int = 5) -> List[str]:
    """
    Generate multiple template-based names.

    Args:
        phonetic_inventory: Phonetic inventory dict
        syllable_structure: Syllable structure pattern
        count: Number of names to generate

    Returns:
        List of generated names
    """
    names = []

    for _ in range(count):
        name = generate_template_name(phonetic_inventory, syllable_structure)
        if name:
            # Capitalize first letter
            names.append(name.capitalize())

    return names
