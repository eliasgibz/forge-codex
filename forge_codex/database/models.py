"""
Data models and CRUD operations for Forge Codex entities.
"""

import json
from datetime import datetime
from typing import List, Dict, Optional, Any
import sqlite3


class BaseModel:
    """Base class for all entity models."""

    def __init__(self, db_connection):
        self.conn = db_connection

    def _row_to_dict(self, row) -> Dict[str, Any]:
        """Convert sqlite3.Row to dictionary."""
        if row is None:
            return None
        return dict(row)

    def _parse_json_field(self, value: str, default=None):
        """Parse JSON field, return default if empty or invalid."""
        if not value:
            return default if default is not None else []
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return default if default is not None else []


class Character(BaseModel):
    """Character entity CRUD operations."""

    def create(self, data: Dict[str, Any]) -> int:
        """Create a new character."""
        cursor = self.conn.cursor()

        # Ensure known_boons is JSON string
        if 'known_boons' in data and isinstance(data['known_boons'], list):
            data['known_boons'] = json.dumps(data['known_boons'])
        elif 'known_boons' not in data:
            data['known_boons'] = json.dumps([])

        cursor.execute("""
            INSERT INTO characters (
                name, power_category_id, peak_level, soul_core_level,
                birth_spectrum_position, known_boons, faction_id,
                has_runes, cultural_origin_id, status, tags, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('name'),
            data.get('power_category_id'),
            data.get('peak_level'),
            data.get('soul_core_level'),
            data.get('birth_spectrum_position'),
            data.get('known_boons'),
            data.get('faction_id'),
            data.get('has_runes', 0),
            data.get('cultural_origin_id'),
            data.get('status', 'draft'),
            data.get('tags', ''),
            data.get('notes', '')
        ))

        self.conn.commit()
        return cursor.lastrowid

    def get(self, character_id: int) -> Optional[Dict[str, Any]]:
        """Get character by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM characters WHERE id = ?", (character_id,))
        row = cursor.fetchone()

        if row:
            char = self._row_to_dict(row)
            char['known_boons'] = self._parse_json_field(char['known_boons'], [])
            return char
        return None

    def get_all(self, status_filter: str = None, search_query: str = None) -> List[Dict[str, Any]]:
        """Get all characters with optional filters."""
        cursor = self.conn.cursor()

        query = "SELECT * FROM characters WHERE 1=1"
        params = []

        if status_filter and status_filter != 'all':
            query += " AND status = ?"
            params.append(status_filter)

        if search_query:
            query += " AND (name LIKE ? OR tags LIKE ? OR notes LIKE ?)"
            search_term = f"%{search_query}%"
            params.extend([search_term, search_term, search_term])

        query += " ORDER BY updated_at DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()

        characters = []
        for row in rows:
            char = self._row_to_dict(row)
            char['known_boons'] = self._parse_json_field(char['known_boons'], [])
            characters.append(char)

        return characters

    def update(self, character_id: int, data: Dict[str, Any]) -> bool:
        """Update character."""
        cursor = self.conn.cursor()

        # Ensure known_boons is JSON string
        if 'known_boons' in data and isinstance(data['known_boons'], list):
            data['known_boons'] = json.dumps(data['known_boons'])

        # Build update query dynamically
        fields = []
        values = []

        allowed_fields = [
            'name', 'power_category_id', 'peak_level', 'soul_core_level',
            'birth_spectrum_position', 'known_boons', 'faction_id',
            'has_runes', 'cultural_origin_id', 'status', 'tags', 'notes'
        ]

        for field in allowed_fields:
            if field in data:
                fields.append(f"{field} = ?")
                values.append(data[field])

        if not fields:
            return False

        # Add updated_at
        fields.append("updated_at = ?")
        values.append(datetime.now().isoformat())

        # Add character_id for WHERE clause
        values.append(character_id)

        query = f"UPDATE characters SET {', '.join(fields)} WHERE id = ?"
        cursor.execute(query, values)
        self.conn.commit()

        return cursor.rowcount > 0

    def delete(self, character_id: int) -> bool:
        """Delete character."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM characters WHERE id = ?", (character_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def get_with_category_name(self, character_id: int) -> Optional[Dict[str, Any]]:
        """Get character with category name joined."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT c.*, cat.name as category_name
            FROM characters c
            LEFT JOIN categories cat ON c.power_category_id = cat.id
            WHERE c.id = ?
        """, (character_id,))

        row = cursor.fetchone()
        if row:
            char = self._row_to_dict(row)
            char['known_boons'] = self._parse_json_field(char['known_boons'], [])
            return char
        return None


class Category(BaseModel):
    """Category entity CRUD operations."""

    def get_all(self) -> List[Dict[str, Any]]:
        """Get all categories."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY name")
        rows = cursor.fetchall()
        return [self._row_to_dict(row) for row in rows]

    def get(self, category_id: int) -> Optional[Dict[str, Any]]:
        """Get category by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def get_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Get category by name."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE name = ?", (name,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None


class Boon(BaseModel):
    """Boon entity CRUD operations."""

    def get_all(self, category_id: int = None) -> List[Dict[str, Any]]:
        """Get all boons, optionally filtered by category."""
        cursor = self.conn.cursor()

        if category_id:
            cursor.execute("""
                SELECT b.*, c.name as category_name
                FROM boons b
                JOIN categories c ON b.category_id = c.id
                WHERE b.category_id = ?
                ORDER BY b.peak_required
            """, (category_id,))
        else:
            cursor.execute("""
                SELECT b.*, c.name as category_name
                FROM boons b
                JOIN categories c ON b.category_id = c.id
                ORDER BY c.name, b.peak_required
            """)

        rows = cursor.fetchall()
        return [self._row_to_dict(row) for row in rows]

    def get(self, boon_id: int) -> Optional[Dict[str, Any]]:
        """Get boon by ID."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT b.*, c.name as category_name
            FROM boons b
            JOIN categories c ON b.category_id = c.id
            WHERE b.id = ?
        """, (boon_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def get_by_ids(self, boon_ids: List[int]) -> List[Dict[str, Any]]:
        """Get multiple boons by IDs."""
        if not boon_ids:
            return []

        cursor = self.conn.cursor()
        placeholders = ','.join('?' * len(boon_ids))
        cursor.execute(f"""
            SELECT b.*, c.name as category_name
            FROM boons b
            JOIN categories c ON b.category_id = c.id
            WHERE b.id IN ({placeholders})
            ORDER BY b.peak_required
        """, boon_ids)

        rows = cursor.fetchall()
        return [self._row_to_dict(row) for row in rows]


class CulturalRule(BaseModel):
    """Cultural Rule entity CRUD operations."""

    def get_all(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get all cultural rules."""
        cursor = self.conn.cursor()

        if active_only:
            cursor.execute("SELECT * FROM cultural_rules WHERE is_active = 1 ORDER BY name")
        else:
            cursor.execute("SELECT * FROM cultural_rules ORDER BY name")

        rows = cursor.fetchall()
        rules = []

        for row in rows:
            rule = self._row_to_dict(row)
            # Parse JSON fields
            rule['source_languages'] = self._parse_json_field(rule['source_languages'], [])
            rule['blend_ratio'] = self._parse_json_field(rule['blend_ratio'], {})
            rule['phonetic_inventory'] = self._parse_json_field(rule['phonetic_inventory'], {})
            rule['modification_techniques'] = self._parse_json_field(rule['modification_techniques'], {})
            rule['naming_conventions'] = self._parse_json_field(rule['naming_conventions'], {})
            rule['themes'] = self._parse_json_field(rule['themes'], [])
            rule['example_names'] = self._parse_json_field(rule['example_names'], [])
            rules.append(rule)

        return rules

    def get(self, rule_id: int) -> Optional[Dict[str, Any]]:
        """Get cultural rule by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM cultural_rules WHERE id = ?", (rule_id,))
        row = cursor.fetchone()

        if row:
            rule = self._row_to_dict(row)
            # Parse JSON fields
            rule['source_languages'] = self._parse_json_field(rule['source_languages'], [])
            rule['blend_ratio'] = self._parse_json_field(rule['blend_ratio'], {})
            rule['phonetic_inventory'] = self._parse_json_field(rule['phonetic_inventory'], {})
            rule['modification_techniques'] = self._parse_json_field(rule['modification_techniques'], {})
            rule['naming_conventions'] = self._parse_json_field(rule['naming_conventions'], {})
            rule['themes'] = self._parse_json_field(rule['themes'], [])
            rule['example_names'] = self._parse_json_field(rule['example_names'], [])
            return rule

        return None

    def get_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Get cultural rule by name."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM cultural_rules WHERE name = ?", (name,))
        row = cursor.fetchone()

        if row:
            rule = self._row_to_dict(row)
            # Parse JSON fields
            rule['source_languages'] = self._parse_json_field(rule['source_languages'], [])
            rule['blend_ratio'] = self._parse_json_field(rule['blend_ratio'], {})
            rule['phonetic_inventory'] = self._parse_json_field(rule['phonetic_inventory'], {})
            rule['modification_techniques'] = self._parse_json_field(rule['modification_techniques'], {})
            rule['naming_conventions'] = self._parse_json_field(rule['naming_conventions'], {})
            rule['themes'] = self._parse_json_field(rule['themes'], [])
            rule['example_names'] = self._parse_json_field(rule['example_names'], [])
            return rule

        return None


class Location(BaseModel):
    """Location entity CRUD operations."""

    def create(self, data: Dict[str, Any]) -> int:
        """Create a new location."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO locations (
                name, location_type, region, parent_location_id, population,
                cultural_origin_id, status, tags, description, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('name'),
            data.get('location_type'),
            data.get('region'),
            data.get('parent_location_id'),
            data.get('population'),
            data.get('cultural_origin_id'),
            data.get('status', 'draft'),
            data.get('tags', ''),
            data.get('description', ''),
            data.get('notes', '')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get(self, location_id: int) -> Optional[Dict[str, Any]]:
        """Get location by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM locations WHERE id = ?", (location_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def get_all(self, status_filter: str = None, search_query: str = None) -> List[Dict[str, Any]]:
        """Get all locations with optional filters."""
        cursor = self.conn.cursor()
        query = "SELECT * FROM locations WHERE 1=1"
        params = []

        if status_filter and status_filter != 'all':
            query += " AND status = ?"
            params.append(status_filter)

        if search_query:
            query += " AND (name LIKE ? OR tags LIKE ? OR description LIKE ?)"
            search_term = f"%{search_query}%"
            params.extend([search_term, search_term, search_term])

        query += " ORDER BY updated_at DESC"
        cursor.execute(query, params)
        return [self._row_to_dict(row) for row in cursor.fetchall()]

    def update(self, location_id: int, data: Dict[str, Any]) -> bool:
        """Update location."""
        cursor = self.conn.cursor()
        fields = []
        values = []

        allowed_fields = [
            'name', 'location_type', 'region', 'parent_location_id', 'population',
            'cultural_origin_id', 'status', 'tags', 'description', 'notes'
        ]

        for field in allowed_fields:
            if field in data:
                fields.append(f"{field} = ?")
                values.append(data[field])

        if not fields:
            return False

        fields.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(location_id)

        query = f"UPDATE locations SET {', '.join(fields)} WHERE id = ?"
        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def delete(self, location_id: int) -> bool:
        """Delete location."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM locations WHERE id = ?", (location_id,))
        self.conn.commit()
        return cursor.rowcount > 0


