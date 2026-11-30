"""
job_searcher.py
---------------
Searches for DevOps/Cloud jobs on LinkedIn and Naukri using python-jobspy.
No login or API key required — uses public endpoints.
"""

import pandas as pd
from rich.console import Console

console = Console()


def search_jobs(keywords: list[str], location: str, results_wanted: int = 15, hours_old: int = 72) -> list[dict]:
    """
    Search LinkedIn + Naukri for jobs matching the given keywords in the given location.

    Returns a deduplicated list of job dicts.
    """
    try:
        from jobspy import scrape_jobs
    except ImportError:
        console.print("[red]❌ python-jobspy not installed. Run: pip install python-jobspy[/red]")
        return []

    all_frames = []

    for keyword in keywords:
        console.print(f"  🔎 Searching: [yellow]{keyword}[/yellow] in [cyan]{location}[/cyan]...")
        try:
            df = scrape_jobs(
                site_name=["linkedin", "naukri"],
                search_term=keyword,
                location=location,
                results_wanted=results_wanted,
                hours_old=hours_old,
            )
            if df is not None and not df.empty:
                console.print(f"     ✅ Found {len(df)} results")
                all_frames.append(df)
            else:
                console.print(f"     ⚠️  No results for '{keyword}'")
        except Exception as e:
            console.print(f"     ❌ Error searching '{keyword}': {e}")

    if not all_frames:
        return []

    combined = pd.concat(all_frames, ignore_index=True)

    # Deduplicate by URL
    if "job_url" in combined.columns:
        combined = combined.drop_duplicates(subset=["job_url"])

    # Keep only useful columns (handle missing gracefully)
    keep_cols = ["title", "company", "location", "description", "job_url", "date_posted", "job_type", "site"]
    available = [c for c in keep_cols if c in combined.columns]
    combined = combined[available]

    # Fill NaN so JSON conversion works cleanly
    combined = combined.fillna("")

    return combined.to_dict("records")
