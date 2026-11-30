# 🤖 Multi-Role Job Hunting Agent (Hyderabad & Beyond)

An autonomous AI agent powered by **Google ADK + Gemini 3.5 Flash** that prompts you for whichever role you are currently targeting, searches live listings, evaluates matches, tailors your Rezi.ai resume, opens the application in your browser, and logs everything to CSV.

---

## 🎯 Supported Roles (You Choose Anytime)
When you start the agent, it asks you what role you want to find right now:
- **DevOps Engineer**
- **SRE (Site Reliability Engineer)**
- **Cloud Engineer**
- **Site Support / IT Support**
- **Service Desk / Desktop Support**
- **Network Engineer / Network Admin**
- *...or type ANY custom role!*

You can also change roles mid-conversation (e.g., *"Now search for Service Desk jobs"* or *"Find Network Engineer openings"*).

---

## ⚡ How to Run

### Option 1: Visual Chat Window (Like ChatGPT / Gemini) ⭐ RECOMMENDED
Just double-click:
```text
C:\Users\admin\.gemini\antigravity\scratch\job-agent\run_agent.bat
```
Or run from PowerShell:
```powershell
$PYTHON = "C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
Set-Location "C:\Users\admin\.gemini\antigravity\scratch\job-agent"
& $PYTHON app.py
```
👉 Your browser will automatically open **http://localhost:8000** with a dark-mode chat UI containing:
- Quick role pills (DevOps, Cloud, SRE, Network Engineer, Service Desk, Site Support)
- Real-time job cards with direct **Open Application** and **Tailor Resume** buttons
- Application tracking history sidebar

---

### Option 2: Terminal Mode (PowerShell)
If you prefer running directly in the terminal:
```powershell
$PYTHON = "C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
$env:PYTHONUTF8 = "1"
Set-Location "C:\Users\admin\.gemini\antigravity\scratch\job-agent"
& $PYTHON job_agent.py
```

### Step 3 — Get your API keys (all free)

| Key | Where to get it | Cost |
|-----|----------------|------|
| **Gemini API** | https://aistudio.google.com/app/apikey | FREE |
| **Rezi API key** | https://api.rezi.ai → Dashboard → API Keys | Pay-as-you-go |
| **Rezi Resume ID** | Open your resume at app.rezi.ai → copy ID from URL | — |

### Step 4 — Add your keys to config.py
Open `config.py` and fill in:
```python
REZI_API_KEY   = "rz_live_xxxxxxxxxxxx"
REZI_RESUME_ID = "your-resume-id-here"
GEMINI_API_KEY = "AIzaSy_xxxxxxxxxxxx"
```

Or create a `.env` file:
```env
REZI_API_KEY=rz_live_xxxxxxxxxxxx
REZI_RESUME_ID=your-resume-id-here
GEMINI_API_KEY=AIzaSy_xxxxxxxxxxxx
```

### Step 5 — Edit your profile
Open `data/my_profile.txt` and fill in your actual skills and experience.
The AI uses this file to score jobs, so the more detail the better.

### Step 6 — Run the agent!
```powershell
$PYTHON = "C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
Set-Location "C:\Users\admin\.gemini\antigravity\scratch\job-agent"
& $PYTHON agent.py
```

---

## 📂 Project Structure
```
job-agent/
├── agent.py              ← Run this
├── config.py             ← Your API keys & preferences
├── requirements.txt
├── modules/
│   ├── job_searcher.py   ← Searches Naukri + LinkedIn
│   ├── job_scorer.py     ← AI scores jobs (Gemini Flash)
│   ├── resume_tailor.py  ← Tailors resume via Rezi.ai
│   ├── apply_opener.py   ← Opens apply URL in browser
│   └── tracker.py        ← Logs to CSV
└── data/
    ├── my_profile.txt    ← YOUR skills/experience
    └── jobs_applied.csv  ← Auto-created application log
```

---

## 🔄 What the Agent Does

```
Step 1 → Load your profile (data/my_profile.txt)
Step 2 → Search Naukri + LinkedIn for DevOps jobs in Hyderabad
Step 3 → AI scores every job: High / Medium / Low
Step 4 → Shows you a ranked colour-coded table
Step 5 → You pick a job number
Step 6 → Rezi.ai tailors your resume for that job (FREE)
Step 7 → Your browser opens the application page
Step 8 → YOU review and click Submit
Step 9 → Logs to data/jobs_applied.csv
```

---

## 💰 Cost

| Feature | Cost |
|---------|------|
| Job search | FREE |
| AI scoring (Gemini Flash) | FREE |
| Resume tailoring (Rezi create) | FREE |
| Resume export to DOCX (optional) | $0.70 each |

---

## 🛠️ Customising

**Change location** → Edit `JOB_LOCATION` in `config.py`  
**Change keywords** → Edit `JOB_KEYWORDS` list in `config.py`  
**Get more jobs** → Increase `RESULTS_WANTED` or `HOURS_OLD`  
**Update your profile** → Edit `data/my_profile.txt`

---

## 📊 Tracking Your Applications

After running, open `data/jobs_applied.csv` in Excel to see:
- Date applied
- Company + Role
- AI Score
- Application status (Applied / Interview / Rejected)

You can manually update the **Status** column in Excel at any time.
