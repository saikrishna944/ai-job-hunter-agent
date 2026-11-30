"""
job_scorer.py
-------------
Uses Google Gemini Flash (free tier) to score each job listing
against your profile. Returns High / Medium / Low with a reason.
Uses the new google-genai SDK (google.generativeai is deprecated).
"""

from rich.console import Console

console = Console()


def score_jobs(jobs: list[dict], profile: str, gemini_api_key: str) -> list[dict]:
    """
    Score each job High / Medium / Low using Gemini Flash.
    Returns jobs sorted best-first.
    """
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        console.print("[red]❌ google-genai not installed. Run: pip install google-genai[/red]")
        for job in jobs:
            job["ai_score"] = "Unknown"
            job["ai_reason"] = "LLM unavailable"
        return jobs

    if not gemini_api_key or gemini_api_key.startswith("YOUR_"):
        console.print("[yellow]⚠️  Gemini API key not set. Skipping AI scoring — all jobs marked 'Unscored'.[/yellow]")
        for job in jobs:
            job["ai_score"] = "Unscored"
            job["ai_reason"] = "No API key provided"
        return jobs

    client = genai.Client(api_key=gemini_api_key)

    scored = []
    for i, job in enumerate(jobs, 1):
        title       = job.get("title", "N/A")
        company     = job.get("company", "N/A")
        description = job.get("description", "")[:1500]   # Trim to save tokens

        console.print(f"  🧠 Scoring [{i}/{len(jobs)}]: [yellow]{title}[/yellow] @ {company}...")

        prompt = f"""You are a career advisor helping a job seeker find the best DevOps/Cloud Engineer roles.

CANDIDATE PROFILE:
{profile}

JOB LISTING:
Title: {title}
Company: {company}
Description: {description}

TASK: Rate how well this job matches the candidate.
Reply with EXACTLY this format and nothing else:
SCORE: High | REASON: <one sentence explanation>

Use:
- High   = Strong match (most skills align, good opportunity)
- Medium = Partial match (some skills overlap, worth considering)
- Low    = Poor match (very different stack, overqualified/underqualified)
"""
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=prompt,
            )
            text = response.text.strip()

            score  = "Medium"
            reason = "General fit"

            if "SCORE:" in text:
                parts = text.split("|")
                score_part  = parts[0].strip()
                reason_part = parts[1].strip() if len(parts) > 1 else "No reason given"

                raw_score = score_part.replace("SCORE:", "").strip()
                if raw_score in ("High", "Medium", "Low"):
                    score = raw_score

                reason = reason_part.replace("REASON:", "").strip()

        except Exception as e:
            score  = "Medium"
            reason = f"Scoring error: {e}"

        job["ai_score"]  = score
        job["ai_reason"] = reason
        scored.append(job)

    # Sort: High → Medium → Low
    order = {"High": 0, "Medium": 1, "Low": 2, "Unscored": 3, "Unknown": 4}
    return sorted(scored, key=lambda x: order.get(x.get("ai_score", "Unknown"), 5))
