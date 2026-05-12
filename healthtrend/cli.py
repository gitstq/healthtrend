#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HealthTrend CLI
Command-line interface for health trend tracking
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .core import HealthTrendEngine
from .models import ProjectConfig


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser."""
    parser = argparse.ArgumentParser(
        prog="healthtrend",
        description="🏥 Lightweight Terminal Repository Health Trend Tracking Engine | 轻量级终端代码库健康度趋势追踪引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  healthtrend add myproject /path/to/repo     Add a project to track
  healthtrend track myproject                 Perform health check
  healthtrend report myproject                Generate trend report
  healthtrend compare proj1 proj2             Compare multiple projects
  healthtrend list                            List all tracked projects
  healthtrend alerts myproject                Show health alerts
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Add project command
    add_parser = subparsers.add_parser("add", help="Add a project to track")
    add_parser.add_argument("name", help="Project name/identifier")
    add_parser.add_argument("path", help="Path to the repository")
    add_parser.add_argument("--schedule", "-s", default="daily", 
                           choices=["daily", "weekly", "monthly"],
                           help="Tracking schedule (default: daily)")
    add_parser.add_argument("--threshold", "-t", type=float, default=10.0,
                           help="Alert threshold percentage (default: 10)")
    
    # Remove project command
    remove_parser = subparsers.add_parser("remove", help="Remove a tracked project")
    remove_parser.add_argument("name", help="Project name to remove")
    
    # Track command
    track_parser = subparsers.add_parser("track", help="Perform health check")
    track_parser.add_argument("name", nargs="?", help="Project name (optional, tracks all if not specified)")
    track_parser.add_argument("--all", "-a", action="store_true", help="Track all projects")
    
    # Report command
    report_parser = subparsers.add_parser("report", help="Generate trend report")
    report_parser.add_argument("name", help="Project name")
    report_parser.add_argument("--format", "-f", default="terminal",
                              choices=["terminal", "json", "markdown", "html"],
                              help="Output format (default: terminal)")
    report_parser.add_argument("--days", "-d", type=int, default=30,
                              help="Number of days to analyze (default: 30)")
    report_parser.add_argument("--output", "-o", help="Output file path")
    
    # Compare command
    compare_parser = subparsers.add_parser("compare", help="Compare multiple projects")
    compare_parser.add_argument("projects", nargs="+", help="Project names to compare")
    compare_parser.add_argument("--days", "-d", type=int, default=30,
                               help="Number of days to analyze (default: 30)")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List all tracked projects")
    list_parser.add_argument("--json", "-j", action="store_true", help="Output as JSON")
    
    # Alerts command
    alerts_parser = subparsers.add_parser("alerts", help="Show health alerts")
    alerts_parser.add_argument("name", help="Project name")
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export health data")
    export_parser.add_argument("name", help="Project name")
    export_parser.add_argument("--format", "-f", default="json",
                              choices=["json", "csv"],
                              help="Export format (default: json)")
    export_parser.add_argument("--output", "-o", help="Output file path")
    
    # Clean command
    clean_parser = subparsers.add_parser("clean", help="Clean old data")
    clean_parser.add_argument("--days", "-d", type=int, default=365,
                             help="Delete data older than days (default: 365)")
    
    # Version
    parser.add_argument("--version", "-v", action="version", version="%(prog)s 1.0.0")
    
    return parser


def main(args: Optional[list] = None) -> int:
    """
    Main entry point for CLI.
    
    Args:
        args: Command-line arguments (defaults to sys.argv)
        
    Returns:
        Exit code
    """
    parser = create_parser()
    parsed_args = parser.parse_args(args)
    
    if not parsed_args.command:
        parser.print_help()
        return 0
    
    engine = HealthTrendEngine()
    
    try:
        if parsed_args.command == "add":
            return _cmd_add(engine, parsed_args)
        elif parsed_args.command == "remove":
            return _cmd_remove(engine, parsed_args)
        elif parsed_args.command == "track":
            return _cmd_track(engine, parsed_args)
        elif parsed_args.command == "report":
            return _cmd_report(engine, parsed_args)
        elif parsed_args.command == "compare":
            return _cmd_compare(engine, parsed_args)
        elif parsed_args.command == "list":
            return _cmd_list(engine, parsed_args)
        elif parsed_args.command == "alerts":
            return _cmd_alerts(engine, parsed_args)
        elif parsed_args.command == "export":
            return _cmd_export(engine, parsed_args)
        elif parsed_args.command == "clean":
            return _cmd_clean(engine, parsed_args)
        else:
            parser.print_help()
            return 1
    
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        return 1


def _cmd_add(engine: HealthTrendEngine, args) -> int:
    """Handle add command."""
    path = Path(args.path).resolve()
    
    if not path.exists():
        print(f"❌ Path does not exist: {path}")
        return 1
    
    config = engine.add_project(
        name=args.name,
        path=str(path),
        schedule=args.schedule,
        alert_threshold=args.threshold
    )
    
    print(f"✅ Project '{args.name}' added successfully")
    print(f"   Path: {config.path}")
    print(f"   Schedule: {config.schedule}")
    print(f"   Alert Threshold: {config.alert_threshold}%")
    return 0


def _cmd_remove(engine: HealthTrendEngine, args) -> int:
    """Handle remove command."""
    if engine.remove_project(args.name):
        print(f"✅ Project '{args.name}' removed")
        return 0
    else:
        print(f"❌ Project '{args.name}' not found")
        return 1


def _cmd_track(engine: HealthTrendEngine, args) -> int:
    """Handle track command."""
    if args.all or not args.name:
        results = engine.track_all()
        if not results:
            print("⚠️  No projects to track")
            return 0
        
        print(f"📊 Tracked {len(results)} projects:\n")
        for name, snapshot in results.items():
            score_color = _get_score_indicator(snapshot.overall_score)
            print(f"  {name}: {score_color} {snapshot.overall_score:.1f}")
        return 0
    else:
        snapshot = engine.track_project(args.name)
        if not snapshot:
            print(f"❌ Project '{args.name}' not found or disabled")
            return 1
        
        print(f"📊 Health check for '{args.name}':")
        print(f"   Overall Score: {snapshot.overall_score:.1f}")
        print(f"   Files: {snapshot.total_files}")
        print(f"   Lines: {snapshot.total_lines}")
        
        if snapshot.issues:
            print(f"\n   ⚠️  Issues ({len(snapshot.issues)}):")
            for issue in snapshot.issues[:5]:
                print(f"      • {issue.get('message', issue.get('type', 'Unknown'))}")
        
        if snapshot.recommendations:
            print(f"\n   💡 Recommendations:")
            for rec in snapshot.recommendations[:5]:
                print(f"      • {rec}")
        
        return 0


def _cmd_report(engine: HealthTrendEngine, args) -> int:
    """Handle report command."""
    report = engine.generate_report(
        name=args.name,
        format=args.format,
        days=args.days
    )
    
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(report, encoding='utf-8')
        print(f"✅ Report saved to: {output_path}")
    else:
        print(report)
    
    return 0


def _cmd_compare(engine: HealthTrendEngine, args) -> int:
    """Handle compare command."""
    reports = engine.compare_projects(args.projects, args.days)
    
    if not reports:
        print("❌ No data available for comparison")
        return 1
    
    print("📊 Project Comparison\n")
    print(f"{'Project':<20} {'Score':<10} {'Trend':<12} {'Change':<10}")
    print("─" * 52)
    
    for name, report in reports.items():
        trend_icon = _get_trend_icon(report.score_trend)
        change_str = f"{'+' if report.score_change > 0 else ''}{report.score_change:.1f}%"
        print(f"{name:<20} {report.latest_score:<10.1f} {trend_icon} {report.score_trend:<10} {change_str:<10}")
    
    return 0


def _cmd_list(engine: HealthTrendEngine, args) -> int:
    """Handle list command."""
    projects = engine.list_projects()
    
    if not projects:
        print("📋 No projects tracked yet")
        print("   Use 'healthtrend add <name> <path>' to add a project")
        return 0
    
    if args.json:
        import json
        print(json.dumps(projects, indent=2))
    else:
        print("📋 Tracked Projects\n")
        print(f"{'Name':<20} {'Score':<10} {'Schedule':<10} {'Last Check':<20}")
        print("─" * 60)
        
        for p in projects:
            score = f"{p['latest_score']:.1f}" if p['latest_score'] else "N/A"
            last_check = p['last_check'][:19] if p['last_check'] else "Never"
            status = "✅" if p['enabled'] else "⏸️"
            print(f"{status} {p['name']:<18} {score:<10} {p['schedule']:<10} {last_check:<20}")
    
    return 0


def _cmd_alerts(engine: HealthTrendEngine, args) -> int:
    """Handle alerts command."""
    alerts = engine.get_alerts(args.name)
    
    if not alerts:
        print(f"✅ No alerts for '{args.name}'")
        return 0
    
    print(f"🚨 Alerts for '{args.name}':\n")
    
    for alert in alerts:
        severity_icon = "🔴" if alert["severity"] == "critical" else "🟡"
        print(f"  {severity_icon} [{alert['type']}] {alert['message']}")
    
    return 0


def _cmd_export(engine: HealthTrendEngine, args) -> int:
    """Handle export command."""
    data = engine.storage.export_data(args.name, args.format)
    
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(data, encoding='utf-8')
        print(f"✅ Data exported to: {output_path}")
    else:
        print(data)
    
    return 0


def _cmd_clean(engine: HealthTrendEngine, args) -> int:
    """Handle clean command."""
    deleted = engine.storage.delete_old_snapshots(args.days)
    print(f"🧹 Cleaned {deleted} old snapshots")
    return 0


def _get_score_indicator(score: float) -> str:
    """Get score indicator emoji."""
    if score >= 80:
        return "🟢"
    elif score >= 60:
        return "🟡"
    else:
        return "🔴"


def _get_trend_icon(trend: str) -> str:
    """Get trend icon."""
    icons = {
        "improving": "📈",
        "declining": "📉",
        "stable": "➡️",
    }
    return icons.get(trend, "➡️")


if __name__ == "__main__":
    sys.exit(main())
