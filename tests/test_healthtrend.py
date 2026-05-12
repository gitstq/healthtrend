#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HealthTrend Tests
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from datetime import datetime

from healthtrend.models import HealthSnapshot, HealthMetrics, TrendReport, ProjectConfig
from healthtrend.tracker import HealthTracker
from healthtrend.analyzer import TrendAnalyzer
from healthtrend.storage import DataStorage
from healthtrend.core import HealthTrendEngine


class TestHealthMetrics:
    """Test HealthMetrics dataclass."""
    
    def test_default_values(self):
        """Test default metric values are 0."""
        metrics = HealthMetrics()
        assert metrics.code_complexity == 0.0
        assert metrics.documentation == 0.0
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        metrics = HealthMetrics(code_complexity=85.5, documentation=70.0)
        d = metrics.to_dict()
        assert d["code_complexity"] == 85.5
        assert d["documentation"] == 70.0
        assert "vulnerability_count" in d


class TestHealthSnapshot:
    """Test HealthSnapshot dataclass."""
    
    def test_create_snapshot(self):
        """Test creating a health snapshot."""
        metrics = HealthMetrics(code_complexity=80.0)
        snapshot = HealthSnapshot(
            project_name="test-project",
            timestamp=datetime.now().isoformat(),
            overall_score=75.5,
            metrics=metrics,
            total_files=100,
            total_lines=5000
        )
        
        assert snapshot.project_name == "test-project"
        assert snapshot.overall_score == 75.5
        assert snapshot.total_files == 100
    
    def test_to_dict_and_from_dict(self):
        """Test serialization and deserialization."""
        metrics = HealthMetrics(code_complexity=80.0)
        original = HealthSnapshot(
            project_name="test-project",
            timestamp=datetime.now().isoformat(),
            overall_score=75.5,
            metrics=metrics,
            issues=[{"type": "test", "message": "Test issue"}],
            recommendations=["Test recommendation"]
        )
        
        d = original.to_dict()
        restored = HealthSnapshot.from_dict(d)
        
        assert restored.project_name == original.project_name
        assert restored.overall_score == original.overall_score
        assert len(restored.issues) == 1


class TestProjectConfig:
    """Test ProjectConfig dataclass."""
    
    def test_default_config(self):
        """Test default project configuration."""
        config = ProjectConfig(name="test", path="/tmp/test")
        assert config.schedule == "daily"
        assert config.alert_threshold == 10.0
        assert config.enabled is True
        assert "node_modules" in config.exclude_patterns


class TestHealthTracker:
    """Test HealthTracker class."""
    
    @pytest.fixture
    def temp_repo(self):
        """Create a temporary repository for testing."""
        temp_dir = tempfile.mkdtemp()
        repo_path = Path(temp_dir)
        
        # Create some Python files
        (repo_path / "main.py").write_text('''
def main():
    """Main function."""
    print("Hello, World!")

if __name__ == "__main__":
    main()
''')
        
        # Create README
        (repo_path / "README.md").write_text('''
# Test Project

A test project for HealthTrend.

## Installation

pip install test-project

## Usage

python main.py
''')
        
        # Create LICENSE
        (repo_path / "LICENSE").write_text("MIT License")
        
        yield repo_path
        
        shutil.rmtree(temp_dir)
    
    def test_check_health(self, temp_repo):
        """Test health check on a repository."""
        tracker = HealthTracker()
        snapshot = tracker.check_health(str(temp_repo), "test-project")
        
        assert snapshot.project_name == "test-project"
        assert snapshot.overall_score >= 0
        assert snapshot.overall_score <= 100
        assert snapshot.total_files >= 1
    
    def test_check_readme(self, temp_repo):
        """Test README quality check."""
        tracker = HealthTracker()
        score = tracker._check_readme(temp_repo)
        
        # Should have good score with installation and usage sections
        assert score >= 50


