#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HealthTrend Data Models
Dataclasses for health metrics and trend reports
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any


@dataclass
class HealthMetrics:
    """Individual health metric scores (0-100)."""
    
    # Code quality metrics
    code_complexity: float = 0.0
    code_duplication: float = 0.0
    code_coverage: float = 0.0
    documentation: float = 0.0
    
    # Git metrics
    commit_frequency: float = 0.0
    contributor_count: float = 0.0
    issue_resolution_time: float = 0.0
    pr_merge_time: float = 0.0
    
    # Security metrics
    vulnerability_count: float = 0.0
    dependency_health: float = 0.0
    secret_exposure: float = 0.0
    
    # Maintenance metrics
    readme_quality: float = 0.0
    license_present: float = 0.0
    contributing_guide: float = 0.0
    changelog_present: float = 0.0
    
    def to_dict(self) -> Dict[str, float]:
        return {
            "code_complexity": self.code_complexity,
            "code_duplication": self.code_duplication,
            "code_coverage": self.code_coverage,
            "documentation": self.documentation,
            "commit_frequency": self.commit_frequency,
            "contributor_count": self.contributor_count,
            "issue_resolution_time": self.issue_resolution_time,
            "pr_merge_time": self.pr_merge_time,
            "vulnerability_count": self.vulnerability_count,
            "dependency_health": self.dependency_health,
            "secret_exposure": self.secret_exposure,
            "readme_quality": self.readme_quality,
            "license_present": self.license_present,
            "contributing_guide": self.contributing_guide,
            "changelog_present": self.changelog_present,
        }


@dataclass
class HealthSnapshot:
    """A snapshot of repository health at a point in time."""
    
    project_name: str
    timestamp: str
    overall_score: float
    metrics: HealthMetrics
    issues: List[Dict[str, Any]] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    # Raw statistics
    total_files: int = 0
    total_lines: int = 0
    language_breakdown: Dict[str, float] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_name": self.project_name,
            "timestamp": self.timestamp,
            "overall_score": self.overall_score,
            "metrics": self.metrics.to_dict(),
            "issues": self.issues,
            "recommendations": self.recommendations,
            "total_files": self.total_files,
            "total_lines": self.total_lines,
            "language_breakdown": self.language_breakdown,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "HealthSnapshot":
        metrics_data = data.get("metrics", {})
        metrics = HealthMetrics(**{
            k: v for k, v in metrics_data.items() 
            if hasattr(HealthMetrics, k.split('=')[0]) or k in HealthMetrics.__dataclass_fields__
        })
        return cls(
            project_name=data["project_name"],
            timestamp=data["timestamp"],
            overall_score=data["overall_score"],
            metrics=metrics,
            issues=data.get("issues", []),
            recommendations=data.get("recommendations", []),
            total_files=data.get("total_files", 0),
            total_lines=data.get("total_lines", 0),
            language_breakdown=data.get("language_breakdown", {}),
        )


@dataclass
class TrendReport:
    """Analysis report of health trends over time."""
    
    project_name: str
    period_days: int
    data_points: int
    
    # Score trends
    latest_score: float
    previous_score: float
    score_change: float  # Percentage change
    average_score: float
    max_score: float
    min_score: float
    score_trend: str  # "improving", "declining", "stable"
    
    # Metric changes
    metric_changes: Dict[str, float] = field(default_factory=dict)
    metric_trends: Dict[str, str] = field(default_factory=dict)
    
    # Insights
    improving_areas: List[str] = field(default_factory=list)
    declining_areas: List[str] = field(default_factory=list)
    critical_issues: List[str] = field(default_factory=list)
    
    # Predictions
    predicted_score_next_week: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_name": self.project_name,
            "period_days": self.period_days,
            "data_points": self.data_points,
            "latest_score": self.latest_score,
            "previous_score": self.previous_score,
            "score_change": self.score_change,
            "average_score": self.average_score,
            "max_score": self.max_score,
            "min_score": self.min_score,
            "score_trend": self.score_trend,
            "metric_changes": self.metric_changes,
            "metric_trends": self.metric_trends,
            "improving_areas": self.improving_areas,
            "declining_areas": self.declining_areas,
            "critical_issues": self.critical_issues,
            "predicted_score_next_week": self.predicted_score_next_week,
        }


@dataclass
class ProjectConfig:
    """Configuration for a tracked project."""
    
    name: str
    path: str
    schedule: str = "daily"  # daily, weekly, monthly
    alert_threshold: float = 10.0  # Percentage drop to trigger alert
    enabled: bool = True
    created_at: str = ""
    
    # Optional settings
    exclude_patterns: List[str] = field(default_factory=lambda: [
        "node_modules", "venv", ".git", "__pycache__", "dist", "build"
    ])
    include_patterns: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "path": self.path,
            "schedule": self.schedule,
            "alert_threshold": self.alert_threshold,
            "enabled": self.enabled,
            "created_at": self.created_at,
            "exclude_patterns": self.exclude_patterns,
            "include_patterns": self.include_patterns,
        }


@dataclass
class AlertConfig:
    """Configuration for health alerts."""
    
    enabled: bool = True
    email: Optional[str] = None
    webhook_url: Optional[str] = None
    slack_webhook: Optional[str] = None
    
    # Alert thresholds
    critical_threshold: float = 20.0  # Percentage drop for critical alert
    warning_threshold: float = 10.0   # Percentage drop for warning
    
    # Alert frequency
    cooldown_hours: int = 24  # Minimum time between alerts for same issue
