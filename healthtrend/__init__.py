#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HealthTrend - Lightweight Terminal Repository Health Trend Tracking Engine
轻量级终端代码库健康度趋势追踪引擎

A CLI tool for tracking repository health metrics over time,
identifying degradation patterns, and generating trend reports.
"""

__version__ = "1.0.0"
__author__ = "gitstq"
__license__ = "MIT"

from .core import HealthTrendEngine
from .tracker import HealthTracker
from .analyzer import TrendAnalyzer
from .reporter import ReportGenerator
from .storage import DataStorage
from .cli import main

__all__ = [
    "HealthTrendEngine",
    "HealthTracker", 
    "TrendAnalyzer",
    "ReportGenerator",
    "DataStorage",
    "main",
]
