"""
tools/job_search_tool.py
-------------------------
Tool: search_jobs
The agent calls this whenever it wants to find jobs.
"""

from jobspy import scrape_jobs
import pandas as pd

# Global cache of the latest discovered jobs
LAST_SEARCHED_JOBS = []


def search_jobs(keywords: str, location: str = "Hyderabad", results_wanted: int = 10) -> str:
    """
    Search for IT / Engineering / Support job listings on LinkedIn and Naukri.

    Args:
        keywords: Job title or role (e.g. 'DevOps Engineer', 'Cloud Engineer', 'SRE', 'Site Support', 'Service Desk', 'Network Engineer')
        location: City to search in (e.g. 'Hyderabad', 'Bangalore', 'Remote', etc.)
        results_wanted: Number of listings to retrieve (default 10)

    Returns:
        A formatted string listing found jobs with their titles, companies, and URLs.
    """
    try:
        df = scrape_jobs(
            site_name=["linkedin", "naukri"],
            search_term=keywords,
            location=location,
            results_wanted=results_wanted,
            hours_old=168,  # search last 7 days for broader availability
        )

        if df is None or df.empty:
            return f"No jobs found for '{keywords}' in {location}. Try different keywords or a wider time range."

        df = df.fillna("")
        jobs = df[["title", "company", "location", "job_url", "site"]].to_dict("records")

        # Save to global cache so UI and CLI can instantly open them by number
        global LAST_SEARCHED_JOBS
        LAST_SEARCHED_JOBS.clear()
        LAST_SEARCHED_JOBS.extend(jobs)

        lines = [f"Found {len(jobs)} jobs for '{keywords}' in {location}:\n"]
        for i, job in enumerate(jobs, 1):
            lines.append(
                f"{i}. [{job['site'].upper()}] {job['title']} @ {job['company']}\n"
                f"   Location: {job['location']}\n"
                f"   Apply: {job['job_url']}\n"
            )
        return "\n".join(lines)

    except Exception as e:
        return f"Error searching jobs: {str(e)}"
