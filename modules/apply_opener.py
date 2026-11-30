"""
apply_opener.py
---------------
Opens the job application page in the default system browser
so the user can review and click Submit themselves.
"""

import webbrowser
from rich.console import Console

console = Console()


def open_apply_page(apply_url: str):
    """
    Opens the job application URL in the default browser.
    The user is responsible for reviewing and submitting the form.
    """
    if not apply_url:
        console.print("  [red]❌ No apply URL found for this job. Try visiting the company site directly.[/red]")
        return

    console.print(f"\n  🌐 Opening application page in your browser...")
    console.print(f"  [dim]URL: {apply_url}[/dim]")
    webbrowser.open(apply_url)
    console.print("  [green]✅ Browser launched! Review the page, attach your resume, and click Submit.[/green]")
