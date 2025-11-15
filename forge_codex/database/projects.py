"""
Project management database for Forge Codex.
Manages multiple worldbuilding projects, each with its own database.
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Any


class ProjectManager:
    """Manages multiple worldbuilding projects."""

    def __init__(self, projects_db_path: str = None):
        """Initialize project manager."""
        if projects_db_path is None:
            projects_db_path = Path(__file__).parent.parent / "data" / "projects.db"

        self.db_path = projects_db_path
        self.conn = None
        self.connect()
        self.create_projects_table()

    def connect(self):
        """Establish database connection."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

    def create_projects_table(self):
        """Create projects table."""
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                database_path TEXT UNIQUE NOT NULL,
                created_at TEXT NOT NULL,
                last_accessed TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        self.conn.commit()

    def _row_to_dict(self, row) -> Dict[str, Any]:
        """Convert sqlite3.Row to dictionary."""
        if row is None:
            return None
        return dict(row)

    def create_project(self, name: str, description: str = "") -> int:
        """Create a new project with its own database."""
        try:
            cursor = self.conn.cursor()

            # Validate name
            if not name or not name.strip():
                raise ValueError("Project name cannot be empty")

            # Generate database path
            safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in name)
            safe_name = safe_name.replace(' ', '_').lower()
            db_filename = f"{safe_name}.db"
            db_path = Path(self.db_path).parent / db_filename

            # Ensure data directory exists
            db_path.parent.mkdir(parents=True, exist_ok=True)

            # Create timestamp
            now = datetime.now().isoformat()

            # Insert project
            cursor.execute("""
                INSERT INTO projects (name, description, database_path, created_at, last_accessed, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name.strip(), description, str(db_path), now, now, now))

            project_id = cursor.lastrowid
            self.conn.commit()

            # Initialize the project's database
            self._initialize_project_database(db_path)

            return project_id

        except sqlite3.IntegrityError as e:
            raise ValueError(f"Project '{name}' already exists") from e
        except Exception as e:
            # Rollback on error
            if self.conn:
                self.conn.rollback()
            raise RuntimeError(f"Failed to create project: {str(e)}") from e

    def _initialize_project_database(self, db_path: Path):
        """Initialize a new project database with schema."""
        try:
            from .schema import Database

            # Create and initialize the project database
            project_db = Database(db_path)
            project_db.initialize_database()
            project_db.close()
        except Exception as e:
            # Clean up database file if initialization fails
            if db_path.exists():
                db_path.unlink()
            raise RuntimeError(f"Failed to initialize project database: {str(e)}") from e

    def get_all_projects(self) -> List[Dict[str, Any]]:
        """Get all projects ordered by last accessed."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM projects
            ORDER BY last_accessed DESC
        """)

        rows = cursor.fetchall()
        return [self._row_to_dict(row) for row in rows]

    def get_project(self, project_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific project by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def update_last_accessed(self, project_id: int):
        """Update the last accessed timestamp for a project."""
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("""
            UPDATE projects
            SET last_accessed = ?
            WHERE id = ?
        """, (now, project_id))
        self.conn.commit()

    def update_project(self, project_id: int, name: str = None, description: str = None):
        """Update project details."""
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()

        fields = []
        values = []

        if name is not None:
            fields.append("name = ?")
            values.append(name)

        if description is not None:
            fields.append("description = ?")
            values.append(description)

        if not fields:
            return

        fields.append("updated_at = ?")
        values.append(now)
        values.append(project_id)

        query = f"UPDATE projects SET {', '.join(fields)} WHERE id = ?"
        cursor.execute(query, values)
        self.conn.commit()

    def delete_project(self, project_id: int) -> bool:
        """Delete a project and its database file."""
        project = self.get_project(project_id)
        if not project:
            return False

        # Delete the project database file
        db_path = Path(project['database_path'])
        if db_path.exists():
            db_path.unlink()

        # Delete the project record
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        self.conn.commit()

        return True

    def get_project_stats(self, db_path: str) -> Dict[str, int]:
        """Get entity counts for a project."""
        from .schema import Database

        # Connect to project database
        project_db = Database(db_path)
        cursor = project_db.conn.cursor()

        stats = {}
        entity_tables = [
            'characters', 'locations', 'materials', 'creatures',
            'factions', 'concepts', 'events'
        ]

        for table in entity_tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            stats[table] = count

        project_db.close()
        return stats
