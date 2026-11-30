"""
tools/resume_tool.py
---------------------
Tool: tailor_resume
The agent calls this to tailor your Rezi resume for a specific job.
"""

import os
import requests


def tailor_resume(job_title: str, job_description: str) -> str:
    """
    Tailor the candidate's resume on Rezi.ai for a specific job.
    Creates a free tailored version of the base resume.

    Args:
        job_title: The job title to tailor the resume for
        job_description: The job description to align the resume to

    Returns:
        A URL to view the tailored resume in Rezi.ai, or an error message.
    """
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    from config import REZI_API_KEY, REZI_RESUME_ID

    if not REZI_API_KEY or REZI_API_KEY.startswith("rz_live_YOUR"):
        return "Rezi API key not configured yet. Add REZI_API_KEY to config.py to enable resume tailoring."

    if not REZI_RESUME_ID or REZI_RESUME_ID.startswith("YOUR_"):
        return "Rezi Resume ID not configured yet. Add REZI_RESUME_ID to config.py."

    headers = {
        "Authorization": f"Bearer {REZI_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        payload = {
            "name": f"Tailored – {job_title}",
            "job_title_targeted": job_title,
            "job_description": job_description[:3000],
        }
        resp = requests.post(
            "https://api.rezi.ai/v1/rezi-api/resumes",
            json=payload,
            headers=headers,
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        resume_id  = data.get("id", "")
        resume_url = f"https://app.rezi.ai/resumes/{resume_id}"
        return f"Resume tailored successfully! View it here: {resume_url}"

    except requests.HTTPError as e:
        return f"Rezi API error: {e} — {e.response.text[:200]}"
    except Exception as e:
        return f"Error tailoring resume: {str(e)}"
