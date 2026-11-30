import os
from dotenv import load_dotenv

# Loads variables from .env file
load_dotenv()

# ─── API Keys ─────────────────────────────────────────────────────────────────
# Loaded securely from .env (or environment variables)
REZI_API_KEY   = os.getenv("REZI_API_KEY",   "")
REZI_RESUME_ID = os.getenv("REZI_RESUME_ID", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL   = os.getenv("GEMINI_MODEL",   "gemini-3.1-flash-lite")

# ─── Job Search Preferences ───────────────────────────────────────────────────
JOB_KEYWORDS     = ["DevOps Engineer", "Cloud Engineer", "SRE", "Site Reliability Engineer"]
JOB_LOCATION     = os.getenv("JOB_LOCATION", "Hyderabad")  # Target city
RESULTS_WANTED   = 15                                      # Listings to fetch per search
HOURS_OLD        = 168                                     # Search last 7 days
EXPERIENCE_YEARS = "2-5"                                   # Experience filter label
