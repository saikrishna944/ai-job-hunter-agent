# 🤖 Job Hunter Agent — Saikrishna

An autonomous AI agent powered by **Google ADK + Gemini 3.1 Flash-Lite** with a modern **ChatGPT / Gemini-style Web UI**. 
It searches real-time job listings across **LinkedIn & Naukri**, scores opportunities against your profile, tailors resumes using **Rezi.ai**, launches applications in your browser, and logs everything to a tracking database.

---

## 🌟 Key Features

* **Visual Web Chat UI**: Built with FastAPI — offers a dark-mode chat interface with interactive job cards, one-click apply buttons, and an application tracker sidebar.
* **Autonomous Multi-Role Search**: Dynamically search any role you want:
  * 🚀 DevOps Engineer
  * ☁️ Cloud Engineer
  * ⚡ Site Reliability Engineer (SRE)
  * 🌐 Network Engineer / Admin
  * 🛠️ Service Desk / IT Helpdesk
  * 💻 Site Support / Desktop Support
  * *...or type ANY custom role!*
* **AI Job Matching**: Gemini rates each job fit (**High**, **Medium**, **Low**) with explanations.
* **Resume Tailoring**: Automated integration with Rezi.ai to tailor resumes for specific job descriptions.
* **One-Click Apply**: Direct browser launch — no copy-pasting required.
* **Application Tracker**: Auto-logs applied jobs to `data/jobs_applied.csv` for tracking.

---

## ⚡ Quick Setup for Friends & Collaborators

### 1. Clone the Repository
```bash
git clone https://github.com/saikrishna944/ai-job-hunter-agent.git
cd ai-job-hunter-agent
```

### 2. Install Dependencies
Make sure you have Python 3.10+ installed:
```bash
pip install -r requirements.txt
playwright install chromium
```

### 3. Configure Your Free API Key
1. Copy the template `.env.example` file to `.env`:
   ```bash
   cp .env.example .env
   ```
   *(Or on Windows: `copy .env.example .env`)*
2. Open `.env` and add your free Gemini key from [Google AI Studio](https://aistudio.google.com/app/apikey):
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=gemini-3.1-flash-lite
   ```
   *(Optional) If using Rezi.ai, add your `REZI_API_KEY` and `REZI_RESUME_ID`.*

### 4. Edit Your Profile (Optional)
Open `data/my_profile.txt` and add your skills, experience, and target location. The AI uses this to evaluate job matches.

---

## 🚀 How to Run

### Option 1: Web Chat Window (Recommended) ⭐
Just double-click:
```text
run_agent.bat
```
*(Or run `python app.py` from your terminal)*

Your browser will automatically open:
👉 **`http://localhost:8000`**

---

### Option 2: Terminal Mode (CLI)
If you prefer running in the terminal:
```bash
python job_agent.py
```

---

## 📂 Project Structure

```
ai-job-hunter-agent/
├── app.py                # FastAPI web server & chat endpoints
├── job_agent.py          # Google ADK agent with interactive CLI
├── config.py             # App configuration (loads from .env)
├── requirements.txt      # Python dependencies
├── run_agent.bat         # 1-click launcher for Windows
├── tools/                # Autonomous Agent Tools
│   ├── job_search_tool.py   # Scrapes LinkedIn & Naukri
│   ├── score_job_tool.py    # AI fit scoring (Gemini)
│   ├── resume_tool.py       # Rezi.ai resume tailoring
│   ├── apply_tool.py        # Browser application launcher
│   └── tracker_tool.py      # CSV application tracking
├── static/               # Modern ChatGPT-style Web UI
│   └── index.html
├── data/
│   ├── my_profile.txt       # Your skills & background template
│   └── jobs_applied.csv     # Auto-generated application tracking log
├── .env.example          # Safe template for API keys
└── .gitignore            # Keeps your private keys & logs secure
```

---

## 👤 Author
**Saikrishna**  
GitHub: [@saikrishna944](https://github.com/saikrishna944)
