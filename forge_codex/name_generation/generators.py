"""
Entity-specific name generators.
Combines Markov, template, and modification techniques for each entity type.
"""

import random
from typing import List, Dict, Tuple
from .markov import generate_markov_names
from .template import generate_template_name
from .modifications import apply_modifications


def count_syllables(word: str, vowels: List[str]) -> int:
    """
    Simple vowel-counting syllable counter.

    Args:
        word: Word to count syllables in
        vowels: List of vowel characters

    Returns:
        Number of syllables
    """
    count = 0
    prev_was_vowel = False

    for char in word.lower():
        is_vowel = char in vowels
        if is_vowel and not prev_was_vowel:
            count += 1
        prev_was_vowel = is_vowel

    return max(1, count)


def check_syllable_range(name: str, syllable_range: str, vowels: List[str]) -> bool:
    """
    Check if name falls within syllable range (e.g., "2-3").

    Args:
        name: Name to check
        syllable_range: Range like "2-3" or "2"
        vowels: List of vowel characters

    Returns:
        True if name is within range
    """
    syllables = count_syllables(name, vowels)

    if '-' in syllable_range:
        min_syl, max_syl = map(int, syllable_range.split('-'))
        return min_syl <= syllables <= max_syl
    else:
        target_syl = int(syllable_range)
        return syllables == target_syl


def generate_character_name(cultural_rules: Dict) -> Tuple[str, str]:
    """
    Generate a character name using cultural rules.

    Args:
        cultural_rules: Cultural rule set dict

    Returns:
        Tuple of (name, method) where method describes how it was generated
    """
    example_names = cultural_rules.get('example_names', [])
    phonetic_inv = cultural_rules.get('phonetic_inventory', {})
    mod_techniques = cultural_rules.get('modification_techniques', {})
    naming_conv = cultural_rules.get('naming_conventions', {}).get('character', {})

    vowels = phonetic_inv.get('vowels', ['a', 'e', 'i', 'o', 'u'])
    syllable_range = naming_conv.get('syllables', '2-3')
    suffix = naming_conv.get('suffix', '')

    max_attempts = 20

    for attempt in range(max_attempts):
        # Choose generation method (70% Markov, 30% template)
        if example_names and random.random() < 0.7:
            # Markov generation
            candidates = generate_markov_names(example_names, count=1)
            if candidates:
                base = candidates[0].lower()
                method = "Markov"
            else:
                # Fallback to template
                base = generate_template_name(phonetic_inv, cultural_rules.get('syllable_structure', 'CVC'))
                method = "Template"
        else:
            # Template generation
            base = generate_template_name(phonetic_inv, cultural_rules.get('syllable_structure', 'CVC'))
            method = "Template"

        # Apply modifications
        modified = apply_modifications(base, mod_techniques, phonetic_inv)

        # Add suffix if specified
        name = modified + suffix

        # Check syllable count
        if check_syllable_range(name, syllable_range, vowels):
            return name.capitalize(), f"{method} + modifications + suffix"

    # If we failed to generate within syllable range, return best attempt
    if example_names:
        markov_results = generate_markov_names(example_names, count=1)
        base = markov_results[0] if markov_results else "Unnamed"
    else:
        base = "Unnamed"
    return (base + suffix).capitalize(), "Fallback"


def generate_multiple_character_names(cultural_rules: Dict, count: int = 5) -> List[Tuple[str, str]]:
    """
    Generate multiple character name options.

    Args:
        cultural_rules: Cultural rule set dict
        count: Number of names to generate

    Returns:
        List of (name, method) tuples
    """
    names = []
    seen = set()

    # Add a few pure Markov options
    markov_names = generate_markov_names(cultural_rules.get('example_names', []), count=count // 2)
    for name in markov_names:
        if name not in seen:
            names.append((name, "Pure Markov"))
            seen.add(name)

    # Fill the rest with modified names
    while len(names) < count:
        name, method = generate_character_name(cultural_rules)
        if name not in seen:
            names.append((name, method))
            seen.add(name)

    return names[:count]


def check_name_collision(new_name: str, existing_names: List[str], threshold: int = 2) -> Tuple[bool, str]:
    """
    Check if new name is too similar to existing names using simple string distance.

    Args:
        new_name: Name to check
        existing_names: List of existing names
        threshold: Minimum edit distance (lower = more strict)

    Returns:
        Tuple of (is_collision, similar_name)
    """
    # Simple check - exact match or very similar
    new_lower = new_name.lower()

    for existing in existing_names:
        existing_lower = existing.lower()

        # Exact match
        if new_lower == existing_lower:
            return True, existing

        # Very similar (simple Levenshtein approximation)
        if simple_distance(new_lower, existing_lower) <= threshold:
            return True, existing

    return False, ""


def simple_distance(s1: str, s2: str) -> int:
    """
    Simple Levenshtein distance calculation.

    Args:
        s1: First string
        s2: Second string

    Returns:
        Edit distance
    """
    if len(s1) < len(s2):
        return simple_distance(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)

    for i, c1 in enumerate(s1):
        current_row = [i + 1]

        for j, c2 in enumerate(s2):
            # Cost of insertions, deletions, or substitutions
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)

            current_row.append(min(insertions, deletions, substitutions))

        previous_row = current_row

    return previous_row[-1]


