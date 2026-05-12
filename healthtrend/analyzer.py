#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HealthTrend Trend Analyzer
Analyzes health metrics trends over time
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
import statistics

from .models import HealthSnapshot, TrendReport, ProjectConfig


class TrendAnalyzer:
    """
    Analyzes health metrics trends over time.
    
    Features:
    - Score trend detection
    - Metric change analysis
    - Degradation pattern identification
    - Simple predictions
    """
    
    def analyze(
        self, 
        snapshots: List[HealthSnapshot],
        config: Optional[ProjectConfig] = None
    ) -> TrendReport:
        """
        Analyze health trends from a list of snapshots.
        
        Args:
            snapshots: List of health snapshots (sorted by timestamp)
            config: Optional project configuration
            
        Returns:
            TrendReport with analysis results
        """
        if not snapshots:
            raise ValueError("No snapshots provided for analysis")
        
        # Sort snapshots by timestamp
        snapshots = sorted(snapshots, key=lambda s: s.timestamp)
        
        project_name = snapshots[0].project_name
        period_days = self._calculate_period_days(snapshots)
        
        # Calculate score statistics
        scores = [s.overall_score for s in snapshots]
        latest_score = scores[-1]
        previous_score = scores[-2] if len(scores) > 1 else latest_score
        score_change = self._calculate_percentage_change(previous_score, latest_score)
        
        # Determine trend direction
        score_trend = self._determine_trend(scores)
        
        # Analyze individual metrics
        metric_changes = self._analyze_metric_changes(snapshots)
        metric_trends = {
            metric: self._determine_trend(values)
            for metric, values in self._get_metric_history(snapshots).items()
        }
        
        # Identify improving and declining areas
        improving_areas = [
            metric for metric, change in metric_changes.items()
            if change > 5
        ]
        declining_areas = [
            metric for metric, change in metric_changes.items()
            if change < -5
        ]
        
        # Identify critical issues
        critical_issues = self._identify_critical_issues(snapshots)
        
        # Simple prediction
        predicted_score = self._predict_next_score(scores)
        
        return TrendReport(
            project_name=project_name,
            period_days=period_days,
            data_points=len(snapshots),
            latest_score=latest_score,
            previous_score=previous_score,
            score_change=score_change,
            average_score=round(statistics.mean(scores), 1),
            max_score=max(scores),
            min_score=min(scores),
            score_trend=score_trend,
            metric_changes=metric_changes,
            metric_trends=metric_trends,
            improving_areas=improving_areas,
            declining_areas=declining_areas,
            critical_issues=critical_issues,
            predicted_score_next_week=predicted_score,
        )
    
    def _calculate_period_days(self, snapshots: List[HealthSnapshot]) -> int:
        """Calculate the number of days covered by snapshots."""
        if len(snapshots) < 2:
            return 1
        
        first = datetime.fromisoformat(snapshots[0].timestamp)
        last = datetime.fromisoformat(snapshots[-1].timestamp)
        
        return max(1, (last - first).days)
    
    def _calculate_percentage_change(
        self, 
        old_value: float, 
        new_value: float
    ) -> float:
        """Calculate percentage change between two values."""
        if old_value == 0:
            return 100.0 if new_value > 0 else 0.0
        
        return round(((new_value - old_value) / old_value) * 100, 1)
    
    def _determine_trend(self, values: List[float]) -> str:
        """Determine trend direction from a list of values."""
        if len(values) < 2:
            return "stable"
        
        # Use linear regression slope
        n = len(values)
        x = list(range(n))
        
        # Calculate slope
        x_mean = sum(x) / n
        y_mean = sum(values) / n
        
        numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            return "stable"
        
        slope = numerator / denominator
        
        # Determine trend based on slope
        if slope > 0.5:
            return "improving"
        elif slope < -0.5:
            return "declining"
        else:
            return "stable"
    
    def _get_metric_history(
        self, 
        snapshots: List[HealthSnapshot]
    ) -> Dict[str, List[float]]:
        """Get history of each metric across snapshots."""
        history = defaultdict(list)
        
        for snapshot in snapshots:
            for metric_name, value in snapshot.metrics.to_dict().items():
                history[metric_name].append(value)
        
        return dict(history)
    
    def _analyze_metric_changes(
        self, 
        snapshots: List[HealthSnapshot]
    ) -> Dict[str, float]:
        """Analyze changes in each metric."""
        if len(snapshots) < 2:
            return {}
        
        changes = {}
        first_metrics = snapshots[0].metrics.to_dict()
        last_metrics = snapshots[-1].metrics.to_dict()
        
        for metric in first_metrics:
            old_value = first_metrics[metric]
            new_value = last_metrics[metric]
            changes[metric] = self._calculate_percentage_change(old_value, new_value)
        
        return changes
    
    def _identify_critical_issues(
        self, 
        snapshots: List[HealthSnapshot]
    ) -> List[str]:
        """Identify critical issues from recent snapshots."""
        issues = []
        
        # Check last 3 snapshots
        recent = snapshots[-3:] if len(snapshots) >= 3 else snapshots
        
        # Aggregate issues
        issue_counts = defaultdict(int)
        for snapshot in recent:
            for issue in snapshot.issues:
                if issue.get("severity") == "critical":
                    issue_counts[issue["type"]] += 1
        
        # Report recurring critical issues
        for issue_type, count in issue_counts.items():
            if count >= 2:
                issues.append(f"Recurring critical issue: {issue_type}")
        
        # Check for significant score drops
        if len(snapshots) >= 2:
            score_drop = snapshots[-2].overall_score - snapshots[-1].overall_score
            if score_drop > 10:
                issues.append(f"Significant score drop: {score_drop:.1f} points")
        
        return issues
    
    def _predict_next_score(self, scores: List[float]) -> Optional[float]:
        """Predict the next score using simple linear extrapolation."""
        if len(scores) < 3:
            return None
        
        # Use last 7 data points for prediction
        recent_scores = scores[-7:]
        n = len(recent_scores)
        x = list(range(n))
        
        # Linear regression
        x_mean = sum(x) / n
        y_mean = sum(recent_scores) / n
        
        numerator = sum((x[i] - x_mean) * (recent_scores[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            return round(y_mean, 1)
        
        slope = numerator / denominator
        intercept = y_mean - slope * x_mean
        
        # Predict next value
        predicted = intercept + slope * n
        
        # Clamp to valid range
        return round(max(0, min(100, predicted)), 1)
    
    def detect_patterns(
        self, 
        snapshots: List[HealthSnapshot]
    ) -> List[Dict]:
        """
        Detect patterns in health metrics.
        
        Returns a list of detected patterns with descriptions.
        """
        patterns = []
        
        if len(snapshots) < 7:
            return patterns
        
        scores = [s.overall_score for s in snapshots]
        
        # Detect consistent decline
        if all(scores[i] > scores[i+1] for i in range(len(scores)-1)):
            patterns.append({
                "type": "consistent_decline",
                "severity": "warning",
                "message": "Health score has been consistently declining"
            })
        
        # Detect sudden drop
        for i in range(1, len(scores)):
            drop = scores[i-1] - scores[i]
            if drop > 15:
                patterns.append({
                    "type": "sudden_drop",
                    "severity": "critical",
                    "message": f"Sudden health drop of {drop:.1f} points detected",
                    "timestamp": snapshots[i].timestamp
                })
        
        # Detect recovery
        if len(scores) >= 5:
            recent = scores[-3:]
            previous = scores[-5:-3]
            if min(recent) > max(previous):
                patterns.append({
                    "type": "recovery",
                    "severity": "positive",
                    "message": "Repository health is recovering"
                })
        
        return patterns