class Material(BaseModel):
    """Material entity CRUD operations."""

    def create(self, data: Dict[str, Any]) -> int:
        """Create a new material."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO materials (
                name, material_type, rarity, origin_location_id, cultural_origin_id,
                properties, uses, status, tags, description, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('name'),
            data.get('material_type'),
            data.get('rarity', 'common'),
            data.get('origin_location_id'),
            data.get('cultural_origin_id'),
            data.get('properties', ''),
            data.get('uses', ''),
            data.get('status', 'draft'),
            data.get('tags', ''),
            data.get('description', ''),
            data.get('notes', '')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get(self, material_id: int) -> Optional[Dict[str, Any]]:
        """Get material by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM materials WHERE id = ?", (material_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def get_all(self, status_filter: str = None, search_query: str = None) -> List[Dict[str, Any]]:
        """Get all materials with optional filters."""
        cursor = self.conn.cursor()
        query = "SELECT * FROM materials WHERE 1=1"
        params = []

        if status_filter and status_filter != 'all':
            query += " AND status = ?"
            params.append(status_filter)

        if search_query:
            query += " AND (name LIKE ? OR tags LIKE ? OR description LIKE ?)"
            search_term = f"%{search_query}%"
            params.extend([search_term, search_term, search_term])

        query += " ORDER BY updated_at DESC"
        cursor.execute(query, params)
        return [self._row_to_dict(row) for row in cursor.fetchall()]

    def update(self, material_id: int, data: Dict[str, Any]) -> bool:
        """Update material."""
        cursor = self.conn.cursor()
        fields = []
        values = []

        allowed_fields = [
            'name', 'material_type', 'rarity', 'origin_location_id', 'cultural_origin_id',
            'properties', 'uses', 'status', 'tags', 'description', 'notes'
        ]

        for field in allowed_fields:
            if field in data:
                fields.append(f"{field} = ?")
                values.append(data[field])

        if not fields:
            return False

        fields.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(material_id)

        query = f"UPDATE materials SET {', '.join(fields)} WHERE id = ?"
        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def delete(self, material_id: int) -> bool:
        """Delete material."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM materials WHERE id = ?", (material_id,))
        self.conn.commit()
        return cursor.rowcount > 0


class Creature(BaseModel):
    """Creature entity CRUD operations."""

    def create(self, data: Dict[str, Any]) -> int:
        """Create a new creature."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO creatures (
                name, creature_type, habitat_id, threat_level, cultural_origin_id,
                abilities, weaknesses, status, tags, description, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('name'),
            data.get('creature_type'),
            data.get('habitat_id'),
            data.get('threat_level', 1),
            data.get('cultural_origin_id'),
            data.get('abilities', ''),
            data.get('weaknesses', ''),
            data.get('status', 'draft'),
            data.get('tags', ''),
            data.get('description', ''),
            data.get('notes', '')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get(self, creature_id: int) -> Optional[Dict[str, Any]]:
        """Get creature by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM creatures WHERE id = ?", (creature_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def get_all(self, status_filter: str = None, search_query: str = None) -> List[Dict[str, Any]]:
        """Get all creatures with optional filters."""
        cursor = self.conn.cursor()
        query = "SELECT * FROM creatures WHERE 1=1"
        params = []

        if status_filter and status_filter != 'all':
            query += " AND status = ?"
            params.append(status_filter)

        if search_query:
            query += " AND (name LIKE ? OR tags LIKE ? OR description LIKE ?)"
            search_term = f"%{search_query}%"
            params.extend([search_term, search_term, search_term])

        query += " ORDER BY updated_at DESC"
        cursor.execute(query, params)
        return [self._row_to_dict(row) for row in cursor.fetchall()]

    def update(self, creature_id: int, data: Dict[str, Any]) -> bool:
        """Update creature."""
        cursor = self.conn.cursor()
        fields = []
        values = []

        allowed_fields = [
            'name', 'creature_type', 'habitat_id', 'threat_level', 'cultural_origin_id',
            'abilities', 'weaknesses', 'status', 'tags', 'description', 'notes'
        ]

        for field in allowed_fields:
            if field in data:
                fields.append(f"{field} = ?")
                values.append(data[field])

        if not fields:
            return False

        fields.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(creature_id)

        query = f"UPDATE creatures SET {', '.join(fields)} WHERE id = ?"
        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def delete(self, creature_id: int) -> bool:
        """Delete creature."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM creatures WHERE id = ?", (creature_id,))
        self.conn.commit()
        return cursor.rowcount > 0


