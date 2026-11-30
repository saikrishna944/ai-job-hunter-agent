"""
test_setup.py
-------------
Quick tests to verify all API keys and packages are working.
Run this BEFORE running agent.py.

Usage:
  python test_setup.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))


def test_packages():
    print("\n📦 Testing package imports...")
    packages = {
        "jobspy":    "python-jobspy",
        "google.genai": "google-genai",
        "requests":  "requests",
        "rich":      "rich",
        "pandas":    "pandas",
        "playwright":"playwright",
    }
    all_ok = True
    for mod, pkg in packages.items():
        try:
            __import__(mod)
            print(f"  ✅ {pkg}")
        except ImportError:
            print(f"  ❌ {pkg} — run: pip install {pkg}")
            all_ok = False
    return all_ok


def test_gemini(api_key: str):
    print("\n🧠 Testing Gemini API...")
    if api_key.startswith("YOUR_"):
        print("  ⚠️  Gemini key not set — skipping")
        return
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        resp = client.models.generate_content(
            model="gemini-3.5-flash",
            contents="Say 'Job Agent Ready' in 5 words or less.",
        )
        print(f"  ✅ Gemini response: {resp.text.strip()}")
    except Exception as e:
        print(f"  ❌ Gemini error: {e}")


def test_rezi(api_key: str, resume_id: str):
    print("\n📄 Testing Rezi.ai API...")
    if api_key.startswith("rz_live_YOUR"):
        print("  ⚠️  Rezi key not set — skipping")
        return
    try:
        import requests as req
        headers = {"Authorization": f"Bearer {api_key}"}
        r = req.get(f"https://api.rezi.ai/v1/rezi-api/resumes/{resume_id}", headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            print(f"  ✅ Resume found: '{data.get('name', 'Unnamed')}'")
        elif r.status_code == 401:
            print(f"  ❌ Rezi: Invalid API key (401)")
        elif r.status_code == 404:
            print(f"  ❌ Rezi: Resume ID not found (404) — check REZI_RESUME_ID in config.py")
        else:
            print(f"  ❌ Rezi: HTTP {r.status_code} — {r.text[:100]}")
    except Exception as e:
        print(f"  ❌ Rezi connection error: {e}")


def test_job_search():
    print("\n🔍 Testing job search (fetching 2 jobs from LinkedIn/Naukri)...")
    try:
        from jobspy import scrape_jobs
        df = scrape_jobs(
            site_name=["linkedin"],
            search_term="DevOps Engineer",
            location="Hyderabad",
            results_wanted=2,
            hours_old=168,
        )
        if df is not None and not df.empty:
            print(f"  ✅ Job search works! Sample: '{df.iloc[0].get('title', 'N/A')}' @ {df.iloc[0].get('company', 'N/A')}")
        else:
            print("  ⚠️  No results returned (try increasing hours_old)")
    except Exception as e:
        print(f"  ❌ Job search error: {e}")


if __name__ == "__main__":
    import config

    print("=" * 55)
    print("  Job Agent -- Setup Verification")
    print("=" * 55)

    ok = test_packages()
    if not ok:
        print("\n❌ Fix missing packages above, then re-run this script.")
        sys.exit(1)

    test_gemini(config.GEMINI_API_KEY)
    test_rezi(config.REZI_API_KEY, config.REZI_RESUME_ID)
    test_job_search()

    print("\n" + "=" * 55)
    print("  DONE! Setup check complete! Run: python agent.py")
    print("=" * 55)
