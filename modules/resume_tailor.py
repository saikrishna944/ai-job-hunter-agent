"""
resume_tailor.py
----------------
Calls the Rezi.ai API to tailor your existing resume to a specific job.
Rezi resume creation is FREE. Export to DOCX costs $0.70 (optional).
"""

import requests
from rich.console import Console

console = Console()

REZI_BASE = "https://api.rezi.ai/v1/rezi-api"


def tailor_resume(job_title: str, job_description: str, rezi_api_key: str, rezi_resume_id: str) -> dict:
    """
    Tailors the existing Rezi resume to a specific job description.

    Returns a dict with:
      - 'resume_url': Link to view the tailored resume in Rezi dashboard
      - 'tailored_id': Rezi ID of the new tailored resume (for export later)
      - 'success': bool
    """
    if not rezi_api_key or rezi_api_key.startswith("rz_live_YOUR"):
        console.print("[yellow]⚠️  Rezi API key not set. Skipping resume tailoring.[/yellow]")
        return {"success": False, "resume_url": "", "tailored_id": ""}

    if not rezi_resume_id or rezi_resume_id.startswith("YOUR_"):
        console.print("[yellow]⚠️  Rezi Resume ID not set. Skipping resume tailoring.[/yellow]")
        return {"success": False, "resume_url": "", "tailored_id": ""}

    headers = {
        "Authorization": f"Bearer {rezi_api_key}",
        "Content-Type":  "application/json",
    }

    # ── Step 1: Fetch base resume details ──────────────────────────────────────
    console.print(f"  📄 Fetching your base resume from Rezi (ID: {rezi_resume_id})...")
    try:
        get_resp = requests.get(
            f"{REZI_BASE}/resumes/{rezi_resume_id}",
            headers=headers,
            timeout=15,
        )
        get_resp.raise_for_status()
        base_resume = get_resp.json()
        console.print("  ✅ Base resume fetched successfully")
    except requests.HTTPError as e:
        console.print(f"  [red]❌ Could not fetch base resume: {e}[/red]")
        return {"success": False, "resume_url": "", "tailored_id": ""}
    except Exception as e:
        console.print(f"  [red]❌ Rezi connection error: {e}[/red]")
        return {"success": False, "resume_url": "", "tailored_id": ""}

    # ── Step 2: Create a tailored resume copy ──────────────────────────────────
    console.print(f"  ✍️  Tailoring resume for: [yellow]{job_title}[/yellow]...")
    try:
        create_payload = {
            "name": f"Tailored – {job_title}",
            "job_title_targeted": job_title,
            "job_description": job_description[:3000],      # Rezi accepts up to 3000 chars
        }

        create_resp = requests.post(
            f"{REZI_BASE}/resumes",
            json=create_payload,
            headers=headers,
            timeout=20,
        )
        create_resp.raise_for_status()
        new_resume = create_resp.json()
        tailored_id  = new_resume.get("id", "")
        resume_url   = f"https://app.rezi.ai/resumes/{tailored_id}"

        console.print(f"  ✅ Tailored resume created! → [link={resume_url}]{resume_url}[/link]")
        return {"success": True, "resume_url": resume_url, "tailored_id": tailored_id}

    except requests.HTTPError as e:
        console.print(f"  [red]❌ Could not create tailored resume: {e} — {e.response.text}[/red]")
        return {"success": False, "resume_url": "", "tailored_id": ""}
    except Exception as e:
        console.print(f"  [red]❌ Unexpected error: {e}[/red]")
        return {"success": False, "resume_url": "", "tailored_id": ""}


def export_resume_docx(tailored_id: str, rezi_api_key: str, output_path: str = "data/tailored_resume.docx") -> bool:
    """
    (Optional — costs $0.70) Export the tailored resume as a styled Word DOCX.
    """
    if not tailored_id:
        return False

    headers = {"Authorization": f"Bearer {rezi_api_key}"}

    console.print("  📥 Exporting resume as DOCX (costs $0.70)...")
    try:
        resp = requests.post(
            f"{REZI_BASE}/resumes/{tailored_id}/export",
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()

        import os
        os.makedirs("data", exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(resp.content)

        console.print(f"  ✅ Exported to: [cyan]{output_path}[/cyan]")
        return True
    except Exception as e:
        console.print(f"  [red]❌ Export failed: {e}[/red]")
        return False