class Faction(BaseModel):
    """Faction entity CRUD operations."""

    def create(self, data: Dict[str, Any]) -> int:
        """Create a new faction."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO factions (
                name, faction_type, leader_id, headquarters_id, cultural_origin_id,
                goals, resources, member_count, status, tags, description, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('name'),
            data.get('faction_type'),
            data.get('leader_id'),
            data.get('headquarters_id'),
            data.get('cultural_origin_id'),
            data.get('goals', ''),
            data.get('resources', ''),
            data.get('member_count', 0),
            data.get('status', 'draft'),
            data.get('tags', ''),
            data.get('description', ''),
            data.get('notes', '')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get(self, faction_id: int) -> Optional[Dict[str, Any]]:
        """Get faction by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM factions WHERE id = ?", (faction_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def get_all(self, status_filter: str = None, search_query: str = None) -> List[Dict[str, Any]]:
        """Get all factions with optional filters."""
        cursor = self.conn.cursor()
        query = "SELECT * FROM factions WHERE 1=1"
        params = []

        if status_filter and status_filter != 'all':
            query += " AND status = ?"
            params.append(status_filter)

        if search_query:
            query += " AND (name LIKE ? OR tags LIKE ? OR description LIKE ?)"
            search_term = f"%{search_query}%"
            params.extend([search_term, search_term, search_term])

        query += " ORDER BY updated_at DESC"
        cursor.execute(query, params)
        return [self._row_to_dict(row) for row in cursor.fetchall()]

    def update(self, faction_id: int, data: Dict[str, Any]) -> bool:
        """Update faction."""
        cursor = self.conn.cursor()
        fields = []
        values = []

        allowed_fields = [
            'name', 'faction_type', 'leader_id', 'headquarters_id', 'cultural_origin_id',
            'goals', 'resources', 'member_count', 'status', 'tags', 'description', 'notes'
        ]

        for field in allowed_fields:
            if field in data:
                fields.append(f"{field} = ?")
                values.append(data[field])

        if not fields:
            return False

        fields.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(faction_id)

        query = f"UPDATE factions SET {', '.join(fields)} WHERE id = ?"
        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def delete(self, faction_id: int) -> bool:
        """Delete faction."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM factions WHERE id = ?", (faction_id,))
        self.conn.commit()
        return cursor.rowcount > 0


class Concept(BaseModel):
    """Concept entity CRUD operations."""

    def create(self, data: Dict[str, Any]) -> int:
        """Create a new concept."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO concepts (
                name, concept_type, related_category_id, cultural_origin_id,
                manifestation, rules, status, tags, description, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('name'),
            data.get('concept_type'),
            data.get('related_category_id'),
            data.get('cultural_origin_id'),
            data.get('manifestation', ''),
            data.get('rules', ''),
            data.get('status', 'draft'),
            data.get('tags', ''),
            data.get('description', ''),
            data.get('notes', '')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get(self, concept_id: int) -> Optional[Dict[str, Any]]:
        """Get concept by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM concepts WHERE id = ?", (concept_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def get_all(self, status_filter: str = None, search_query: str = None) -> List[Dict[str, Any]]:
        """Get all concepts with optional filters."""
        cursor = self.conn.cursor()
        query = "SELECT * FROM concepts WHERE 1=1"
        params = []

        if status_filter and status_filter != 'all':
            query += " AND status = ?"
            params.append(status_filter)

        if search_query:
            query += " AND (name LIKE ? OR tags LIKE ? OR description LIKE ?)"
            search_term = f"%{search_query}%"
            params.extend([search_term, search_term, search_term])

        query += " ORDER BY updated_at DESC"
        cursor.execute(query, params)
        return [self._row_to_dict(row) for row in cursor.fetchall()]

    def update(self, concept_id: int, data: Dict[str, Any]) -> bool:
        """Update concept."""
        cursor = self.conn.cursor()
        fields = []
        values = []

        allowed_fields = [
            'name', 'concept_type', 'related_category_id', 'cultural_origin_id',
            'manifestation', 'rules', 'status', 'tags', 'description', 'notes'
        ]

        for field in allowed_fields:
            if field in data:
                fields.append(f"{field} = ?")
                values.append(data[field])

        if not fields:
            return False

        fields.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(concept_id)

        query = f"UPDATE concepts SET {', '.join(fields)} WHERE id = ?"
        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def delete(self, concept_id: int) -> bool:
        """Delete concept."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM concepts WHERE id = ?", (concept_id,))
        self.conn.commit()
        return cursor.rowcount > 0


