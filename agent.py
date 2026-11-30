"""
agent.py
--------
Main entry point for the Job Agent.

HOW TO RUN:
    python agent.py

WHAT IT DOES:
  1. Searches Naukri + LinkedIn for DevOps/Cloud Engineer jobs in Hyderabad
  2. Uses Gemini AI to score each job based on your profile
  3. Displays a ranked table — you pick which job to apply to
  4. Tailors your Rezi.ai resume for that specific job (FREE)
  5. Opens the application page in your browser
  6. Logs everything to data/jobs_applied.csv
"""

import sys
import os

# ── Ensure we can import modules from project root ──────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich import box

import config
from modules.job_searcher  import search_jobs
from modules.job_scorer    import score_jobs
from modules.resume_tailor import tailor_resume
from modules.apply_opener  import open_apply_page
from modules.tracker       import log_application, update_status

console = Console()


# ── Helpers ──────────────────────────────────────────────────────────────────

def load_profile() -> str:
    profile_path = os.path.join(os.path.dirname(__file__), "data", "my_profile.txt")
    if not os.path.isfile(profile_path):
        console.print("[red]❌ Profile file not found: data/my_profile.txt[/red]")
        console.print("[yellow]   Please create it and add your skills. See README.md[/yellow]")
        sys.exit(1)
    with open(profile_path, "r", encoding="utf-8") as f:
        return f.read()


def display_jobs(jobs: list[dict]):
    """Render a colour-coded table of scored jobs."""
    table = Table(
        title=f"🔍 Jobs Found — [cyan]{config.JOB_LOCATION}[/cyan]",
        show_lines=True,
        box=box.ROUNDED,
        expand=True,
    )
    table.add_column("#",        style="cyan bold", width=4,  justify="right")
    table.add_column("Score",    width=8,  justify="center")
    table.add_column("Title",    style="white bold", width=28)
    table.add_column("Company",  style="yellow",     width=20)
    table.add_column("Site",     style="dim",        width=10)
    table.add_column("Posted",   style="dim",        width=12)
    table.add_column("AI Reason",style="dim",        width=38)

    score_color = {"High": "green", "Medium": "yellow", "Low": "red"}

    for i, job in enumerate(jobs, 1):
        score = job.get("ai_score", "?")
        color = score_color.get(score, "white")
        table.add_row(
            str(i),
            f"[{color}]{score}[/{color}]",
            job.get("title", ""),
            job.get("company", ""),
            job.get("site", ""),
            str(job.get("date_posted", ""))[:10],
            job.get("ai_reason", ""),
        )
    console.print(table)


def check_keys():
    """Warn user if API keys are still placeholders."""
    warnings = []
    if config.GEMINI_API_KEY.startswith("YOUR_"):
        warnings.append("⚠️  [yellow]Gemini API key not set[/yellow] → AI scoring will be skipped\n"
                        "   Get a FREE key at: https://aistudio.google.com/app/apikey")
    if config.REZI_API_KEY.startswith("rz_live_YOUR"):
        warnings.append("⚠️  [yellow]Rezi API key not set[/yellow] → Resume tailoring will be skipped\n"
                        "   Get your key at: https://api.rezi.ai")
    if config.REZI_RESUME_ID.startswith("YOUR_"):
        warnings.append("⚠️  [yellow]Rezi Resume ID not set[/yellow] → Resume tailoring will be skipped\n"
                        "   Find it in the URL when you open your resume at app.rezi.ai")

    if warnings:
        console.print(Panel(
            "\n".join(warnings) + "\n\n[dim]Edit config.py to add your keys.[/dim]",
            title="[bold yellow]Configuration Warnings[/bold yellow]",
            border_style="yellow",
        ))
        if not Confirm.ask("Continue anyway (jobs will still be found and displayed)?", default=True):
            sys.exit(0)


# ── Main loop ────────────────────────────────────────────────────────────────

