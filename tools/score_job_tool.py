"""
tools/score_job_tool.py
------------------------
Tool: score_job
The agent calls this to evaluate how well a job matches the candidate profile.
"""

import os


def score_job(job_title: str, company: str, job_description: str, target_role: str = "") -> str:
    """
    Score how well a specific job matches the candidate's profile and targeted role.

    Args:
        job_title: The title of the job (e.g. 'Network Engineer', 'Service Desk Analyst')
        company: The company name (e.g. 'Wipro')
        job_description: The full job description text to evaluate
        target_role: The role the candidate is currently targeting (e.g. 'DevOps', 'Service Desk', 'Network Engineer')

    Returns:
        A score (High/Medium/Low) with a reason explaining the match.
    """
    try:
        from google import genai

        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY", "")
        if not api_key:
            # Try loading from config
            import sys, os as _os
            sys.path.insert(0, _os.path.dirname(_os.path.dirname(__file__)))
            from config import GEMINI_API_KEY
            api_key = GEMINI_API_KEY

        client = genai.Client(api_key=api_key)

        profile_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "my_profile.txt")
        profile = ""
        if os.path.exists(profile_path):
            with open(profile_path, "r", encoding="utf-8") as f:
                profile = f.read()

        role_context = f"Target Role: {target_role}" if target_role else "Target Role: IT / Infrastructure / Cloud / Support / Networking"

        prompt = f"""You are a career advisor helping a candidate evaluate job fit.

{role_context}

CANDIDATE PROFILE / BACKGROUND:
{profile}

JOB LISTING:
Title: {job_title}
Company: {company}
Description: {job_description[:1500]}

Rate this job match against the targeted role and candidate capabilities.
Reply with EXACTLY:
SCORE: High | REASON: <one clear sentence>

Scoring guide:
- High   = Strong match for this role, relevant responsibilities and skills
- Medium = Partial match, adjacent skills, or moderate overlap
- Low    = Poor fit, irrelevant role, or very different requirements
"""
        candidate_models = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemma-4-31b-it"]
        response = None
        for model_name in candidate_models:
            try:
                response = client.models.generate_content(model=model_name, contents=prompt)
                if response and response.text:
                    return response.text.strip()
            except Exception as e_model:
                if "429" in str(e_model):
                    continue  # try next fallback model
                raise e_model

        return "SCORE: Medium | REASON: Fallback rating (all models busy)"

    except Exception as e:
        return f"SCORE: Medium | REASON: Could not evaluate — {str(e)}"
