#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HealthTrend Core Engine
Main orchestration engine for health trend tracking
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict

from .tracker import HealthTracker
from .analyzer import TrendAnalyzer
from .reporter import ReportGenerator
from .storage import DataStorage
from .models import HealthSnapshot, TrendReport, ProjectConfig


class HealthTrendEngine:
    """
    Main orchestration engine for repository health trend tracking.
    
    Features:
    - Multi-project support
    - Scheduled health checks
    - Trend analysis and alerts
    - Historical data persistence
    - Multi-format reporting
    """
    
    def __init__(self, config_dir: Optional[Path] = None):
        """
        Initialize the HealthTrend engine.
        
        Args:
            config_dir: Directory for storing configuration and data.
                       Defaults to ~/.healthtrend/
        """
        self.config_dir = config_dir or Path.home() / ".healthtrend"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        self.storage = DataStorage(self.config_dir / "data")
        self.tracker = HealthTracker()
        self.analyzer = TrendAnalyzer()
        self.reporter = ReportGenerator()
        
        self.projects_file = self.config_dir / "projects.json"
        self.projects: Dict[str, ProjectConfig] = self._load_projects()
    
    def _load_projects(self) -> Dict[str, ProjectConfig]:
        """Load project configurations from file."""
        if not self.projects_file.exists():
            return {}
        
        try:
            with open(self.projects_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return {
                    name: ProjectConfig(**config) 
                    for name, config in data.items()
                }
        except (json.JSONDecodeError, KeyError):
            return {}
    
    def _save_projects(self) -> None:
        """Save project configurations to file."""
        with open(self.projects_file, 'w', encoding='utf-8') as f:
            json.dump(
                {name: asdict(config) for name, config in self.projects.items()},
                f,
                indent=2,
                ensure_ascii=False
            )
    
    def add_project(
        self, 
        name: str, 
        path: str,
        schedule: str = "daily",
        alert_threshold: float = 10.0,
        enabled: bool = True
    ) -> ProjectConfig:
        """
        Add a new project to track.
        
        Args:
            name: Project name/identifier
            path: Path to the repository
            schedule: Tracking schedule (daily, weekly, monthly)
            alert_threshold: Percentage drop to trigger alert
            enabled: Whether tracking is enabled
            
        Returns:
            ProjectConfig object
        """
        config = ProjectConfig(
            name=name,
            path=path,
            schedule=schedule,
            alert_threshold=alert_threshold,
            enabled=enabled,
            created_at=datetime.now().isoformat()
        )
        self.projects[name] = config
        self._save_projects()
        return config
    
    def remove_project(self, name: str) -> bool:
        """Remove a project from tracking."""
        if name in self.projects:
            del self.projects[name]
            self._save_projects()
            return True
        return False
    
    def track_project(self, name: str) -> Optional[HealthSnapshot]:
        """
        Perform a health check for a specific project.
        
        Args:
            name: Project name
            
        Returns:
            HealthSnapshot if successful, None otherwise
        """
        if name not in self.projects:
            return None
        
        config = self.projects[name]
        if not config.enabled:
            return None
        
        # Perform health check
        snapshot = self.tracker.check_health(config.path, name)
        
        # Save snapshot
        self.storage.save_snapshot(name, snapshot)
        
        return snapshot
    
    def track_all(self) -> Dict[str, HealthSnapshot]:
        """Track all enabled projects."""
        results = {}
        for name, config in self.projects.items():
            if config.enabled:
                snapshot = self.track_project(name)
                if snapshot:
                    results[name] = snapshot
        return results
    
    def analyze_trends(
        self, 
        name: str, 
        days: int = 30
    ) -> Optional[TrendReport]:
        """
        Analyze health trends for a project.
        
        Args:
            name: Project name
            days: Number of days to analyze
            
        Returns:
            TrendReport if successful, None otherwise
        """
        snapshots = self.storage.get_snapshots(name, days)
        if not snapshots:
            return None
        
        return self.analyzer.analyze(snapshots, self.projects.get(name))
    
    def compare_projects(
        self, 
        names: List[str], 
        days: int = 30
    ) -> Dict[str, TrendReport]:
        """Compare health trends across multiple projects."""
        results = {}
        for name in names:
            report = self.analyze_trends(name, days)
            if report:
                results[name] = report
        return results
    
    def generate_report(
        self,
        name: str,
        format: str = "terminal",
        days: int = 30
    ) -> str:
        """
        Generate a health trend report.
        
        Args:
            name: Project name
            format: Output format (terminal, json, markdown, html)
            days: Number of days to include
            
        Returns:
            Formatted report string
        """
        snapshots = self.storage.get_snapshots(name, days)
        trend_report = self.analyze_trends(name, days)
        
        if not snapshots or not trend_report:
            return f"No data available for project: {name}"
        
        return self.reporter.generate(
            snapshots=snapshots,
            trend_report=trend_report,
            project_config=self.projects.get(name),
            format=format
        )
    
    def get_alerts(self, name: str) -> List[Dict[str, Any]]:
        """
        Get health alerts for a project.
        
        Returns alerts for significant health degradation.
        """
        config = self.projects.get(name)
        if not config:
            return []
        
        trend_report = self.analyze_trends(name, 7)
        if not trend_report:
            return []
        
        alerts = []
        
        # Check for score drop
        if trend_report.score_change < -config.alert_threshold:
            alerts.append({
                "type": "score_drop",
                "severity": "warning" if trend_report.score_change > -20 else "critical",
                "message": f"Health score dropped by {abs(trend_report.score_change):.1f}%",
                "current_score": trend_report.latest_score,
                "previous_score": trend_report.previous_score
            })
        
        # Check for specific metric degradation
        for metric, change in trend_report.metric_changes.items():
            if change < -config.alert_threshold:
                alerts.append({
                    "type": "metric_drop",
                    "severity": "warning",
                    "metric": metric,
                    "message": f"{metric} dropped by {abs(change):.1f}%",
                    "change": change
                })
        
        return alerts
    
    def list_projects(self) -> List[Dict[str, Any]]:
        """List all tracked projects with their status."""
        result = []
        for name, config in self.projects.items():
            latest = self.storage.get_latest_snapshot(name)
            result.append({
                "name": name,
                "path": config.path,
                "schedule": config.schedule,
                "enabled": config.enabled,
                "last_check": latest.timestamp if latest else None,
                "latest_score": latest.overall_score if latest else None
            })
        return result
