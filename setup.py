#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HealthTrend Setup Configuration
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="healthtrend",
    version="1.0.0",
    author="gitstq",
    author_email="",
    description="🏥 Lightweight Terminal Repository Health Trend Tracking Engine | 轻量级终端代码库健康度趋势追踪引擎",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/healthtrend",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Quality Assurance",
        "Topic :: Software Development :: Version Control :: Git",
        "Topic :: System :: Monitoring",
        "Topic :: Terminals",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "healthtrend=healthtrend.cli:main",
        ],
    },
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ],
    },
    keywords="health trend tracking repository metrics git code-quality cli terminal",
    project_urls={
        "Bug Reports": "https://github.com/gitstq/healthtrend/issues",
        "Source": "https://github.com/gitstq/healthtrend",
    },
)
