#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HealthTrend Report Generator
Generates reports in multiple formats
"""

from datetime import datetime
from typing import Dict, List, Optional, Any

from .models import HealthSnapshot, TrendReport, ProjectConfig


class ReportGenerator:
    """
    Generates health trend reports in multiple formats.
    
    Supported formats:
    - terminal: Colored terminal output
    - json: JSON format
    - markdown: Markdown format
    - html: HTML format with charts
    """
    
    # ANSI color codes for terminal
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
    }
    
    def generate(
        self,
        snapshots: List[HealthSnapshot],
        trend_report: TrendReport,
        project_config: Optional[ProjectConfig] = None,
        format: str = "terminal"
    ) -> str:
        """
        Generate a report in the specified format.
        
        Args:
            snapshots: List of health snapshots
            trend_report: Trend analysis report
            project_config: Optional project configuration
            format: Output format
            
        Returns:
            Formatted report string
        """
        generators = {
            "terminal": self._generate_terminal,
            "json": self._generate_json,
            "markdown": self._generate_markdown,
            "html": self._generate_html,
        }
        
        generator = generators.get(format, self._generate_terminal)
        return generator(snapshots, trend_report, project_config)
    
    def _colorize(self, text: str, color: str) -> str:
        """Apply ANSI color to text."""
        return f"{self.COLORS.get(color, '')}{text}{self.COLORS['reset']}"
    
    def _get_score_color(self, score: float) -> str:
        """Get color based on score."""
        if score >= 80:
            return "green"
        elif score >= 60:
            return "yellow"
        else:
            return "red"
    
    def _get_trend_icon(self, trend: str) -> str:
        """Get icon for trend direction."""
        icons = {
            "improving": "📈",
            "declining": "📉",
            "stable": "➡️",
        }
        return icons.get(trend, "➡️")
    
    def _generate_terminal(
        self,
        snapshots: List[HealthSnapshot],
        trend_report: TrendReport,
        project_config: Optional[ProjectConfig] = None
    ) -> str:
        """Generate terminal report with colors."""
        lines = []
        
        # Header
        lines.append("")
        lines.append(self._colorize("═" * 60, "cyan"))
        lines.append(self._colorize(f"  🏥 HealthTrend Report - {trend_report.project_name}", "bold"))
        lines.append(self._colorize("═" * 60, "cyan"))
        lines.append("")
        
        # Summary
        lines.append(self._colorize("📊 Summary", "bold"))
        lines.append("─" * 40)
        
        score_color = self._get_score_color(trend_report.latest_score)
        lines.append(f"  Current Score:    {self._colorize(f'{trend_report.latest_score:.1f}', score_color)}")
        lines.append(f"  Previous Score:   {trend_report.previous_score:.1f}")
        
        change_color = "green" if trend_report.score_change > 0 else "red" if trend_report.score_change < 0 else "white"
        change_sign = "+" if trend_report.score_change > 0 else ""
        lines.append(f"  Change:           {self._colorize(f'{change_sign}{trend_report.score_change:.1f}%', change_color)}")
        
        trend_icon = self._get_trend_icon(trend_report.score_trend)
        lines.append(f"  Trend:            {trend_icon} {trend_report.score_trend}")
        lines.append("")
        
        # Statistics
        lines.append(self._colorize("📈 Statistics", "bold"))
        lines.append("─" * 40)
        lines.append(f"  Period:           {trend_report.period_days} days")
        lines.append(f"  Data Points:      {trend_report.data_points}")
        lines.append(f"  Average Score:    {trend_report.average_score:.1f}")
        lines.append(f"  Best Score:       {trend_report.max_score:.1f}")
        lines.append(f"  Worst Score:      {trend_report.min_score:.1f}")
        lines.append("")
        
        # Improving Areas
        if trend_report.improving_areas:
            lines.append(self._colorize("✅ Improving Areas", "green"))
            lines.append("─" * 40)
            for area in trend_report.improving_areas[:5]:
                change = trend_report.metric_changes.get(area, 0)
                lines.append(f"  • {area}: +{change:.1f}%")
            lines.append("")
        
        # Declining Areas
        if trend_report.declining_areas:
            lines.append(self._colorize("⚠️  Declining Areas", "yellow"))
            lines.append("─" * 40)
            for area in trend_report.declining_areas[:5]:
                change = trend_report.metric_changes.get(area, 0)
                lines.append(f"  • {area}: {change:.1f}%")
            lines.append("")
        
        # Critical Issues
        if trend_report.critical_issues:
            lines.append(self._colorize("🚨 Critical Issues", "red"))
            lines.append("─" * 40)
            for issue in trend_report.critical_issues:
                lines.append(f"  • {issue}")
            lines.append("")
        
        # Prediction
        if trend_report.predicted_score_next_week is not None:
            pred_color = self._get_score_color(trend_report.predicted_score_next_week)
            lines.append(self._colorize("🔮 Prediction", "magenta"))
            lines.append("─" * 40)
            lines.append(f"  Next Week:        {self._colorize(f'{trend_report.predicted_score_next_week:.1f}', pred_color)}")
            lines.append("")
        
        # Footer
        lines.append(self._colorize("─" * 60, "cyan"))
        lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(self._colorize("═" * 60, "cyan"))
        lines.append("")
        
        return "\n".join(lines)
    
    def _generate_json(
        self,
        snapshots: List[HealthSnapshot],
        trend_report: TrendReport,
        project_config: Optional[ProjectConfig] = None
    ) -> str:
        """Generate JSON report."""
        import json
        
        report = {
            "project_name": trend_report.project_name,
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "current_score": trend_report.latest_score,
                "previous_score": trend_report.previous_score,
                "score_change": trend_report.score_change,
                "trend": trend_report.score_trend,
            },
            "statistics": {
                "period_days": trend_report.period_days,
                "data_points": trend_report.data_points,
                "average_score": trend_report.average_score,
                "max_score": trend_report.max_score,
                "min_score": trend_report.min_score,
            },
            "metrics": {
                "changes": trend_report.metric_changes,
                "trends": trend_report.metric_trends,
            },
            "insights": {
                "improving_areas": trend_report.improving_areas,
                "declining_areas": trend_report.declining_areas,
                "critical_issues": trend_report.critical_issues,
            },
            "prediction": {
                "next_week_score": trend_report.predicted_score_next_week,
            },
            "snapshots": [s.to_dict() for s in snapshots[-10:]],  # Last 10 snapshots
        }
        
        return json.dumps(report, indent=2, ensure_ascii=False)
    
    def _generate_markdown(
        self,
        snapshots: List[HealthSnapshot],
        trend_report: TrendReport,
        project_config: Optional[ProjectConfig] = None
    ) -> str:
        """Generate Markdown report."""
        lines = []
        
        # Header
        lines.append(f"# 🏥 HealthTrend Report - {trend_report.project_name}")
        lines.append("")
        lines.append(f"> Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        
        # Summary
        lines.append("## 📊 Summary")
        lines.append("")
        lines.append(f"| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| Current Score | **{trend_report.latest_score:.1f}** |")
        lines.append(f"| Previous Score | {trend_report.previous_score:.1f} |")
        
        change_sign = "+" if trend_report.score_change > 0 else ""
        lines.append(f"| Change | {change_sign}{trend_report.score_change:.1f}% |")
        lines.append(f"| Trend | {self._get_trend_icon(trend_report.score_trend)} {trend_report.score_trend} |")
        lines.append("")
        
        # Statistics
        lines.append("## 📈 Statistics")
        lines.append("")
        lines.append(f"- **Period:** {trend_report.period_days} days")
        lines.append(f"- **Data Points:** {trend_report.data_points}")
        lines.append(f"- **Average Score:** {trend_report.average_score:.1f}")
        lines.append(f"- **Best Score:** {trend_report.max_score:.1f}")
        lines.append(f"- **Worst Score:** {trend_report.min_score:.1f}")
        lines.append("")
        
        # Improving Areas
        if trend_report.improving_areas:
            lines.append("## ✅ Improving Areas")
            lines.append("")
            for area in trend_report.improving_areas[:5]:
                change = trend_report.metric_changes.get(area, 0)
                lines.append(f"- **{area}:** +{change:.1f}%")
            lines.append("")
        
        # Declining Areas
        if trend_report.declining_areas:
            lines.append("## ⚠️ Declining Areas")
            lines.append("")
            for area in trend_report.declining_areas[:5]:
                change = trend_report.metric_changes.get(area, 0)
                lines.append(f"- **{area}:** {change:.1f}%")
            lines.append("")
        
        # Critical Issues
        if trend_report.critical_issues:
            lines.append("## 🚨 Critical Issues")
            lines.append("")
            for issue in trend_report.critical_issues:
                lines.append(f"- {issue}")
            lines.append("")
        
        # Prediction
        if trend_report.predicted_score_next_week is not None:
            lines.append("## 🔮 Prediction")
            lines.append("")
            lines.append(f"**Next Week Score:** {trend_report.predicted_score_next_week:.1f}")
            lines.append("")
        
        return "\n".join(lines)
    
    def _generate_html(
        self,
        snapshots: List[HealthSnapshot],
        trend_report: TrendReport,
        project_config: Optional[ProjectConfig] = None
    ) -> str:
        """Generate HTML report with embedded chart."""
        
        # Prepare chart data
        labels = [s.timestamp[:10] for s in snapshots]
        scores = [s.overall_score for s in snapshots]
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HealthTrend Report - {trend_report.project_name}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #e0e0e0;
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .header {{
            text-align: center;
            padding: 30px 0;
            border-bottom: 2px solid #0f3460;
            margin-bottom: 30px;
        }}
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        .header .subtitle {{
            color: #888;
        }}
        .score-card {{
            background: linear-gradient(135deg, #0f3460 0%, #1a1a2e 100%);
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }}
        .score-main {{
            font-size: 4em;
            font-weight: bold;
            text-align: center;
        }}
        .score-good {{ color: #4ade80; }}
        .score-warning {{ color: #fbbf24; }}
        .score-bad {{ color: #f87171; }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-card {{
            background: #0f3460;
            border-radius: 10px;
            padding: 20px;
            text-align: center;
        }}
        .stat-value {{
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        .stat-label {{
            color: #888;
            font-size: 0.9em;
        }}
        .chart-container {{
            background: #0f3460;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 30px;
        }}
        .section {{
            background: #0f3460;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
        }}
        .section h2 {{
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 1px solid #1a1a2e;
        }}
        .metric-item {{
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #1a1a2e;
        }}
        .positive {{ color: #4ade80; }}
        .negative {{ color: #f87171; }}
        .footer {{
            text-align: center;
            padding: 20px;
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏥 HealthTrend Report</h1>
            <p class="subtitle">{trend_report.project_name}</p>
            <p class="subtitle">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="score-card">
            <div class="score-main {'score-good' if trend_report.latest_score >= 80 else 'score-warning' if trend_report.latest_score >= 60 else 'score-bad'}">
                {trend_report.latest_score:.1f}
            </div>
            <p style="text-align: center; color: #888;">Current Health Score</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value {'positive' if trend_report.score_change > 0 else 'negative' if trend_report.score_change < 0 else ''}">{'+' if trend_report.score_change > 0 else ''}{trend_report.score_change:.1f}%</div>
                <div class="stat-label">Score Change</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{trend_report.average_score:.1f}</div>
                <div class="stat-label">Average Score</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{trend_report.data_points}</div>
                <div class="stat-label">Data Points</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{trend_report.period_days}</div>
                <div class="stat-label">Days Tracked</div>
            </div>
        </div>
        
        <div class="chart-container">
            <canvas id="scoreChart"></canvas>
        </div>
        
        <div class="section">
            <h2>📈 Metric Changes</h2>
            {''.join([f'<div class="metric-item"><span>{k}</span><span class="{"positive" if v > 0 else "negative"}">{"+" if v > 0 else ""}{v:.1f}%</span></div>' for k, v in sorted(trend_report.metric_changes.items(), key=lambda x: x[1], reverse=True)[:10]])}
        </div>
        
        {f'''<div class="section">
            <h2>🚨 Critical Issues</h2>
            {''.join([f'<div class="metric-item"><span>{issue}</span></div>' for issue in trend_report.critical_issues])}
        </div>''' if trend_report.critical_issues else ''}
        
        <div class="footer">
            <p>HealthTrend v1.0.0 | MIT License</p>
        </div>
    </div>
    
    <script>
        const ctx = document.getElementById('scoreChart').getContext('2d');
        new Chart(ctx, {{
            type: 'line',
            data: {{
                labels: {labels},
                datasets: [{{
                    label: 'Health Score',
                    data: {scores},
                    borderColor: '#4ade80',
                    backgroundColor: 'rgba(74, 222, 128, 0.1)',
                    fill: true,
                    tension: 0.4
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        display: false
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: false,
                        min: 0,
                        max: 100,
                        grid: {{
                            color: 'rgba(255,255,255,0.1)'
                        }},
                        ticks: {{
                            color: '#888'
                        }}
                    }},
                    x: {{
                        grid: {{
                            color: 'rgba(255,255,255,0.1)'
                        }},
                        ticks: {{
                            color: '#888'
                        }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>"""
        
        return html
