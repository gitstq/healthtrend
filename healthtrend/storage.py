#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HealthTrend Data Storage
Persistent storage for health snapshots
"""

import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from contextlib import contextmanager

from .models import HealthSnapshot


class DataStorage:
    """
    SQLite-based persistent storage for health snapshots.
    
    Features:
    - Efficient storage and retrieval
    - Automatic cleanup of old data
    - Query support for analysis
    """
    
    def __init__(self, data_dir: Path):
        """
        Initialize storage.
        
        Args:
            data_dir: Directory for database files
        """
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.db_path = self.data_dir / "healthtrend.db"
        self._init_db()
    
    @contextmanager
    def _get_connection(self):
        """Get database connection with context manager."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def _init_db(self):
        """Initialize database schema."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Snapshots table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_name TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    overall_score REAL NOT NULL,
                    metrics_json TEXT NOT NULL,
                    issues_json TEXT,
                    recommendations_json TEXT,
                    total_files INTEGER,
                    total_lines INTEGER,
                    language_breakdown_json TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_snapshots_project 
                ON snapshots(project_name)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_snapshots_timestamp 
                ON snapshots(timestamp)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_snapshots_project_timestamp 
                ON snapshots(project_name, timestamp)
            """)
    
    def save_snapshot(self, project_name: str, snapshot: HealthSnapshot) -> int:
        """
        Save a health snapshot to storage.
        
        Args:
            project_name: Name of the project
            snapshot: HealthSnapshot to save
            
        Returns:
            ID of the saved snapshot
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO snapshots (
                    project_name, timestamp, overall_score, metrics_json,
                    issues_json, recommendations_json, total_files, total_lines,
                    language_breakdown_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                project_name,
                snapshot.timestamp,
                snapshot.overall_score,
                json.dumps(snapshot.metrics.to_dict()),
                json.dumps(snapshot.issues),
                json.dumps(snapshot.recommendations),
                snapshot.total_files,
                snapshot.total_lines,
                json.dumps(snapshot.language_breakdown),
            ))
            
            return cursor.lastrowid
    
    def get_snapshots(
        self, 
        project_name: str, 
        days: int = 30
    ) -> List[HealthSnapshot]:
        """
        Get snapshots for a project within the specified days.
        
        Args:
            project_name: Name of the project
            days: Number of days to look back
            
        Returns:
            List of HealthSnapshot objects
        """
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM snapshots 
                WHERE project_name = ? AND timestamp >= ?
                ORDER BY timestamp ASC
            """, (project_name, cutoff))
            
            rows = cursor.fetchall()
            
        return [self._row_to_snapshot(row) for row in rows]
    
    def get_latest_snapshot(self, project_name: str) -> Optional[HealthSnapshot]:
        """Get the most recent snapshot for a project."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM snapshots 
                WHERE project_name = ?
                ORDER BY timestamp DESC
                LIMIT 1
            """, (project_name,))
            
            row = cursor.fetchone()
            
        return self._row_to_snapshot(row) if row else None
    
    def get_all_snapshots(self, project_name: str) -> List[HealthSnapshot]:
        """Get all snapshots for a project."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM snapshots 
                WHERE project_name = ?
                ORDER BY timestamp ASC
            """, (project_name,))
            
            rows = cursor.fetchall()
            
        return [self._row_to_snapshot(row) for row in rows]
    
    def delete_old_snapshots(self, days: int = 365) -> int:
        """
        Delete snapshots older than specified days.
        
        Returns:
            Number of deleted snapshots
        """
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                DELETE FROM snapshots WHERE timestamp < ?
            """, (cutoff,))
            
            return cursor.rowcount
    
    def get_project_stats(self, project_name: str) -> Dict[str, Any]:
        """Get statistics for a project."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_snapshots,
                    MIN(timestamp) as first_snapshot,
                    MAX(timestamp) as last_snapshot,
                    AVG(overall_score) as avg_score,
                    MAX(overall_score) as max_score,
                    MIN(overall_score) as min_score
                FROM snapshots 
                WHERE project_name = ?
            """, (project_name,))
            
            row = cursor.fetchone()
            
        if row and row['total_snapshots'] > 0:
            return {
                "total_snapshots": row['total_snapshots'],
                "first_snapshot": row['first_snapshot'],
                "last_snapshot": row['last_snapshot'],
                "average_score": round(row['avg_score'], 1),
                "max_score": row['max_score'],
                "min_score": row['min_score'],
            }
        
        return {}
    
    def _row_to_snapshot(self, row: sqlite3.Row) -> HealthSnapshot:
        """Convert database row to HealthSnapshot."""
        from .models import HealthMetrics
        
        metrics_data = json.loads(row['metrics_json'])
        metrics = HealthMetrics(**{
            k: v for k, v in metrics_data.items()
            if k in HealthMetrics.__dataclass_fields__
        })
        
        return HealthSnapshot(
            project_name=row['project_name'],
            timestamp=row['timestamp'],
            overall_score=row['overall_score'],
            metrics=metrics,
            issues=json.loads(row['issues_json'] or '[]'),
            recommendations=json.loads(row['recommendations_json'] or '[]'),
            total_files=row['total_files'] or 0,
            total_lines=row['total_lines'] or 0,
            language_breakdown=json.loads(row['language_breakdown_json'] or '{}'),
        )
    
    def export_data(
        self, 
        project_name: str, 
        format: str = "json"
    ) -> str:
        """
        Export all data for a project.
        
        Args:
            project_name: Name of the project
            format: Export format (json, csv)
            
        Returns:
            Exported data as string
        """
        snapshots = self.get_all_snapshots(project_name)
        
        if format == "json":
            return json.dumps(
                [s.to_dict() for s in snapshots],
                indent=2,
                ensure_ascii=False
            )
        elif format == "csv":
            lines = ["timestamp,overall_score"]
            for s in snapshots:
                lines.append(f"{s.timestamp},{s.overall_score}")
            return "\n".join(lines)
        else:
            raise ValueError(f"Unsupported export format: {format}")