def main():
    console.print(Panel.fit(
        "[bold blue]🤖 Job Agent[/bold blue]\n"
        f"[dim]Searching for DevOps/Cloud Engineer jobs in [cyan]{config.JOB_LOCATION}[/cyan][/dim]",
        border_style="blue",
    ))

    # ── 0. Check API keys ────────────────────────────────────────────────────
    check_keys()

    # ── 1. Load candidate profile ────────────────────────────────────────────
    console.rule("[cyan]Step 1 — Loading your profile[/cyan]")
    profile = load_profile()
    console.print(f"[green]✅ Profile loaded[/green]")

    # ── 2. Search for jobs ───────────────────────────────────────────────────
    console.rule("[cyan]Step 2 — Searching for jobs[/cyan]")
    jobs = search_jobs(
        keywords=config.JOB_KEYWORDS,
        location=config.JOB_LOCATION,
        results_wanted=config.RESULTS_WANTED,
        hours_old=config.HOURS_OLD,
    )

    if not jobs:
        console.print("[red]❌ No jobs found. Try increasing HOURS_OLD in config.py or changing keywords.[/red]")
        sys.exit(0)

    console.print(f"[green]✅ Total unique jobs found: {len(jobs)}[/green]")

    # ── 3. AI score jobs ─────────────────────────────────────────────────────
    console.rule("[cyan]Step 3 — AI scoring jobs[/cyan]")
    scored_jobs = score_jobs(jobs, profile, config.GEMINI_API_KEY)
    console.print(f"[green]✅ Scoring complete[/green]")

    # ── 4. Display results ───────────────────────────────────────────────────
    console.rule("[cyan]Step 4 — Results[/cyan]")
    display_jobs(scored_jobs)

    # ── 5. Interactive apply loop ────────────────────────────────────────────
    console.print("\n[bold]Enter the [cyan]job number[/cyan] to apply, or [red]'q'[/red] to quit.[/bold]")

    while True:
        choice = Prompt.ask("\nYour choice")

        if choice.strip().lower() in ("q", "quit", "exit"):
            console.print("[dim]Goodbye! Check data/jobs_applied.csv to review your session.[/dim]")
            break

        try:
            idx      = int(choice.strip()) - 1
            selected = scored_jobs[idx]
        except (ValueError, IndexError):
            console.print("[red]Invalid choice. Enter a number from the table or 'q' to quit.[/red]")
            continue

        console.print(Panel(
            f"[bold white]{selected.get('title', '')}[/bold white]\n"
            f"[yellow]{selected.get('company', '')}[/yellow]  ·  {selected.get('location', '')}\n"
            f"Score: [green]{selected.get('ai_score', '')}[/green]  —  {selected.get('ai_reason', '')}",
            title="Selected Job",
            border_style="green",
        ))

        # ── 5a. Tailor resume ────────────────────────────────────────────────
        console.rule("[cyan]Tailoring Resume[/cyan]")
        result = tailor_resume(
            job_title=selected.get("title", ""),
            job_description=selected.get("description", ""),
            rezi_api_key=config.REZI_API_KEY,
            rezi_resume_id=config.REZI_RESUME_ID,
        )

        resume_tailored = result.get("success", False)
        if resume_tailored:
            console.print(f"  [green]View tailored resume →[/green] {result['resume_url']}")

        # ── 5b. Open apply page ──────────────────────────────────────────────
        console.rule("[cyan]Opening Apply Page[/cyan]")
        open_apply_page(selected.get("job_url", ""))

        # ── 5c. Log to CSV ───────────────────────────────────────────────────
        log_application(selected, resume_tailored=resume_tailored, status="Opened")

        # ── 5d. Status update (optional) ─────────────────────────────────────
        console.print("\n[dim]After you submit the application, update the status:[/dim]")
        status_choice = Prompt.ask(
            "Mark this application as",
            choices=["Applied", "Skipped", "Later", "s"],
            default="Applied",
        )
        if status_choice not in ("s", "Later"):
            update_status(selected.get("job_url", ""), status_choice)

        # ── Continue? ────────────────────────────────────────────────────────
        if not Confirm.ask("\nApply to another job from the list?", default=True):
            break

    console.rule("[bold blue]✅ Session Complete[/bold blue]")
    console.print(f"[dim]Your application log: [cyan]data/jobs_applied.csv[/cyan][/dim]\n")


if __name__ == "__main__":
    main()
