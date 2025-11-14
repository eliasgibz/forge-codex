"""
Database schema definitions for Forge Codex.
Creates and manages SQLite database tables.
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime


class Database:
    """Manages database connection and schema."""

    def __init__(self, db_path: str = None):
        """Initialize database connection."""
        if db_path is None:
            db_path = Path(__file__).parent.parent / "data" / "forge_codex.db"

        self.db_path = db_path
        self.conn = None
        self.connect()

    def connect(self):
        """Establish database connection."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # Allow dict-like access
        self.conn.execute("PRAGMA foreign_keys = ON")  # Enable foreign key constraints

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

    def create_tables(self):
        """Create all database tables."""
        cursor = self.conn.cursor()

        # Categories table (Greek god templates for power system)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                theme TEXT NOT NULL,
                god_template TEXT NOT NULL,
                spectrum_description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Boons table (Specific abilities within categories)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS boons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                spectrum_position TEXT CHECK(spectrum_position IN ('early', 'mid', 'late')),
                peak_required INTEGER CHECK(peak_required BETWEEN 1 AND 7),
                description TEXT,
                typical_effects TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE,
                UNIQUE(category_id, peak_required)
            )
        """)

        # Cultural Rules table (Linguistic rule sets for name generation)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cultural_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                source_languages TEXT,  -- JSON array
                blend_ratio TEXT,  -- JSON object
                phonetic_inventory TEXT,  -- JSON object
                syllable_structure TEXT,
                modification_techniques TEXT,  -- JSON object
                naming_conventions TEXT,  -- JSON object
                themes TEXT,  -- JSON array
                example_names TEXT,  -- JSON array
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Characters table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS characters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                power_category_id INTEGER,
                peak_level INTEGER CHECK(peak_level BETWEEN 1 AND 7),
                soul_core_level INTEGER CHECK(soul_core_level BETWEEN 1 AND 10),
                birth_spectrum_position TEXT,
                known_boons TEXT,  -- JSON array of boon IDs
                faction_id INTEGER,
                has_runes INTEGER DEFAULT 0,
                cultural_origin_id INTEGER,
                status TEXT CHECK(status IN ('draft', 'in-progress', 'complete')) DEFAULT 'draft',
                tags TEXT,  -- Comma-separated
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (power_category_id) REFERENCES categories(id),
                FOREIGN KEY (cultural_origin_id) REFERENCES cultural_rules(id)
            )
        """)

        # Locations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                location_type TEXT,
                region TEXT,
                parent_location_id INTEGER,
                population INTEGER,
                cultural_origin_id INTEGER,
                status TEXT CHECK(status IN ('draft', 'in-progress', 'complete')) DEFAULT 'draft',
                tags TEXT,
                description TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parent_location_id) REFERENCES locations(id),
                FOREIGN KEY (cultural_origin_id) REFERENCES cultural_rules(id)
            )
        """)

        # Materials table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                material_type TEXT,
                rarity TEXT CHECK(rarity IN ('common', 'uncommon', 'rare', 'legendary', 'unique')),
                origin_location_id INTEGER,
                cultural_origin_id INTEGER,
                properties TEXT,
                uses TEXT,
                status TEXT CHECK(status IN ('draft', 'in-progress', 'complete')) DEFAULT 'draft',
                tags TEXT,
                description TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (origin_location_id) REFERENCES locations(id),
                FOREIGN KEY (cultural_origin_id) REFERENCES cultural_rules(id)
            )
        """)

        # Creatures table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS creatures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                creature_type TEXT,
                habitat_id INTEGER,
                threat_level INTEGER CHECK(threat_level BETWEEN 1 AND 10),
                cultural_origin_id INTEGER,
                abilities TEXT,
                weaknesses TEXT,
                status TEXT CHECK(status IN ('draft', 'in-progress', 'complete')) DEFAULT 'draft',
                tags TEXT,
                description TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (habitat_id) REFERENCES locations(id),
                FOREIGN KEY (cultural_origin_id) REFERENCES cultural_rules(id)
            )
        """)

        # Factions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS factions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                faction_type TEXT,
                leader_id INTEGER,
                headquarters_id INTEGER,
                cultural_origin_id INTEGER,
                goals TEXT,
                resources TEXT,
                member_count INTEGER,
                status TEXT CHECK(status IN ('draft', 'in-progress', 'complete')) DEFAULT 'draft',
                tags TEXT,
                description TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (leader_id) REFERENCES characters(id),
                FOREIGN KEY (headquarters_id) REFERENCES locations(id),
                FOREIGN KEY (cultural_origin_id) REFERENCES cultural_rules(id)
            )
        """)

        # Concepts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS concepts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                concept_type TEXT,
                related_category_id INTEGER,
                cultural_origin_id INTEGER,
                manifestation TEXT,
                rules TEXT,
                status TEXT CHECK(status IN ('draft', 'in-progress', 'complete')) DEFAULT 'draft',
                tags TEXT,
                description TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (related_category_id) REFERENCES categories(id),
                FOREIGN KEY (cultural_origin_id) REFERENCES cultural_rules(id)
            )
        """)

        # Events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                event_type TEXT,
                date TEXT,
                location_id INTEGER,
                participants TEXT,
                outcome TEXT,
                cultural_origin_id INTEGER,
                status TEXT CHECK(status IN ('draft', 'in-progress', 'complete')) DEFAULT 'draft',
                tags TEXT,
                description TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_id) REFERENCES locations(id),
                FOREIGN KEY (cultural_origin_id) REFERENCES cultural_rules(id)
            )
        """)

        # Relationships table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS relationships (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_type_from TEXT NOT NULL,
                entity_id_from INTEGER NOT NULL,
                entity_type_to TEXT NOT NULL,
                entity_id_to INTEGER NOT NULL,
                relationship_type TEXT NOT NULL,
                description TEXT,
                strength INTEGER CHECK(strength BETWEEN 1 AND 10),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Version History table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS version_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_type TEXT NOT NULL,
                entity_id INTEGER NOT NULL,
                version_number INTEGER NOT NULL,
                snapshot_data TEXT NOT NULL,
                change_description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create indexes for better performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_characters_name ON characters(name)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_characters_status ON characters(status)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_characters_tags ON characters(tags)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_boons_category ON boons(category_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_boons_peak ON boons(peak_required)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_locations_name ON locations(name)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_materials_name ON materials(name)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_creatures_name ON creatures(name)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_factions_name ON factions(name)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_date ON events(date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_relationships_from ON relationships(entity_type_from, entity_id_from)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_relationships_to ON relationships(entity_type_to, entity_id_to)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_version_history ON version_history(entity_type, entity_id)
        """)

        self.conn.commit()
        print("✓ Database tables created successfully")

    def reset_database(self):
        """Drop all tables and recreate (for development)."""
        cursor = self.conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS version_history")
        cursor.execute("DROP TABLE IF EXISTS relationships")
        cursor.execute("DROP TABLE IF EXISTS events")
        cursor.execute("DROP TABLE IF EXISTS concepts")
        cursor.execute("DROP TABLE IF EXISTS factions")
        cursor.execute("DROP TABLE IF EXISTS creatures")
        cursor.execute("DROP TABLE IF EXISTS materials")
        cursor.execute("DROP TABLE IF EXISTS locations")
        cursor.execute("DROP TABLE IF EXISTS characters")
        cursor.execute("DROP TABLE IF EXISTS boons")
        cursor.execute("DROP TABLE IF EXISTS categories")
        cursor.execute("DROP TABLE IF EXISTS cultural_rules")
        self.conn.commit()
        self.create_tables()

    def populate_categories(self):
        """Pre-populate the 4 Greek god template categories."""
        cursor = self.conn.cursor()

        categories = [
            {
                "name": "Boundary",
                "theme": "Thresholds, borders, transitions",
                "god_template": "Hermes",
                "spectrum_description": "Manipulation of boundaries - physical, metaphysical, and conceptual. Progression moves from strengthening existing boundaries to creating new ones, to passing through them, to complete mastery over the concept of separation itself."
            },
            {
                "name": "Order",
                "theme": "Law, hierarchy, structure",
                "god_template": "Zeus",
                "spectrum_description": "Control over order, hierarchy, and structure. Progression moves from enforcing existing order to creating new structures, to commanding others, to reshaping reality according to one's will."
            },
            {
                "name": "Truth",
                "theme": "Revelation, light, prophecy",
                "god_template": "Apollo",
                "spectrum_description": "Perception and revelation of truth. Progression moves from seeing hidden truths to revealing them to others, to predicting the future, to understanding the fundamental nature of reality."
            },
            {
                "name": "Navigator",
                "theme": "Sea, emotions, dreams, mind",
                "god_template": "Poseidon",
                "spectrum_description": "Navigation of consciousness, emotion, and mental realms. Progression moves from sensing emotions to manipulating them, to entering dreams, to complete mastery over the landscape of the mind."
            }
        ]

        for cat in categories:
            try:
                cursor.execute("""
                    INSERT INTO categories (name, theme, god_template, spectrum_description)
                    VALUES (?, ?, ?, ?)
                """, (cat["name"], cat["theme"], cat["god_template"], cat["spectrum_description"]))
            except sqlite3.IntegrityError:
                # Already exists, skip
                pass

        self.conn.commit()
        print("✓ Categories populated")

    def populate_boundary_boons(self):
        """Pre-populate example boons for the Boundary category."""
        cursor = self.conn.cursor()

        # Get Boundary category ID
        cursor.execute("SELECT id FROM categories WHERE name = 'Boundary'")
        result = cursor.fetchone()
        if not result:
            print("✗ Boundary category not found")
            return

        boundary_id = result[0]

        boons = [
            {
                "name": "Enhancement",
                "peak_required": 1,
                "spectrum_position": "early",
                "description": "Strengthen existing physical boundaries - skin, walls, armor.",
                "typical_effects": "Harden skin to deflect blows, reinforce doors, strengthen shields. Basic defensive applications."
            },
            {
                "name": "Barriers",
                "peak_required": 2,
                "spectrum_position": "early",
                "description": "Create temporary protective boundaries from nothing.",
                "typical_effects": "Form energy shields, walls of force, protective domes. Can block physical and some energy attacks."
            },
            {
                "name": "Phasing",
                "peak_required": 3,
                "spectrum_position": "mid",
                "description": "Pass through physical boundaries as if they don't exist.",
                "typical_effects": "Walk through walls, become intangible, ignore armor. Cannot phase while attacking."
            },
            {
                "name": "Teleportation",
                "peak_required": 4,
                "spectrum_position": "mid",
                "description": "Cross boundaries instantly, moving from one location to another.",
                "typical_effects": "Short-range teleports, line-of-sight jumps. Range increases with soul core level."
            },
            {
                "name": "Illusions",
                "peak_required": 5,
                "spectrum_position": "mid",
                "description": "Manipulate perceived boundaries between reality and deception.",
                "typical_effects": "Create convincing illusions, false boundaries, hide true boundaries. Affects all senses."
            },
            {
                "name": "Puppeteering",
                "peak_required": 6,
                "spectrum_position": "late",
                "description": "Control the boundary between self and other, between will and action.",
                "typical_effects": "Take control of another's body, force actions, suppress will. Requires contact or line of sight."
            },
            {
                "name": "Conceptual Manipulation",
                "peak_required": 7,
                "spectrum_position": "late",
                "description": "Reality-level boundary control. Manipulate abstract boundaries between concepts.",
                "typical_effects": "Blur the line between life and death, solid and liquid, real and unreal. Godlike power."
            }
        ]

        for boon in boons:
            try:
                cursor.execute("""
                    INSERT INTO boons (name, category_id, spectrum_position, peak_required, description, typical_effects)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (boon["name"], boundary_id, boon["spectrum_position"], boon["peak_required"],
                      boon["description"], boon["typical_effects"]))
            except sqlite3.IntegrityError:
                # Already exists, skip
                pass

        self.conn.commit()
        print("✓ Boundary boons populated")

    def populate_cultural_rules(self):
        """Pre-populate the 3 cultural rule sets."""
        cursor = self.conn.cursor()

        cultural_sets = [
            {
                "name": "Northern Giants",
                "source_languages": json.dumps(["Swahili", "Amharic"]),
                "blend_ratio": json.dumps({"Swahili": 0.6, "Amharic": 0.4}),
                "phonetic_inventory": json.dumps({
                    "consonants": ["g", "k", "m", "n", "b", "d", "r", "sh", "z", "mb", "nd", "ng", "gr", "kr"],
                    "vowels": ["a", "e", "i", "o", "u"],
                    "clusters": ["mb", "nd", "ng", "gr", "kr"],
                    "forbidden": ["f", "th", "w"]
                }),
                "syllable_structure": "CVC, CVCV",
                "modification_techniques": json.dumps({
                    "sound_shifts": {"s": "sh", "k": "kh"},
                    "vowel_drift": {"final_a": "ah", "final_i": "ii"},
                    "gemination": True,
                    "consonant_softening": False
                }),
                "naming_conventions": json.dumps({
                    "character": {
                        "pattern": "root+suffix",
                        "suffix": "-ok",
                        "syllables": "2-3",
                        "examples": ["Shimbok", "Mbala-ok"]
                    }
                }),
                "themes": json.dumps(["metal", "forge", "stone", "strength", "mountain"]),
                "example_names": json.dumps([
                    "Shimbok", "Mbala", "Ndoko", "Kragmar", "Gromesh",
                    "Thulkor", "Bragnak", "Mbaruk", "Ndala", "Shimbar",
                    "Krolak", "Grumak", "Thulesh", "Mbarak", "Ndokar"
                ])
            },
            {
                "name": "Southern Artisans",
                "source_languages": json.dumps(["Yoruba", "Tamil"]),
                "blend_ratio": json.dumps({"Yoruba": 0.5, "Tamil": 0.5}),
                "phonetic_inventory": json.dumps({
                    "consonants": ["l", "r", "m", "n", "y", "s"],
                    "vowels": ["a", "e", "i", "o", "u"],
                    "clusters": [],
                    "forbidden": ["k", "g"]
                }),
                "syllable_structure": "CVCV, VCVCV",
                "modification_techniques": json.dumps({
                    "sound_shifts": {},
                    "vowel_drift": {"nasal": True},
                    "gemination": False,
                    "consonant_softening": True
                }),
                "naming_conventions": json.dumps({
                    "character": {
                        "pattern": "root+suffix",
                        "suffix": "-ara",
                        "syllables": "2-3",
                        "examples": ["Ayọri", "Miralis", "Lenara"]
                    }
                }),
                "themes": json.dumps(["craft", "wisdom", "flow", "growth", "art"]),
                "example_names": json.dumps([
                    "Ayọri", "Miralis", "Lenara", "Ifẹmi", "Ramara",
                    "Ayala", "Lelani", "Mireni", "Ayaris", "Lenali",
                    "Ifara", "Rameni", "Ayami", "Lelara", "Mirala"
                ])
            },
            {
                "name": "Void-touched",
                "source_languages": json.dumps(["Basque"]),
                "blend_ratio": json.dumps({"Basque": 1.0}),
                "phonetic_inventory": json.dumps({
                    "consonants": ["k", "x", "tz", "tx", "z", "kh", "h"],
                    "vowels": ["a", "e", "i"],
                    "clusters": ["tz", "tx", "kh"],
                    "forbidden": ["r", "l"]
                }),
                "syllable_structure": "CV, CVC, CCVC",
                "modification_techniques": json.dumps({
                    "sound_shifts": {"k": "kh", "t": "tz"},
                    "vowel_drift": {},
                    "gemination": False,
                    "consonant_softening": False
                }),
                "naming_conventions": json.dumps({
                    "character": {
                        "pattern": "root",
                        "suffix": "",
                        "syllables": "2-3",
                        "examples": ["Khatzei", "Txeka", "Akhei"]
                    }
                }),
                "themes": json.dumps(["void", "alien", "corruption", "chaos", "darkness"]),
                "example_names": json.dumps([
                    "Khatzei", "Txeka", "Akhei", "Khetza", "Tzakhei",
                    "Xheka", "Khatza", "Tzekha", "Akhetz", "Xhetzi",
                    "Khakei", "Tzakha", "Xhatzei", "Khetza", "Txakei"
                ])
            }
        ]

        for culture in cultural_sets:
            try:
                cursor.execute("""
                    INSERT INTO cultural_rules (
                        name, source_languages, blend_ratio, phonetic_inventory,
                        syllable_structure, modification_techniques, naming_conventions,
                        themes, example_names, is_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                """, (
                    culture["name"], culture["source_languages"], culture["blend_ratio"],
                    culture["phonetic_inventory"], culture["syllable_structure"],
                    culture["modification_techniques"], culture["naming_conventions"],
                    culture["themes"], culture["example_names"]
                ))
            except sqlite3.IntegrityError:
                # Already exists, skip
                pass

        self.conn.commit()
        print("✓ Cultural rules populated")

    def initialize_database(self):
        """Initialize database with schema and default data."""
        self.create_tables()
        self.populate_categories()
        self.populate_boundary_boons()
        self.populate_cultural_rules()
        print("✓ Database initialization complete")


if __name__ == "__main__":
    # For testing
    db = Database()
    db.reset_database()
    db.initialize_database()
    db.close()
