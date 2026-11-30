"""
tools/tracker_tool.py
----------------------
Tool: log_application / view_applications
The agent calls these to track your job applications.
"""

import csv
import os
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "jobs_applied.csv")
HEADERS  = ["date", "title", "company", "score", "apply_url", "status"]


def _ensure_file():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    if not os.path.isfile(LOG_FILE):
        with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=HEADERS).writeheader()


def log_application(job_title: str, company: str, apply_url: str, score: str = "Unknown", status: str = "Applied") -> str:
    """
    Log a job application to the local tracking file (jobs_applied.csv).

    Args:
        job_title: The title of the job applied to
        company: The company name
        apply_url: The URL of the job application
        score: AI score for this job (High/Medium/Low)
        status: Application status (Applied, Opened, Interview, Rejected)

    Returns:
        Confirmation that the application was logged.
    """
    _ensure_file()
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=HEADERS).writerow({
            "date":      datetime.now().strftime("%Y-%m-%d %H:%M"),
            "title":     job_title,
            "company":   company,
            "score":     score,
            "apply_url": apply_url,
            "status":    status,
        })
    return f"Logged: {job_title} @ {company} — Status: {status}"


def view_applications(status_filter: str = "") -> str:
    """
    View all logged job applications, optionally filtered by status.

    Args:
        status_filter: Optional filter e.g. 'Applied', 'Interview', 'Rejected'. Leave empty to see all.

    Returns:
        A formatted list of applications you have logged.
    """
    _ensure_file()
    rows = []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if not status_filter or row.get("status", "").lower() == status_filter.lower():
                rows.append(row)

    if not rows:
        msg = "No applications logged yet." if not status_filter else f"No applications with status '{status_filter}'."
        return msg

    lines = [f"Applications ({len(rows)} total):\n"]
    for r in rows:
        lines.append(f"- [{r['date']}] {r['title']} @ {r['company']} | Score: {r['score']} | Status: {r['status']}")
    return "\n".join(lines)