class TestTrendAnalyzer:
    """Test TrendAnalyzer class."""
    
    def test_analyze_trends(self):
        """Test trend analysis."""
        analyzer = TrendAnalyzer()
        
        # Create sample snapshots with improving trend
        snapshots = []
        for i, score in enumerate([60, 65, 70, 75, 80]):
            metrics = HealthMetrics(code_complexity=score)
            snapshot = HealthSnapshot(
                project_name="test-project",
                timestamp=f"2024-01-{10+i:02d}T10:00:00",
                overall_score=score,
                metrics=metrics
            )
            snapshots.append(snapshot)
        
        report = analyzer.analyze(snapshots)
        
        assert report.project_name == "test-project"
        assert report.latest_score == 80
        assert report.score_trend == "improving"
        assert report.score_change > 0
    
    def test_declining_trend(self):
        """Test declining trend detection."""
        analyzer = TrendAnalyzer()
        
        snapshots = []
        for i, score in enumerate([80, 75, 70, 65, 60]):
            metrics = HealthMetrics(code_complexity=score)
            snapshot = HealthSnapshot(
                project_name="test-project",
                timestamp=f"2024-01-{10+i:02d}T10:00:00",
                overall_score=score,
                metrics=metrics
            )
            snapshots.append(snapshot)
        
        report = analyzer.analyze(snapshots)
        
        assert report.score_trend == "declining"
        assert report.score_change < 0


class TestDataStorage:
    """Test DataStorage class."""
    
    @pytest.fixture
    def temp_storage(self):
        """Create a temporary storage."""
        temp_dir = tempfile.mkdtemp()
        storage = DataStorage(Path(temp_dir))
        yield storage
        shutil.rmtree(temp_dir)
    
    def test_save_and_retrieve(self, temp_storage):
        """Test saving and retrieving snapshots."""
        metrics = HealthMetrics(code_complexity=80.0)
        snapshot = HealthSnapshot(
            project_name="test-project",
            timestamp=datetime.now().isoformat(),
            overall_score=75.5,
            metrics=metrics
        )
        
        temp_storage.save_snapshot("test-project", snapshot)
        
        retrieved = temp_storage.get_latest_snapshot("test-project")
        
        assert retrieved is not None
        assert retrieved.project_name == "test-project"
        assert retrieved.overall_score == 75.5
    
    def test_get_snapshots_by_days(self, temp_storage):
        """Test retrieving snapshots by days."""
        for i in range(5):
            metrics = HealthMetrics()
            snapshot = HealthSnapshot(
                project_name="test-project",
                timestamp=datetime.now().isoformat(),
                overall_score=70 + i,
                metrics=metrics
            )
            temp_storage.save_snapshot("test-project", snapshot)
        
        snapshots = temp_storage.get_snapshots("test-project", days=30)
        
        assert len(snapshots) == 5


class TestHealthTrendEngine:
    """Test HealthTrendEngine class."""
    
    @pytest.fixture
    def temp_engine(self):
        """Create a temporary engine."""
        temp_dir = tempfile.mkdtemp()
        engine = HealthTrendEngine(Path(temp_dir))
        yield engine
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def temp_repo(self):
        """Create a temporary repository."""
        temp_dir = tempfile.mkdtemp()
        repo_path = Path(temp_dir)
        
        (repo_path / "main.py").write_text('print("Hello")')
        (repo_path / "README.md").write_text("# Test Project")
        
        yield repo_path
        
        shutil.rmtree(temp_dir)
    
    def test_add_project(self, temp_engine, temp_repo):
        """Test adding a project."""
        config = temp_engine.add_project(
            name="test-project",
            path=str(temp_repo)
        )
        
        assert config.name == "test-project"
        assert config.path == str(temp_repo)
        assert "test-project" in temp_engine.projects
    
    def test_remove_project(self, temp_engine, temp_repo):
        """Test removing a project."""
        temp_engine.add_project("test-project", str(temp_repo))
        
        result = temp_engine.remove_project("test-project")
        
        assert result is True
        assert "test-project" not in temp_engine.projects
    
    def test_list_projects(self, temp_engine, temp_repo):
        """Test listing projects."""
        temp_engine.add_project("test-project", str(temp_repo))
        
        projects = temp_engine.list_projects()
        
        assert len(projects) == 1
        assert projects[0]["name"] == "test-project"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
