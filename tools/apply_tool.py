"""
tools/apply_tool.py
--------------------
Tool: open_apply_page
The agent calls this to open the job application in the user's browser.
"""

import webbrowser


def open_apply_page(job_url: str, job_title: str = "", company: str = "") -> str:
    """
    Open the job application page in the user's default browser so they can review and submit.

    Args:
        job_url: The direct URL to the job application page
        job_title: The title of the job (for confirmation message)
        company: The company name (for confirmation message)

    Returns:
        Confirmation that the browser was opened.
    """
    if not job_url:
        return "No URL provided. Please search for jobs first to get an apply link."

    try:
        webbrowser.open(job_url)
        label = f"{job_title} @ {company}" if job_title else job_url
        return (
            f"Browser opened for: {label}\n"
            f"URL: {job_url}\n\n"
            f"Please review the job page and click Apply/Submit when ready."
        )
    except Exception as e:
        return f"Could not open browser: {str(e)}. Manually visit: {job_url}"
