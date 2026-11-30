"""
app.py — FastAPI Web Application for AI Job Hunter Agent
Provides a modern ChatGPT/Gemini-style visual chat interface.
"""

import os
import sys
import webbrowser
import asyncio
import csv
from typing import List, Dict, Any

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

# Ensure path resolution
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from config import GEMINI_API_KEY, JOB_LOCATION, GEMINI_MODEL
os.environ["GOOGLE_API_KEY"] = GEMINI_API_KEY

from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

from tools.job_search_tool import search_jobs, LAST_SEARCHED_JOBS
from tools.score_job_tool  import score_job
from tools.resume_tool     import tailor_resume
from tools.apply_tool      import open_apply_page
from tools.tracker_tool    import log_application, view_applications

# ─── Initialize ADK Agent ─────────────────────────────────────────────────────
web_agent = Agent(
    model=GEMINI_MODEL,
    name="job_hunter_web",
    description="AI Job Hunting Assistant with dynamic role searching, resume tailoring, and job application tracking.",
    instruction=f"""
You are an expert Job Hunting Agent helping a candidate find and apply for jobs in {JOB_LOCATION}, India (or any user-requested location).
The user applies for various IT and technical roles:
- DevOps Engineer
- SRE
- Cloud Engineer
- Site Support / IT Support
- Service Desk / Desktop Support
- Network Engineer
- Or any custom role!

YOUR TOOLS:
- search_jobs(keywords, location)                → Search LinkedIn & Naukri for listings
- score_job(job_title, company, job_description, target_role) → Rate job fit
- tailor_resume(job_title, job_description)      → Tailor resume on Rezi.ai
- open_apply_page(job_url, job_title, company)   → Open the job page in browser
- log_application(job_title, company, apply_url, score, status) → Record in CSV log
- view_applications(status_filter)               → Review logged applications

GUIDELINES:
1. When asked to find jobs for a role, call search_jobs.
2. Provide a clear, structured response summarizing the top jobs found.
3. If the user asks to apply or tailor a resume, execute the appropriate tool.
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

app = FastAPI(title="Job Hunter Agent - Saikrishna")

# Mount static files
static_dir = os.path.join(BASE_DIR, "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

session_service = InMemorySessionService()
runner = None
SESSION_ID = "web-session-1"
USER_ID = "web_user"


@app.on_event("startup")
async def startup_event():
    global runner
    await session_service.create_session(
        app_name="web-job-hunter",
        user_id=USER_ID,
        session_id=SESSION_ID,
    )
    runner = Runner(
        agent=web_agent,
        app_name="web-job-hunter",
        session_service=session_service,
    )
    # Open browser automatically
    asyncio.create_task(open_browser_later())


async def open_browser_later():
    await asyncio.sleep(1.5)
    webbrowser.open("http://localhost:8000")


@app.get("/")
async def root():
    return FileResponse(os.path.join(static_dir, "index.html"))


class ChatRequest(BaseModel):
    message: str


@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    global runner
    user_msg = req.message.strip()
    if not user_msg:
        return JSONResponse({"error": "Empty message"}, status_code=400)

    tool_calls = []
    final_text = ""
    discovered_jobs = []

    content = genai_types.Content(
        role="user",
        parts=[genai_types.Part(text=user_msg)],
    )

    try:
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=SESSION_ID,
            new_message=content,
        ):
            if event.get_function_calls():
                for call in event.get_function_calls():
                    tool_calls.append({"name": call.name, "args": dict(call.args)})

            if event.is_final_response():
                resp = event.content
                if resp and resp.parts:
                    for part in resp.parts:
                        if hasattr(part, "text") and part.text:
                            final_text += part.text

        # Get jobs directly from global cache if search_jobs was called
        jobs_to_send = []
        if LAST_SEARCHED_JOBS:
            jobs_to_send = list(LAST_SEARCHED_JOBS)[:15]
        else:
            # Fallback parse URLs directly from text
            import re
            urls = re.findall(r'(https?://[^\s\)]+)', final_text)
            for u in urls:
                site = "linkedin" if "linkedin" in u.lower() else ("naukri" if "naukri" in u.lower() else "job")
                jobs_to_send.append({
                    "title": "Job Opportunity",
                    "company": "See link",
                    "job_url": u,
                    "site": site,
                    "location": JOB_LOCATION
                })

        return {
            "response": final_text or "Task complete.",
            "tool_calls": tool_calls,
            "jobs": jobs_to_send
        }

    except Exception as e:
        err_msg = str(e)
        if "RESOURCE_EXHAUSTED" in err_msg or "429" in err_msg:
            return {"error": "Daily quota limit reached on current model. Please try later or update key."}
        return {"error": f"Agent error: {err_msg}"}


@app.get("/api/tracker")
async def get_tracker():
    log_path = os.path.join(BASE_DIR, "data", "jobs_applied.csv")
    if not os.path.exists(log_path):
        return []

    rows = []
    with open(log_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return rows


class OpenUrlRequest(BaseModel):
    url: str


@app.post("/api/open_browser")
async def open_browser_endpoint(req: OpenUrlRequest):
    import webbrowser
    webbrowser.open(req.url)
    return {"status": "ok"}


class LogApplyRequest(BaseModel):
    title: str
    company: str
    url: str


@app.post("/api/log_apply")
async def log_apply(req: LogApplyRequest):
    res = log_application(req.title, req.company, req.url, status="Opened")
    return {"status": "ok", "result": res}


class TailorRequest(BaseModel):
    title: str
    description: str


@app.post("/api/tailor")
async def tailor_api(req: TailorRequest):
    res = tailor_resume(req.title, req.description)
    return {"status": "ok", "result": res}


if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("  🚀 Launching Job Hunter Agent - Saikrishna on http://localhost:8000")
    print("  Browser will open automatically...")
    print("="*60 + "\n")
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