def generate_location_name(cultural_rules: Dict, descriptor: str = None) -> str:
    """
    Generate a location name.

    Args:
        cultural_rules: Cultural rule set dict
        descriptor: Optional descriptor (e.g., "Iron", "High")

    Returns:
        Generated location name
    """
    example_names = cultural_rules.get('example_names', [])
    phonetic_inv = cultural_rules.get('phonetic_inventory', {})
    mod_techniques = cultural_rules.get('modification_techniques', {})
    naming_conv = cultural_rules.get('naming_conventions', {}).get('location', {})
    themes = cultural_rules.get('themes', [])

    suffix = naming_conv.get('suffix', '-ar')

    # Generate base name
    if example_names:
        candidates = generate_markov_names(example_names, count=1)
        base = candidates[0].lower() if candidates else generate_template_name(phonetic_inv, 'CVC')
    else:
        base = generate_template_name(phonetic_inv, cultural_rules.get('syllable_structure', 'CVC'))

    # Apply modifications
    modified = apply_modifications(base, mod_techniques, phonetic_inv)

    # Choose descriptor from themes if not provided
    if not descriptor and themes:
        descriptor = random.choice(themes).capitalize()

    # Build name
    if descriptor:
        name = f"{descriptor}-{modified.capitalize()}{suffix}"
    else:
        name = f"{modified.capitalize()}{suffix}"

    return name


def generate_material_name(cultural_rules: Dict) -> str:
    """
    Generate a material name.

    Args:
        cultural_rules: Cultural rule set dict

    Returns:
        Generated material name
    """
    example_names = cultural_rules.get('example_names', [])
    phonetic_inv = cultural_rules.get('phonetic_inventory', {})
    mod_techniques = cultural_rules.get('modification_techniques', {})

    # Generate base
    if example_names:
        candidates = generate_markov_names(example_names, count=1)
        base = candidates[0].lower() if candidates else generate_template_name(phonetic_inv, 'CVC')
    else:
        base = generate_template_name(phonetic_inv, cultural_rules.get('syllable_structure', 'CVC'))

    # Apply modifications
    modified = apply_modifications(base, mod_techniques, phonetic_inv)

    # Add material suffix
    suffixes = ['-ite', '-ium', '-steel', '-iron', '-stone']
    suffix = random.choice(suffixes)

    return (modified.capitalize() + suffix)


def generate_creature_name(cultural_rules: Dict, habitat: str = None) -> str:
    """
    Generate a creature name.

    Args:
        cultural_rules: Cultural rule set dict
        habitat: Optional habitat descriptor

    Returns:
        Generated creature name
    """
    example_names = cultural_rules.get('example_names', [])
    phonetic_inv = cultural_rules.get('phonetic_inventory', {})
    mod_techniques = cultural_rules.get('modification_techniques', {})

    # Generate base
    if example_names:
        candidates = generate_markov_names(example_names, count=1)
        base = candidates[0] if candidates else generate_template_name(phonetic_inv, 'CVC').capitalize()
    else:
        base = generate_template_name(phonetic_inv, cultural_rules.get('syllable_structure', 'CVC')).capitalize()

    # 50% chance to add habitat prefix
    if habitat and random.random() < 0.5:
        return f"{habitat}-{base}"
    else:
        # Add creature suffix
        suffixes = ['drake', 'beast', 'stalker', 'spawn', 'wyrm', 'hound']
        return base + random.choice(suffixes)


def generate_faction_name(cultural_rules: Dict) -> str:
    """
    Generate a faction name.

    Args:
        cultural_rules: Cultural rule set dict

    Returns:
        Generated faction name
    """
    example_names = cultural_rules.get('example_names', [])
    phonetic_inv = cultural_rules.get('phonetic_inventory', {})
    themes = cultural_rules.get('themes', [])

    # Generate base
    if example_names:
        candidates = generate_markov_names(example_names, count=1)
        base = candidates[0].capitalize() if candidates else generate_template_name(phonetic_inv, 'CVC').capitalize()
    else:
        base = generate_template_name(phonetic_inv, cultural_rules.get('syllable_structure', 'CVC')).capitalize()

    # Add faction descriptor
    descriptors = ['Order', 'Guild', 'Covenant', 'Circle', 'Brotherhood', 'Alliance', 'Syndicate', 'Clan']

    # Sometimes use theme prefix
    if themes and random.random() < 0.4:
        theme = random.choice(themes).capitalize()
        return f"{theme} {random.choice(descriptors)}"
    else:
        return f"{base} {random.choice(descriptors)}"


