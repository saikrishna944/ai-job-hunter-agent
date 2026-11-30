"""
tracker.py
----------
Logs every job you interact with to a local CSV file (data/jobs_applied.csv).
You can open this file in Excel to track your applications.
"""

import csv
import os
from datetime import datetime
from rich.console import Console

console  = Console()
LOG_FILE = "data/jobs_applied.csv"
HEADERS  = [
    "date", "site", "title", "company", "location",
    "ai_score", "ai_reason", "apply_url", "resume_tailored", "status"
]


def _ensure_file():
    """Create the CSV with headers if it doesn't exist."""
    os.makedirs("data", exist_ok=True)
    if not os.path.isfile(LOG_FILE):
        with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=HEADERS)
            writer.writeheader()


def log_application(job: dict, resume_tailored: bool = False, status: str = "Opened"):
    """
    Append one row to the tracking CSV.

    Parameters
    ----------
    job             : job dict from job_searcher
    resume_tailored : whether Rezi tailored resume was created
    status          : e.g. "Opened", "Applied", "Skipped", "Rejected", "Interview"
    """
    _ensure_file()
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        writer.writerow({
            "date":            datetime.now().strftime("%Y-%m-%d %H:%M"),
            "site":            job.get("site", ""),
            "title":           job.get("title", ""),
            "company":         job.get("company", ""),
            "location":        job.get("location", ""),
            "ai_score":        job.get("ai_score", ""),
            "ai_reason":       job.get("ai_reason", ""),
            "apply_url":       job.get("job_url", ""),
            "resume_tailored": "Yes" if resume_tailored else "No",
            "status":          status,
        })
    console.print(f"  [dim]📊 Logged to {LOG_FILE}[/dim]")


def update_status(apply_url: str, new_status: str):
    """
    Update the status of a previously logged application by its URL.
    Useful for marking jobs as 'Interview', 'Rejected', etc.
    """
    _ensure_file()
    rows = []
    updated = False

    with open(LOG_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("apply_url") == apply_url:
                row["status"] = new_status
                updated = True
            rows.append(row)

    if updated:
        with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=HEADERS)
            writer.writeheader()
            writer.writerows(rows)
        console.print(f"  ✅ Status updated to '[green]{new_status}[/green]' for: {apply_url}")
    else:
        console.print(f"  [yellow]⚠️  URL not found in log: {apply_url}[/yellow]")
