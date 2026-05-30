#!/usr/bin/env python3
"""
Smart File Organizer - Main Entry Point
Watches directories and organizes files based on configurable rules.
"""

import click
import time
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from watcher import FileWatcher
from rule_engine import RuleEngine
from logger import AuditLogger

console = Console()


@click.command()
@click.option("--watch", "-w", type=click.Path(exists=True), help="Directory to watch")
@click.option("--scan", "-s", type=click.Path(exists=True), help="Scan directory once (no watching)")
@click.option("--config", "-c", default="config/rules.yaml", help="Path to rules config file")
@click.option("--dry-run", is_flag=True, default=False, help="Preview changes without applying")
@click.option("--verbose", "-v", is_flag=True, default=False, help="Verbose output")
def main(watch, scan, config, dry_run, verbose):
    """
    Smart File Organizer - Automatically classify and move files
    based on configurable rules with deduplication support.
    """
    banner = Text("🗂️  Smart File Organizer", style="bold cyan")
    console.print(Panel(banner, subtitle="[dim]Python Automation Tool[/dim]"))

    if dry_run:
        console.print("[yellow]⚠️  DRY RUN MODE — No files will be moved[/yellow]\n")

    # Load config and initialize components
    config_path = Path(config)
    if not config_path.exists():
        console.print(f"[red]Config file not found: {config}[/red]")
        raise SystemExit(1)

    engine = RuleEngine(config_path, dry_run=dry_run, verbose=verbose)
    logger = AuditLogger("logs/organizer.log")

    if scan:
        # One-shot scan mode
        console.print(f"[green]Scanning:[/green] {scan}")
        target = Path(scan)
        files = list(target.iterdir())
        console.print(f"Found {len(files)} items\n")
        for f in files:
            if f.is_file():
                result = engine.process(f)
                if result:
                    logger.log(result)
                    if verbose:
                        console.print(f"  ✅ {f.name} → {result['destination']}")
        console.print("\n[bold green]Scan complete.[/bold green]")

    elif watch:
        # Continuous watch mode
        console.print(f"[green]Watching:[/green] {watch}")
        console.print("Press [bold]Ctrl+C[/bold] to stop\n")
        watcher = FileWatcher(Path(watch), engine, logger)
        watcher.start()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            watcher.stop()
            console.print("\n[bold]Stopped.[/bold]")
    else:
        console.print("[red]Please provide --watch or --scan[/red]")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
