"""
Multiverse Manager
Handles persistent multiverse state, run history, and cross-playthrough effects.
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any


class MultiverseManager:
    """Manages multiverse persistence and cross-run effects."""

    def __init__(self, db_path: str = "data/multiverse.db"):
        """
        Initialize the multiverse manager.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self.connection = None
        self.initialize_database()

    def initialize_database(self) -> None:
        """Create database tables if they don't exist."""
        # check_same_thread=False allows connection to be used across threads
        # This is safe for single-player games with Flask's development server
        self.connection = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.connection.row_factory = sqlite3.Row  # Return rows as dictionaries

        cursor = self.connection.cursor()

        # Create runs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS runs (
                run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                character_name TEXT NOT NULL,
                race TEXT NOT NULL,
                class TEXT NOT NULL,
                story_id TEXT NOT NULL,
                outcome TEXT,
                playtime_minutes INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create events table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                event_data TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (run_id) REFERENCES runs(run_id)
            )
        ''')

        # Create world_state table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS world_state (
                key TEXT PRIMARY KEY,
                value INTEGER NOT NULL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create unlocked_stories table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS unlocked_stories (
                story_id TEXT PRIMARY KEY,
                unlocked_by_run INTEGER NOT NULL,
                unlocked_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (unlocked_by_run) REFERENCES runs(run_id)
            )
        ''')

        # Create legacy_characters table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS legacy_characters (
                character_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                last_run INTEGER NOT NULL,
                status TEXT,
                reputation TEXT,
                data TEXT,
                FOREIGN KEY (last_run) REFERENCES runs(run_id)
            )
        ''')

        self.connection.commit()

    def start_run(self, character: Dict, story_id: str) -> int:
        """
        Start a new playthrough run.

        Args:
            character: Character data
            story_id: Story being played

        Returns:
            Run ID
        """
        cursor = self.connection.cursor()

        cursor.execute('''
            INSERT INTO runs (character_name, race, class, story_id)
            VALUES (?, ?, ?, ?)
        ''', (
            character['name'],
            character['race'],
            character['class'],
            story_id
        ))

        self.connection.commit()
        return cursor.lastrowid

    def end_run(
        self,
        run_id: int,
        outcome: str,
        playtime_minutes: int,
        character: Dict
    ) -> None:
        """
        Complete a playthrough run.

        Args:
            run_id: Run ID
            outcome: 'success', 'failure', or 'death'
            playtime_minutes: How long the run took
            character: Final character state
        """
        cursor = self.connection.cursor()

        # Update run record
        cursor.execute('''
            UPDATE runs
            SET outcome = ?, playtime_minutes = ?
            WHERE run_id = ?
        ''', (outcome, playtime_minutes, run_id))

        # Save character as legacy character
        self._save_legacy_character(character, run_id)

        self.connection.commit()

    def record_event(
        self,
        event_type: str,
        character: Dict,
        context: Optional[Dict] = None,
        run_id: Optional[int] = None
    ) -> None:
        """
        Record a significant event.

        Args:
            event_type: Type of event (e.g., 'defeated_boss', 'major_choice')
            character: Character who performed action
            context: Additional event data
            run_id: Optional run ID (uses current if not provided)
        """
        cursor = self.connection.cursor()

        event_data = {
            'character': character['name'],
            'context': context or {}
        }

        # If run_id not provided, get latest run
        if run_id is None:
            cursor.execute('SELECT MAX(run_id) as max_id FROM runs')
            result = cursor.fetchone()
            run_id = result['max_id'] if result['max_id'] else 0

        cursor.execute('''
            INSERT INTO events (run_id, event_type, event_data)
            VALUES (?, ?, ?)
        ''', (run_id, event_type, json.dumps(event_data)))

        self.connection.commit()

    def check_condition(self, condition: str) -> bool:
        """
        Check if a multiverse condition is true.

        Args:
            condition: Condition key (e.g., 'pirate_king_dead')

        Returns:
            True if condition is met
        """
        cursor = self.connection.cursor()

        # Check world state
        cursor.execute('SELECT value FROM world_state WHERE key = ?', (condition,))
        result = cursor.fetchone()

        if result:
            return bool(result['value'])

        # Check if event ever happened
        cursor.execute('''
            SELECT COUNT(*) as count FROM events WHERE event_type = ?
        ''', (condition,))
        result = cursor.fetchone()

        return result['count'] > 0

    def set_world_state(self, key: str, value: bool) -> None:
        """
        Set a world state flag.

        Args:
            key: State key
            value: Boolean value
        """
        cursor = self.connection.cursor()

        cursor.execute('''
            INSERT OR REPLACE INTO world_state (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        ''', (key, 1 if value else 0))

        self.connection.commit()

    def get_world_state(self) -> Dict[str, bool]:
        """
        Get all world state flags.

        Returns:
            Dictionary of state flags
        """
        cursor = self.connection.cursor()

        cursor.execute('SELECT key, value FROM world_state')
        rows = cursor.fetchall()

        return {row['key']: bool(row['value']) for row in rows}

    def unlock_content(self, story_id: str, run_id: int) -> None:
        """
        Unlock new story content.

        Args:
            story_id: Story to unlock
            run_id: Run that unlocked it
        """
        cursor = self.connection.cursor()

        cursor.execute('''
            INSERT OR IGNORE INTO unlocked_stories (story_id, unlocked_by_run)
            VALUES (?, ?)
        ''', (story_id, run_id))

        self.connection.commit()

    def is_story_unlocked(self, story_id: str) -> bool:
        """Check if a story is unlocked."""
        cursor = self.connection.cursor()

        cursor.execute('''
            SELECT COUNT(*) as count FROM unlocked_stories WHERE story_id = ?
        ''', (story_id,))

        result = cursor.fetchone()
        return result['count'] > 0

    def get_legacy_character(self, name: str) -> Optional[Dict]:
        """
        Get a legacy character by name.

        Args:
            name: Character name

        Returns:
            Legacy character data or None
        """
        cursor = self.connection.cursor()

        cursor.execute('''
            SELECT * FROM legacy_characters WHERE name = ?
            ORDER BY character_id DESC LIMIT 1
        ''', (name,))

        row = cursor.fetchone()

        if row:
            return {
                'name': row['name'],
                'status': row['status'],
                'reputation': row['reputation'],
                'data': json.loads(row['data']) if row['data'] else {}
            }

        return None

    def _save_legacy_character(self, character: Dict, run_id: int) -> None:
        """Save a character to legacy characters."""
        cursor = self.connection.cursor()

        # Determine status and reputation based on run outcome
        cursor.execute('SELECT outcome FROM runs WHERE run_id = ?', (run_id,))
        result = cursor.fetchone()
        outcome = result['outcome'] if result else 'unknown'

        status = 'alive' if outcome == 'success' else 'dead' if outcome == 'death' else 'unknown'
        reputation = 'legendary' if outcome == 'success' else 'fallen'

        # Save minimal character data
        legacy_data = {
            'race': character.get('race'),
            'class': character.get('class'),
            'level': character.get('level', 1)
        }

        cursor.execute('''
            INSERT INTO legacy_characters (name, last_run, status, reputation, data)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            character['name'],
            run_id,
            status,
            reputation,
            json.dumps(legacy_data)
        ))

        self.connection.commit()

    def get_run_history(self, limit: int = 10) -> List[Dict]:
        """
        Get recent run history.

        Args:
            limit: Number of runs to return

        Returns:
            List of run data
        """
        cursor = self.connection.cursor()

        cursor.execute('''
            SELECT * FROM runs
            ORDER BY run_id DESC
            LIMIT ?
        ''', (limit,))

        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    def get_statistics(self) -> Dict:
        """
        Get multiverse statistics.

        Returns:
            Dictionary of statistics
        """
        cursor = self.connection.cursor()

        stats = {}

        # Total runs
        cursor.execute('SELECT COUNT(*) as count FROM runs')
        stats['total_runs'] = cursor.fetchone()['count']

        # Successful runs
        cursor.execute("SELECT COUNT(*) as count FROM runs WHERE outcome = 'success'")
        stats['successful_runs'] = cursor.fetchone()['count']

        # Total playtime
        cursor.execute('SELECT SUM(playtime_minutes) as total FROM runs')
        result = cursor.fetchone()
        stats['total_playtime_minutes'] = result['total'] or 0

        # Unique stories played
        cursor.execute('SELECT COUNT(DISTINCT story_id) as count FROM runs')
        stats['unique_stories'] = cursor.fetchone()['count']

        # Legacy characters
        cursor.execute('SELECT COUNT(*) as count FROM legacy_characters')
        stats['legacy_characters'] = cursor.fetchone()['count']

        return stats

    def close(self) -> None:
        """Close database connection."""
        if self.connection:
            self.connection.close()


# Example usage
if __name__ == "__main__":
    manager = MultiverseManager()
    print("Multiverse Manager initialized")
    print(f"Database: {manager.db_path}")
    print(f"Statistics: {manager.get_statistics()}")
