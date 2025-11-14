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


class DatabaseModels:
    """Convenience class to access all models."""

    def __init__(self, db_connection):
        self.conn = db_connection
        self.characters = Character(db_connection)
        self.categories = Category(db_connection)
        self.boons = Boon(db_connection)
        self.cultural_rules = CulturalRule(db_connection)
