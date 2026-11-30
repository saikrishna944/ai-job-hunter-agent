"""
job_agent.py  —  MULTI-ROLE JOB HUNTING AGENT
-----------------------------------------------
Powered by Google ADK + Gemini 3.5 Flash.

The agent allows you to specify ANY IT/Engineering role dynamically:
  - DevOps Engineer
  - SRE (Site Reliability Engineer)
  - Cloud Engineer
  - Site Support / IT Support
  - Service Desk / Desktop Support
  - Network Engineer
  - Any custom role you enter!

Tools available to the agent:
  - search_jobs(keywords, location)  → Searches LinkedIn & Naukri
  - score_job(title, company, desc)  → AI fit evaluation
  - tailor_resume(title, desc)       → Tailor Rezi.ai resume
  - open_apply_page(url, title, co)  → Launch browser apply page
  - log_application(title, co, url)  → Save to data/jobs_applied.csv
  - view_applications(filter)        → Check past applications
"""

import asyncio
import os
import sys

os.chdir(os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(__file__))

# ── Environment & Config ─────────────────────────────────────────────────────
from config import GEMINI_API_KEY, JOB_LOCATION, GEMINI_MODEL
os.environ["GOOGLE_API_KEY"] = GEMINI_API_KEY

from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

# ── Tools ────────────────────────────────────────────────────────────────────
from tools.job_search_tool import search_jobs, LAST_SEARCHED_JOBS
from tools.score_job_tool  import score_job
from tools.resume_tool     import tailor_resume
from tools.apply_tool      import open_apply_page
from tools.tracker_tool    import log_application, view_applications

# ── Agent Definition ─────────────────────────────────────────────────────────
job_agent = Agent(
    model=GEMINI_MODEL,
    name="job_hunter",
    description="An AI agent that finds jobs across various IT and tech roles (DevOps, Cloud, SRE, Site Support, Service Desk, Network Engineer), scores them, tailors resumes, and opens apply links.",
    instruction=f"""
You are an expert Job Hunting Agent helping a job seeker apply for tech and IT positions in {JOB_LOCATION}, India (or any location requested).

The user applies to multiple distinct roles depending on what they need:
- DevOps Engineer
- SRE (Site Reliability Engineer)
- Cloud Engineer
- Site Support / Desktop Support
- Service Desk / IT Helpdesk
- Network Engineer / Network Admin
- Or any other custom role they manually specify!

YOUR TOOLS:
- search_jobs(keywords, location)                → Search LinkedIn & Naukri for listings
- score_job(job_title, company, job_description, target_role) → Rate job fit High/Medium/Low
- tailor_resume(job_title, job_description)      → Tailor resume on Rezi.ai
- open_apply_page(job_url, job_title, company)   → Open the job page in browser
- log_application(job_title, company, apply_url, score, status) → Record in CSV log
- view_applications(status_filter)               → Review logged applications

BEHAVIOR & GUIDELINES:
1. When the user mentions a role (e.g. "DevOps", "Service Desk", "Network Engineer", "SRE", "Site Support"):
   - Immediately call search_jobs(keywords=role, location="{JOB_LOCATION}" or specified location).
   - Present the top matches cleanly with numbers, company, job title, and location.
2. If asked to score or evaluate, use score_job with the target role to give High/Medium/Low ratings with clear explanations.
3. When the user says "apply to job 1" or names a role/company:
   - Call tailor_resume (if Rezi key configured).
   - Call open_apply_page to open the application link in the user's browser for manual review and submission.
   - Call log_application to track it in jobs_applied.csv.
4. Support role switching anytime! If the user says "now check Network Engineer" or "change role to Service Desk", immediately search the new role.
5. If the user hasn't specified a role yet, politely ask which role they would like to explore.

Keep responses concise, clear, and action-focused.
""",
    tools=[
        search_jobs,
        score_job,
        tailor_resume,
        open_apply_page,
        log_application,
        view_applications,
    ],
)

APP_NAME   = "job-hunter-agent"
USER_ID    = "user"
SESSION_ID = "session-1"


async def main():
    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
    )

    runner = Runner(
        agent=job_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    print("\n" + "="*65)
    print("  🤖 MULTI-ROLE JOB HUNTING AGENT (Google ADK + Gemini 3.5 Flash)")
    print(f"  Target City: {JOB_LOCATION}")
    print("="*65)
    print("  Common roles you can search:")
    print("   • DevOps Engineer       • Cloud Engineer")
    print("   • SRE                   • Network Engineer")
    print("   • Service Desk          • Site Support / IT Support")
    print("   • ...or any custom role!")
    print("="*65)
    print("  💡 TIP: You don't need to copy links! Just type '1' or 'open 1'")
    print("          and your browser will open the apply page automatically!")
    print("="*65 + "\n")

    # Ask the user upfront which role they want to target first
    try:
        initial_role = input("👉 Which job role do you want to find right now?\n   Role: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")
        return

    first_turn = True
    if initial_role:
        initial_prompt = f"Find open {initial_role} jobs in {JOB_LOCATION} and show me the top options."
    else:
        initial_prompt = None

    while True:
        if first_turn and initial_prompt:
            user_input = initial_prompt
            print(f"\n[You]: {user_input}")
            first_turn = False
        else:
            try:
                user_input = input("\nYou (or type a new role / 'apply to #...' / 'quit'): ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                break

        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye! Check data/jobs_applied.csv for your tracking log.")
            break

        if not user_input:
            continue

        # Fast 1-click shortcut: Type '1' or 'open 1' to directly open in browser
        clean_input = user_input.lower().replace("open", "").replace("apply to", "").replace("apply", "").replace("#", "").replace("job", "").strip()
        if clean_input.isdigit() and LAST_SEARCHED_JOBS:
            idx = int(clean_input) - 1
            if 0 <= idx < len(LAST_SEARCHED_JOBS):
                target_job = LAST_SEARCHED_JOBS[idx]
                import webbrowser
                print(f"\n🌐 Opening in your browser: {target_job.get('title')} @ {target_job.get('company')}")
                print(f"   URL: {target_job.get('job_url')}")
                webbrowser.open(target_job.get('job_url'))
                log_application(target_job.get('title', ''), target_job.get('company', ''), target_job.get('job_url', ''), status="Opened")
                print("✅ Browser launched! Review the page and submit.\n")
                continue

        content = genai_types.Content(
            role="user",
            parts=[genai_types.Part(text=user_input)],
        )

        print("\nAgent: ", end="", flush=True)
        try:
            async for event in runner.run_async(
                user_id=USER_ID,
                session_id=SESSION_ID,
                new_message=content,
            ):
                # Show live tool calls so user sees what the agent is doing
                if event.get_function_calls():
                    for call in event.get_function_calls():
                        print(f"\n  ⚙️ [Tool Action] Calling {call.name}({dict(call.args)})")

                if event.is_final_response():
                    resp = event.content
                    if resp and resp.parts:
                        for part in resp.parts:
                            if hasattr(part, "text") and part.text:
                                print(part.text)
        except Exception as e_run:
            err_str = str(e_run)
            if "RESOURCE_EXHAUSTED" in err_str or "429" in err_str:
                print(f"\n⚠️ Daily quota limit reached for the current model on the free tier.")
                print(f"   Tip: You can switch GEMINI_MODEL in config.py to 'gemini-3.1-flash-lite' or add a new free key.")
            else:
                print(f"\n❌ Error: {e_run}")
        print()


if __name__ == "__main__":
    asyncio.run(main())
