"""
Database module for storing alerts and file access logs.
Uses SQLite for simplicity and portability.
"""
import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path


class Database:
    def __init__(self, db_path: str = "ransomware_canary.db"):
        """Initialize database connection and create tables if they don't exist."""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()
    
    def _create_tables(self):
        """Create necessary tables for alerts and file access logs."""
        cursor = self.conn.cursor()
        
        # Alerts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                folder_path TEXT NOT NULL,
                risk_score REAL NOT NULL,
                event_type TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                is_canary BOOLEAN NOT NULL
            )
        """)
        
        # File access logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS file_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT NOT NULL,
                event_type TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                is_canary BOOLEAN NOT NULL,
                risk_score REAL
            )
        """)
        
        # Monitored folders table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS monitored_folders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                folder_path TEXT UNIQUE NOT NULL,
                added_at TEXT NOT NULL
            )
        """)
        
        self.conn.commit()
    
    def add_monitored_folder(self, folder_path: str) -> bool:
        """Add a folder to the monitored list."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO monitored_folders (folder_path, added_at) VALUES (?, ?)",
                (folder_path, datetime.now().isoformat())
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False  # Folder already exists
    
    def remove_monitored_folder(self, folder_path: str) -> bool:
        """Remove a folder from the monitored list."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM monitored_folders WHERE folder_path = ?", (folder_path,))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def get_monitored_folders(self) -> List[str]:
        """Get list of all monitored folder paths."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT folder_path FROM monitored_folders")
        return [row[0] for row in cursor.fetchall()]
    
    def log_file_event(self, file_path: str, event_type: str, is_canary: bool, risk_score: Optional[float] = None):
        """Log a file system event."""
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO file_logs (file_path, event_type, timestamp, is_canary, risk_score)
               VALUES (?, ?, ?, ?, ?)""",
            (file_path, event_type, datetime.now().isoformat(), is_canary, risk_score)
        )
        self.conn.commit()
    
    def add_alert(self, file_name: str, folder_path: str, risk_score: float, event_type: str, is_canary: bool):
        """Add an alert to the database."""
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO alerts (file_name, folder_path, risk_score, event_type, timestamp, is_canary)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (file_name, folder_path, risk_score, event_type, datetime.now().isoformat(), is_canary)
        )
        self.conn.commit()
    
    def get_alerts(self, limit: int = 100) -> List[Dict]:
        """Get recent alerts."""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM alerts ORDER BY timestamp DESC LIMIT ?",
            (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    def get_file_logs(self, limit: int = 100) -> List[Dict]:
        """Get recent file access logs."""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM file_logs ORDER BY timestamp DESC LIMIT ?",
            (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    def close(self):
        """Close database connection."""
        self.conn.close()
