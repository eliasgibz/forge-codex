#!/usr/bin/env python3
"""
Test script to verify name generation works for all entity types.
"""

from forge_codex.database.schema import Database
from forge_codex.database.models import DatabaseModels
from forge_codex.name_generation.generators import generate_multiple_names_for_entity

def test_name_generation():
    """Test name generation for all entity types."""
    print("Testing name generation for all entity types...")
    print("=" * 70)

    # Initialize database
    db = Database()
    db.initialize_database()
    models = DatabaseModels(db.conn)

    # Get cultural rules
    cultural_rules = models.cultural_rules.get_all()
    if not cultural_rules:
        print("ERROR: No cultural rules found in database!")
        return

    # Use the first cultural rule for testing
    rule = cultural_rules[0]
    print(f"\nUsing cultural rule: {rule['name']}")
    print("=" * 70)

    # Test each entity type
    entity_types = ['character', 'location', 'material', 'creature', 'faction', 'concept', 'event']

    for entity_type in entity_types:
        print(f"\n{entity_type.upper()}:")
        print("-" * 70)
        try:
            # Generate 5 names
            names = generate_multiple_names_for_entity(rule, entity_type, count=5)
            for i, (name, method) in enumerate(names, 1):
                print(f"  {i}. {name:30s} ({method})")
        except Exception as e:
            print(f"  ERROR: {str(e)}")

    print("\n" + "=" * 70)
    print("Testing multiple consecutive generations (20 times)...")
    print("=" * 70)

    try:
        for i in range(20):
            names = generate_multiple_names_for_entity(rule, 'material', count=5)
            if (i + 1) % 5 == 0:
                print(f"  Generation #{i+1}: Success - Generated {len(names)} names")
        print("  ✓ All 20 consecutive generations succeeded!")
    except Exception as e:
        print(f"  ✗ Failed at generation: {str(e)}")

    db.close()
    print("\nAll tests completed!")


if __name__ == "__main__":
    test_name_generation()
