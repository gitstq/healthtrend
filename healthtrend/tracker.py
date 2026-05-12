#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HealthTrend Health Tracker
Performs health checks on repositories
"""

import os
import re
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from collections import Counter

from .models import HealthSnapshot, HealthMetrics


class HealthTracker:
    """
    Performs comprehensive health checks on repositories.
    
    Metrics tracked:
    - Code quality: complexity, duplication, coverage, documentation
    - Git metrics: commit frequency, contributors, issue/PR handling
    - Security: vulnerabilities, dependency health, secret exposure
    - Maintenance: README, license, contributing guide, changelog
    """
    
    # File extensions for different languages
    LANGUAGE_EXTENSIONS = {
        'Python': ['.py', '.pyw', '.pyi'],
        'JavaScript': ['.js', '.jsx', '.mjs'],
        'TypeScript': ['.ts', '.tsx'],
        'Java': ['.java'],
        'Go': ['.go'],
        'Rust': ['.rs'],
        'C': ['.c', '.h'],
        'C++': ['.cpp', '.hpp', '.cc', '.hh'],
        'Ruby': ['.rb', '.rake'],
        'PHP': ['.php'],
        'Shell': ['.sh', '.bash', '.zsh'],
        'Vue': ['.vue'],
        'HTML': ['.html', '.htm'],
        'CSS': ['.css', '.scss', '.sass', '.less'],
        'SQL': ['.sql'],
        'Markdown': ['.md', '.markdown'],
    }
    
    # Patterns to exclude
    EXCLUDE_DIRS = {
        'node_modules', 'venv', '.venv', 'env', '.env',
        '.git', '__pycache__', '.tox', '.pytest_cache',
        'dist', 'build', 'target', 'out', '.idea', '.vscode',
        'vendor', 'Pods', '.gradle', 'migrations',
    }
    
    def __init__(self):
        self.issues: List[Dict[str, Any]] = []
        self.recommendations: List[str] = []
    
    def check_health(self, repo_path: str, project_name: str) -> HealthSnapshot:
        """
        Perform a comprehensive health check on a repository.
        
        Args:
            repo_path: Path to the repository
            project_name: Name of the project
            
        Returns:
            HealthSnapshot with all metrics
        """
        self.issues = []
        self.recommendations = []
        
        path = Path(repo_path)
        if not path.exists():
            raise ValueError(f"Repository path does not exist: {repo_path}")
        
        # Gather basic statistics
        total_files, total_lines, language_breakdown = self._analyze_files(path)
        
        # Calculate metrics
        metrics = HealthMetrics(
            code_complexity=self._check_complexity(path),
            code_duplication=self._check_duplication(path),
            code_coverage=self._check_coverage(path),
            documentation=self._check_documentation(path),
            commit_frequency=self._check_commit_frequency(path),
            contributor_count=self._check_contributors(path),
            issue_resolution_time=self._check_issue_resolution(path),
            pr_merge_time=self._check_pr_merge_time(path),
            vulnerability_count=self._check_vulnerabilities(path),
            dependency_health=self._check_dependency_health(path),
            secret_exposure=self._check_secrets(path),
            readme_quality=self._check_readme(path),
            license_present=self._check_license(path),
            contributing_guide=self._check_contributing(path),
            changelog_present=self._check_changelog(path),
        )
        
        # Calculate overall score (weighted average)
        overall_score = self._calculate_overall_score(metrics)
        
        return HealthSnapshot(
            project_name=project_name,
            timestamp=datetime.now().isoformat(),
            overall_score=overall_score,
            metrics=metrics,
            issues=self.issues,
            recommendations=self.recommendations,
            total_files=total_files,
            total_lines=total_lines,
            language_breakdown=language_breakdown,
        )
    
    def _analyze_files(self, path: Path) -> Tuple[int, int, Dict[str, float]]:
        """Analyze files in the repository."""
        total_files = 0
        total_lines = 0
        language_counts: Counter = Counter()
        
        for root, dirs, files in os.walk(path):
            # Filter out excluded directories
            dirs[:] = [d for d in dirs if d not in self.EXCLUDE_DIRS]
            
            for file in files:
                file_path = Path(root) / file
                total_files += 1
                
                # Determine language
                ext = file_path.suffix.lower()
                for lang, extensions in self.LANGUAGE_EXTENSIONS.items():
                    if ext in extensions:
                        language_counts[lang] += 1
                        break
                
                # Count lines for text files
                try:
                    if self._is_text_file(file_path):
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            total_lines += sum(1 for _ in f)
                except (IOError, OSError):
                    pass
        
        # Calculate language percentages
        total_lang_files = sum(language_counts.values())
        language_breakdown = {
            lang: (count / total_lang_files * 100) if total_lang_files > 0 else 0
            for lang, count in language_counts.most_common(10)
        }
        
        return total_files, total_lines, language_breakdown
    
    def _is_text_file(self, path: Path) -> bool:
        """Check if a file is a text file."""
        text_extensions = {
            '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.go', '.rs',
            '.c', '.cpp', '.h', '.hpp', '.rb', '.php', '.sh', '.bash',
            '.html', '.css', '.scss', '.json', '.yaml', '.yml', '.xml',
            '.md', '.txt', '.rst', '.toml', '.ini', '.cfg', '.env',
            '.sql', '.vue', '.svelte', '.astro',
        }
        return path.suffix.lower() in text_extensions
    
    def _check_complexity(self, path: Path) -> float:
        """Check code complexity score (0-100, higher is better)."""
        score = 100.0
        py_files = list(path.rglob('*.py'))
        
        if not py_files:
            return 80.0  # Default for non-Python projects
        
        total_complexity = 0
        file_count = 0
        
        for py_file in py_files:
            if any(excluded in str(py_file) for excluded in self.EXCLUDE_DIRS):
                continue
            
            try:
                complexity = self._estimate_file_complexity(py_file)
                total_complexity += complexity
                file_count += 1
                
                if complexity > 15:
                    self.issues.append({
                        "type": "complexity",
                        "file": str(py_file.relative_to(path)),
                        "message": f"High complexity ({complexity})",
                        "severity": "warning"
                    })
            except (IOError, OSError):
                pass
        
        if file_count == 0:
            return 80.0
        
        avg_complexity = total_complexity / file_count
        
        # Score decreases with higher complexity
        # Complexity of 5 = 100, complexity of 20 = 0
        score = max(0, min(100, 100 - (avg_complexity - 5) * 6.67))
        
        if avg_complexity > 10:
            self.recommendations.append("Consider refactoring complex functions to improve maintainability")
        
        return round(score, 1)
    
    def _estimate_file_complexity(self, file_path: Path) -> int:
        """Estimate cyclomatic complexity of a Python file."""
        complexity = 1  # Base complexity
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
            # Count decision points
            patterns = [
                r'\bif\b', r'\belif\b', r'\bfor\b', r'\bwhile\b',
                r'\band\b', r'\bor\b', r'\bexcept\b', r'\bwith\b',
                r'\?\s*:',  # Ternary in other languages
            ]
            
            for pattern in patterns:
                complexity += len(re.findall(pattern, content))
            
            # Count function definitions (each adds potential complexity)
            complexity += len(re.findall(r'\bdef\s+\w+', content))
            
        except (IOError, OSError):
            pass
        
        return complexity
    
    def _check_duplication(self, path: Path) -> float:
        """Check code duplication score (0-100, higher is better)."""
        # Simplified duplication check
        score = 85.0  # Default good score
        
        # Check for obvious duplication patterns
        py_files = list(path.rglob('*.py'))
        if len(py_files) < 5:
            return score
        
        # Sample check for duplicate lines
        line_counts: Counter = Counter()
        sample_size = min(20, len(py_files))
        
        for py_file in py_files[:sample_size]:
            try:
                with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        stripped = line.strip()
                        if stripped and not stripped.startswith('#'):
                            line_counts[stripped] += 1
            except (IOError, OSError):
                pass
        
        # Calculate duplication ratio
        total_lines = sum(line_counts.values())
        unique_lines = len(line_counts)
        
        if total_lines > 0:
            duplication_ratio = (total_lines - unique_lines) / total_lines
            score = max(0, 100 - duplication_ratio * 100)
        
        if score < 70:
            self.recommendations.append("Reduce code duplication by extracting common functionality")
        
        return round(score, 1)
    
    def _check_coverage(self, path: Path) -> float:
        """Check test coverage score (0-100)."""
        # Check for test files and coverage reports
        has_tests = bool(list(path.rglob('test_*.py')) or 
                        list(path.rglob('*_test.py')) or
                        list(path.rglob('tests/*.py')) or
                        list(path.rglob('spec/*.py')))
        
        has_coverage = (path / '.coverage').exists() or \
                      (path / 'coverage.xml').exists() or \
                      (path / 'htmlcov').exists()
        
        if has_coverage:
            return 80.0  # Assume good coverage if coverage file exists
        elif has_tests:
            return 60.0  # Tests exist but no coverage report
        else:
            self.recommendations.append("Add unit tests to improve code reliability")
            return 30.0
    
    def _check_documentation(self, path: Path) -> float:
        """Check documentation score (0-100)."""
        score = 0.0
        
        # Check for docstrings in Python files
        py_files = list(path.rglob('*.py'))
        if py_files:
            docstring_count = 0
            for py_file in py_files[:20]:  # Sample first 20 files
                try:
                    with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        if '"""' in content or "'''" in content:
                            docstring_count += 1
                except (IOError, OSError):
                    pass
            
            score = (docstring_count / min(20, len(py_files))) * 80
        
        # Bonus for docs directory
        if (path / 'docs').exists():
            score += 20
        
        if score < 50:
            self.recommendations.append("Add docstrings to improve code documentation")
        
        return min(100, round(score, 1))
    
    def _check_commit_frequency(self, path: Path) -> float:
        """Check commit frequency score (0-100)."""
        try:
            result = subprocess.run(
                ['git', 'log', '--oneline', '--since=30 days ago'],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                commits = len(result.stdout.strip().split('\n'))
                # Score based on commits per month
                # 30+ commits = 100, 0 commits = 0
                score = min(100, commits * 3.33)
                
                if commits < 5:
                    self.recommendations.append("Repository has low activity - consider more frequent commits")
                
                return round(score, 1)
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        
        return 50.0  # Default if git not available
    
    def _check_contributors(self, path: Path) -> float:
        """Check contributor count score (0-100)."""
        try:
            result = subprocess.run(
                ['git', 'shortlog', '-sn', '--all'],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                contributors = len(result.stdout.strip().split('\n'))
                # Score based on contributor count
                # 5+ contributors = 100, 1 contributor = 40
                score = min(100, 40 + contributors * 15)
                return round(score, 1)
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        
        return 50.0
    
    def _check_issue_resolution(self, path: Path) -> float:
        """Check issue resolution time score (0-100)."""
        # This would require GitHub API access
        # Return a default score for local analysis
        return 70.0
    
    def _check_pr_merge_time(self, path: Path) -> float:
        """Check PR merge time score (0-100)."""
        # This would require GitHub API access
        # Return a default score for local analysis
        return 70.0
    
    def _check_vulnerabilities(self, path: Path) -> float:
        """Check for known vulnerabilities (0-100, higher is better)."""
        score = 100.0
        
        # Check for requirements.txt with known vulnerable packages
        req_file = path / 'requirements.txt'
        if req_file.exists():
            # Simplified check - in production, would use safety or similar
            score = 90.0
        
        # Check for package.json
        pkg_file = path / 'package.json'
        if pkg_file.exists():
            # Would run npm audit in production
            score = 90.0
        
        return score
    
    def _check_dependency_health(self, path: Path) -> float:
        """Check dependency health score (0-100)."""
        score = 80.0
        
        # Check for lock files (indicates pinned dependencies)
        has_lock = (path / 'requirements.lock').exists() or \
                   (path / 'Pipfile.lock').exists() or \
                   (path / 'poetry.lock').exists() or \
                   (path / 'package-lock.json').exists() or \
                   (path / 'yarn.lock').exists()
        
        if has_lock:
            score = 95.0
        else:
            self.recommendations.append("Add dependency lock file for reproducible builds")
        
        return score
    
    def _check_secrets(self, path: Path) -> float:
        """Check for exposed secrets (0-100, higher is better)."""
        score = 100.0
        
        # Patterns for potential secrets
        secret_patterns = [
            (r'(?i)password\s*=\s*["\'][^"\']+["\']', 'hardcoded password'),
            (r'(?i)api_key\s*=\s*["\'][^"\']+["\']', 'hardcoded API key'),
            (r'(?i)secret\s*=\s*["\'][^"\']+["\']', 'hardcoded secret'),
            (r'(?i)token\s*=\s*["\'][^"\']+["\']', 'hardcoded token'),
            (r'-----BEGIN\s+RSA\s+PRIVATE\s+KEY-----', 'private key'),
            (r'(?i)aws_access_key_id\s*=\s*[A-Z0-9]{20}', 'AWS access key'),
        ]
        
        # Check a sample of files
        for ext in ['.py', '.js', '.ts', '.env', '.yaml', '.yml', '.json']:
            for file_path in list(path.rglob(f'*{ext}'))[:10]:
                if any(excluded in str(file_path) for excluded in self.EXCLUDE_DIRS):
                    continue
                
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                    for pattern, secret_type in secret_patterns:
                        if re.search(pattern, content):
                            score -= 20
                            self.issues.append({
                                "type": "secret_exposure",
                                "file": str(file_path.relative_to(path)),
                                "message": f"Potential {secret_type} found",
                                "severity": "critical"
                            })
                except (IOError, OSError):
                    pass
        
        return max(0, score)
    
    def _check_readme(self, path: Path) -> float:
        """Check README quality score (0-100)."""
        readme_path = None
        for name in ['README.md', 'README.rst', 'README.txt', 'readme.md']:
            if (path / name).exists():
                readme_path = path / name
                break
        
        if not readme_path:
            self.recommendations.append("Add a README.md file to document your project")
            return 0.0
        
        score = 40.0  # Base score for having README
        
        try:
            with open(readme_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read().lower()
            
            # Check for important sections
            if 'install' in content:
                score += 15
            if 'usage' in content or 'example' in content:
                score += 15
            if 'license' in content:
                score += 10
            if 'contribut' in content:
                score += 10
            if 'test' in content:
                score += 10
            
        except (IOError, OSError):
            pass
        
        return min(100, score)
    
    def _check_license(self, path: Path) -> float:
        """Check for license file (0-100)."""
        license_names = ['LICENSE', 'LICENSE.md', 'LICENSE.txt', 'license', 'COPYING']
        
        for name in license_names:
            if (path / name).exists():
                return 100.0
        
        self.recommendations.append("Add a LICENSE file to clarify usage rights")
        return 0.0
    
    def _check_contributing(self, path: Path) -> float:
        """Check for contributing guide (0-100)."""
        contributing_names = ['CONTRIBUTING.md', 'CONTRIBUTING', 'CONTRIBUTING.txt']
        
        for name in contributing_names:
            if (path / name).exists():
                return 100.0
        
        return 50.0  # Not critical, so give partial score
    
    def _check_changelog(self, path: Path) -> float:
        """Check for changelog (0-100)."""
        changelog_names = ['CHANGELOG.md', 'CHANGELOG', 'CHANGES.md', 'HISTORY.md']
        
        for name in changelog_names:
            if (path / name).exists():
                return 100.0
        
        return 50.0  # Not critical
    
    def _calculate_overall_score(self, metrics: HealthMetrics) -> float:
        """Calculate weighted overall health score."""
        weights = {
            'code_complexity': 0.12,
            'code_duplication': 0.08,
            'code_coverage': 0.10,
            'documentation': 0.08,
            'commit_frequency': 0.10,
            'contributor_count': 0.05,
            'issue_resolution_time': 0.05,
            'pr_merge_time': 0.05,
            'vulnerability_count': 0.12,
            'dependency_health': 0.08,
            'secret_exposure': 0.07,
            'readme_quality': 0.05,
            'license_present': 0.03,
            'contributing_guide': 0.01,
            'changelog_present': 0.01,
        }
        
        total_score = 0.0
        for metric, weight in weights.items():
            value = getattr(metrics, metric, 0)
            total_score += value * weight
        
        return round(total_score, 1)