class Event(BaseModel):
    """Event entity CRUD operations."""

    def create(self, data: Dict[str, Any]) -> int:
        """Create a new event."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO events (
                name, event_type, date, location_id, participants, outcome,
                cultural_origin_id, status, tags, description, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('name'),
            data.get('event_type'),
            data.get('date', ''),
            data.get('location_id'),
            data.get('participants', ''),
            data.get('outcome', ''),
            data.get('cultural_origin_id'),
            data.get('status', 'draft'),
            data.get('tags', ''),
            data.get('description', ''),
            data.get('notes', '')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get(self, event_id: int) -> Optional[Dict[str, Any]]:
        """Get event by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM events WHERE id = ?", (event_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def get_all(self, status_filter: str = None, search_query: str = None) -> List[Dict[str, Any]]:
        """Get all events with optional filters."""
        cursor = self.conn.cursor()
        query = "SELECT * FROM events WHERE 1=1"
        params = []

        if status_filter and status_filter != 'all':
            query += " AND status = ?"
            params.append(status_filter)

        if search_query:
            query += " AND (name LIKE ? OR tags LIKE ? OR description LIKE ?)"
            search_term = f"%{search_query}%"
            params.extend([search_term, search_term, search_term])

        query += " ORDER BY date DESC, updated_at DESC"
        cursor.execute(query, params)
        return [self._row_to_dict(row) for row in cursor.fetchall()]

    def update(self, event_id: int, data: Dict[str, Any]) -> bool:
        """Update event."""
        cursor = self.conn.cursor()
        fields = []
        values = []

        allowed_fields = [
            'name', 'event_type', 'date', 'location_id', 'participants', 'outcome',
            'cultural_origin_id', 'status', 'tags', 'description', 'notes'
        ]

        for field in allowed_fields:
            if field in data:
                fields.append(f"{field} = ?")
                values.append(data[field])

        if not fields:
            return False

        fields.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(event_id)

        query = f"UPDATE events SET {', '.join(fields)} WHERE id = ?"
        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def delete(self, event_id: int) -> bool:
        """Delete event."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM events WHERE id = ?", (event_id,))
        self.conn.commit()
        return cursor.rowcount > 0


class Relationship(BaseModel):
    """Relationship CRUD operations."""

    def create(self, data: Dict[str, Any]) -> int:
        """Create a new relationship."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO relationships (
                entity_type_from, entity_id_from, entity_type_to, entity_id_to,
                relationship_type, description, strength
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('entity_type_from'),
            data.get('entity_id_from'),
            data.get('entity_type_to'),
            data.get('entity_id_to'),
            data.get('relationship_type'),
            data.get('description', ''),
            data.get('strength', 5)
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_for_entity(self, entity_type: str, entity_id: int) -> List[Dict[str, Any]]:
        """Get all relationships for an entity."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM relationships
            WHERE (entity_type_from = ? AND entity_id_from = ?)
               OR (entity_type_to = ? AND entity_id_to = ?)
            ORDER BY updated_at DESC
        """, (entity_type, entity_id, entity_type, entity_id))
        return [self._row_to_dict(row) for row in cursor.fetchall()]

    def delete(self, relationship_id: int) -> bool:
        """Delete relationship."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM relationships WHERE id = ?", (relationship_id,))
        self.conn.commit()
        return cursor.rowcount > 0


class VersionHistory(BaseModel):
    """Version history CRUD operations."""

    def create_snapshot(self, entity_type: str, entity_id: int, snapshot_data: Dict[str, Any], change_description: str = "") -> int:
        """Create a version snapshot."""
        cursor = self.conn.cursor()

        # Get current version number
        cursor.execute("""
            SELECT MAX(version_number) FROM version_history
            WHERE entity_type = ? AND entity_id = ?
        """, (entity_type, entity_id))
        result = cursor.fetchone()
        next_version = (result[0] or 0) + 1

        # Create snapshot
        cursor.execute("""
            INSERT INTO version_history (
                entity_type, entity_id, version_number, snapshot_data, change_description
            ) VALUES (?, ?, ?, ?, ?)
        """, (
            entity_type,
            entity_id,
            next_version,
            json.dumps(snapshot_data),
            change_description
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_history(self, entity_type: str, entity_id: int) -> List[Dict[str, Any]]:
        """Get version history for an entity."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM version_history
            WHERE entity_type = ? AND entity_id = ?
            ORDER BY version_number DESC
        """, (entity_type, entity_id))

        history = []
        for row in cursor.fetchall():
            item = self._row_to_dict(row)
            item['snapshot_data'] = self._parse_json_field(item['snapshot_data'], {})
            history.append(item)
        return history

    def get_version(self, entity_type: str, entity_id: int, version_number: int) -> Optional[Dict[str, Any]]:
        """Get a specific version."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM version_history
            WHERE entity_type = ? AND entity_id = ? AND version_number = ?
        """, (entity_type, entity_id, version_number))
        row = cursor.fetchone()
        if row:
            version = self._row_to_dict(row)
            version['snapshot_data'] = self._parse_json_field(version['snapshot_data'], {})
            return version
        return None


class DatabaseModels:
    """Convenience class to access all models."""

    def __init__(self, db_connection):
        self.conn = db_connection
        self.characters = Character(db_connection)
        self.categories = Category(db_connection)
        self.boons = Boon(db_connection)
        self.cultural_rules = CulturalRule(db_connection)
        self.locations = Location(db_connection)
        self.materials = Material(db_connection)
        self.creatures = Creature(db_connection)
        self.factions = Faction(db_connection)
        self.concepts = Concept(db_connection)
        self.events = Event(db_connection)
        self.relationships = Relationship(db_connection)
        self.version_history = VersionHistory(db_connection)
