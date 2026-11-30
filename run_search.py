"""
run_search.py
-------------
Non-interactive demo: searches jobs + AI scores them + shows the table.
Run this to see the agent working WITHOUT needing to interact.
No Rezi key needed.
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

os.environ["PYTHONUTF8"] = "1"

from rich.console import Console
from rich.table   import Table
from rich.panel   import Panel
from rich         import box

import config
from modules.job_searcher import search_jobs
from modules.job_scorer   import score_jobs

console = Console()

def load_profile():
    with open("data/my_profile.txt", "r", encoding="utf-8") as f:
        return f.read()

def display_jobs(jobs):
    table = Table(
        title=f"Jobs Found in {config.JOB_LOCATION}",
        show_lines=True,
        box=box.ROUNDED,
        expand=True,
    )
    table.add_column("#",       style="cyan bold", width=4,  justify="right")
    table.add_column("Score",   width=8,  justify="center")
    table.add_column("Title",   style="white bold", width=30)
    table.add_column("Company", style="yellow",     width=22)
    table.add_column("Site",    style="dim",        width=10)
    table.add_column("AI Reason", style="dim",      width=42)

    colors = {"High": "green", "Medium": "yellow", "Low": "red"}
    for i, job in enumerate(jobs, 1):
        score = job.get("ai_score", "?")
        c = colors.get(score, "white")
        table.add_row(
            str(i),
            f"[{c}]{score}[/{c}]",
            job.get("title", "")[:28],
            job.get("company", "")[:20],
            job.get("site", ""),
            job.get("ai_reason", "")[:40],
        )
    console.print(table)

console.print(Panel.fit(
    "[bold blue]Job Agent — Search & Score Preview[/bold blue]\n"
    f"[dim]DevOps/Cloud Engineer jobs in [cyan]{config.JOB_LOCATION}[/cyan][/dim]",
    border_style="blue",
))

console.rule("[cyan]Step 1 — Searching jobs[/cyan]")
jobs = search_jobs(
    keywords=config.JOB_KEYWORDS,
    location=config.JOB_LOCATION,
    results_wanted=config.RESULTS_WANTED,
    hours_old=config.HOURS_OLD,
)
console.print(f"[green]Found {len(jobs)} unique jobs[/green]")

if not jobs:
    console.print("[red]No jobs found. Try increasing HOURS_OLD in config.py[/red]")
    sys.exit(0)

console.rule("[cyan]Step 2 — AI scoring[/cyan]")
profile     = load_profile()
scored_jobs = score_jobs(jobs, profile, config.GEMINI_API_KEY)
console.print("[green]Scoring complete![/green]")

console.rule("[cyan]Results[/cyan]")
display_jobs(scored_jobs)

high   = sum(1 for j in scored_jobs if j.get("ai_score") == "High")
medium = sum(1 for j in scored_jobs if j.get("ai_score") == "Medium")
low    = sum(1 for j in scored_jobs if j.get("ai_score") == "Low")

console.print(f"\n[bold]Summary:[/bold] [green]{high} High[/green]  [yellow]{medium} Medium[/yellow]  [red]{low} Low[/red] matches\n")
console.print("[dim]To apply: run [cyan]agent.py[/cyan] in your PowerShell window[/dim]")
