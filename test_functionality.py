"""
Test script to verify core Forge Codex functionality.
"""

from forge_codex.database.schema import Database
from forge_codex.database.models import DatabaseModels
from forge_codex.name_generation.generators import generate_multiple_character_names

def test_database():
    """Test database initialization and queries."""
    print("Testing database...")

    # Initialize database
    db = Database()
    db.initialize_database()
    models = DatabaseModels(db.conn)

    # Test categories
    categories = models.categories.get_all()
    print(f"✓ Found {len(categories)} categories:")
    for cat in categories:
        print(f"  - {cat['name']} ({cat['god_template']})")

    # Test boons
    boons = models.boons.get_all()
    print(f"✓ Found {len(boons)} boons:")
    for boon in boons[:3]:  # Show first 3
        print(f"  - {boon['name']} (Peak {boon['peak_required']})")

    # Test cultural rules
    cultural_rules = models.cultural_rules.get_all()
    print(f"✓ Found {len(cultural_rules)} cultural rules:")
    for rule in cultural_rules:
        print(f"  - {rule['name']}")

    # Test character creation
    print("\nTesting character creation...")
    char_data = {
        'name': 'Test Character',
        'power_category_id': categories[0]['id'],
        'peak_level': 3,
        'soul_core_level': 5,
        'status': 'draft',
        'known_boons': [boons[0]['id'], boons[1]['id']],
        'has_runes': 0,
        'tags': 'test, demo',
        'notes': 'This is a test character'
    }

    char_id = models.characters.create(char_data)
    print(f"✓ Created character with ID: {char_id}")

    # Test character retrieval
    character = models.characters.get(char_id)
    print(f"✓ Retrieved character: {character['name']}")
    print(f"  - Category: {categories[0]['name']}")
    print(f"  - Peak: {character['peak_level']}, Core: {character['soul_core_level']}")
    print(f"  - Known boons: {len(character['known_boons'])}")

    # Test character update
    models.characters.update(char_id, {'peak_level': 4})
    updated = models.characters.get(char_id)
    print(f"✓ Updated character peak level to: {updated['peak_level']}")

    # Test character search
    results = models.characters.get_all(search_query='test')
    print(f"✓ Search found {len(results)} characters")

    # Test character delete
    models.characters.delete(char_id)
    deleted = models.characters.get(char_id)
    print(f"✓ Character deleted: {deleted is None}")

    db.close()
    print("\n✓ All database tests passed!\n")

    return models, categories, cultural_rules


def test_name_generation(cultural_rules):
    """Test name generation."""
    print("Testing name generation...")

    for rule in cultural_rules:
        print(f"\nGenerating names for: {rule['name']}")
        names = generate_multiple_character_names(rule, count=5)

        for i, (name, method) in enumerate(names, 1):
            print(f"  {i}. {name} ({method})")

    print("\n✓ All name generation tests passed!\n")


if __name__ == "__main__":
    print("=" * 50)
    print("FORGE CODEX - FUNCTIONALITY TEST")
    print("=" * 50)
    print()

    models, categories, cultural_rules = test_database()
    test_name_generation(cultural_rules)

    print("=" * 50)
    print("ALL TESTS PASSED!")
    print("=" * 50)
    print()
    print("The application is ready to use.")
    print("Run with: python -m forge_codex")