def generate_concept_name(cultural_rules: Dict) -> str:
    """
    Generate a concept name.

    Args:
        cultural_rules: Cultural rule set dict

    Returns:
        Generated concept name
    """
    example_names = cultural_rules.get('example_names', [])
    phonetic_inv = cultural_rules.get('phonetic_inventory', {})
    themes = cultural_rules.get('themes', [])

    # Generate base
    if example_names:
        candidates = generate_markov_names(example_names, count=1)
        base = candidates[0].capitalize() if candidates else generate_template_name(phonetic_inv, 'CVC').capitalize()
    else:
        base = generate_template_name(phonetic_inv, cultural_rules.get('syllable_structure', 'CVC')).capitalize()

    # Concepts often have "The" prefix
    if random.random() < 0.6:
        return f"The {base}"
    else:
        return base


def generate_event_name(cultural_rules: Dict) -> str:
    """
    Generate an event name.

    Args:
        cultural_rules: Cultural rule set dict

    Returns:
        Generated event name
    """
    example_names = cultural_rules.get('example_names', [])
    phonetic_inv = cultural_rules.get('phonetic_inventory', {})
    themes = cultural_rules.get('themes', [])

    # Generate base
    if example_names:
        candidates = generate_markov_names(example_names, count=1)
        base = candidates[0].capitalize() if candidates else generate_template_name(phonetic_inv, 'CVC').capitalize()
    else:
        base = generate_template_name(phonetic_inv, cultural_rules.get('syllable_structure', 'CVC')).capitalize()

    # Events often have descriptive prefixes
    event_types = ['Battle', 'Siege', 'Fall', 'Rise', 'War', 'Treaty', 'Founding', 'Destruction']

    return f"{random.choice(event_types)} of {base}"


def generate_name_for_entity_type(cultural_rules: Dict, entity_type: str, **kwargs) -> str:
    """
    Generate a name for any entity type.

    Args:
        cultural_rules: Cultural rule set dict
        entity_type: Type of entity
        **kwargs: Additional parameters for specific generators

    Returns:
        Generated name
    """
    generators = {
        'character': lambda: generate_character_name(cultural_rules)[0],
        'location': lambda: generate_location_name(cultural_rules, kwargs.get('descriptor')),
        'material': lambda: generate_material_name(cultural_rules),
        'creature': lambda: generate_creature_name(cultural_rules, kwargs.get('habitat')),
        'faction': lambda: generate_faction_name(cultural_rules),
        'concept': lambda: generate_concept_name(cultural_rules),
        'event': lambda: generate_event_name(cultural_rules),
    }

    generator = generators.get(entity_type, lambda: "Unnamed")
    return generator()


def generate_multiple_names_for_entity(cultural_rules: Dict, entity_type: str, count: int = 5, **kwargs) -> List[Tuple[str, str]]:
    """
    Generate multiple name options for any entity type.

    Args:
        cultural_rules: Cultural rule set dict
        entity_type: Type of entity ('character', 'location', 'material', 'creature', 'faction', 'concept', 'event')
        count: Number of names to generate
        **kwargs: Additional parameters for specific generators

    Returns:
        List of (name, method) tuples
    """
    # For characters, use the existing detailed function
    if entity_type == 'character':
        return generate_multiple_character_names(cultural_rules, count)

    names = []
    seen = set()

    # Map entity types to their generation methods
    entity_type_labels = {
        'location': 'Location pattern',
        'material': 'Material pattern',
        'creature': 'Creature pattern',
        'faction': 'Faction pattern',
        'concept': 'Concept pattern',
        'event': 'Event pattern',
    }

    method_label = entity_type_labels.get(entity_type, 'Generated')

    # Generate unique names
    max_attempts = count * 3
    attempts = 0

    while len(names) < count and attempts < max_attempts:
        attempts += 1
        name = generate_name_for_entity_type(cultural_rules, entity_type, **kwargs)

        if name not in seen:
            names.append((name, method_label))
            seen.add(name)

    # If we didn't get enough unique names, pad with variations
    while len(names) < count:
        name = generate_name_for_entity_type(cultural_rules, entity_type, **kwargs)
        names.append((name, method_label))
        if len(names) >= count:
            break

    return names[:count]
