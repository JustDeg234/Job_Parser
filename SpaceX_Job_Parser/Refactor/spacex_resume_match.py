import requests
from bs4 import BeautifulSoup
import time

# ================== CONFIG ==================

API_URL = "https://boards-api.greenhouse.io/v1/boards/spacex/jobs"
HEADERS = {"User-Agent": "Mozilla/5.0"}
TARGET_LOCATION = "Hawthorne, CA"

# ---- Title-based inclusion (what you WANT) ----
TITLE_KEYWORDS = [
    "avionics",
    "test engineer",
    "hardware",
    "electrical",
    "electronics",
    "validation",
    "flight"
]

# ---- Hard exclusions (title-level) ----
EXCLUDED_TITLE_KEYWORDS = [
    "technician",
    "tech ",
    "mechanical",
    "structures",
    "structural",
    "manufacturing",
    "materials",
    "senior",
    "sr.",
    "sr ",
    "principal",
    "staff",
    "lead",
    "propulsion",
    "integration"
]

# ---- REQUIRED degree match (THIS IS THE KEY PART) ----
DEGREE_KEYWORDS = [
    "bachelor’s degree in computer engineering",
    "bachelor's degree in computer engineering",
    "bachelor’s degree in electrical engineering",
    "bachelor's degree in electrical engineering",
    "bachelor’s degree in computer science",
    "bachelor's degree in computer science",
    "bachelor’s degree in physics",
    "bachelor's degree in physics",
    "bachelor’s degree in engineering",
    "bachelor's degree in engineering",
    "bachelor’s degree in engineering, computer science, or physics",
    "bachelor's degree in engineering, computer science, or physics"
]

# ---- Resume-based skill signals ----
RESUME_KEYWORDS = [
    "avionics",
    "flight hardware",
    "test",
    "test lab",
    "embedded",
    "firmware",
    "python",
    "automation",
    "instrumentation",
    "daq",
    "data acquisition",
    "labview",
    "ljm",
    "c++",
    "fpga",
    "pcb",
    "analog",
    "digital",
    "verification",
    "validation",
    "thermal",
    "vibration"
]

# ---- Compensation filters ----
SALARY_KEYWORDS = [
    "per year",
    "pay range",
    "salary"
]

HOURLY_KEYWORDS = [
    "per hour",
    "hourly",
    "$/hr",
    "shift differential"
]

# ================== HELPERS ==================

def get_all_jobs():
    r = requests.get(API_URL, headers=HEADERS)
    r.raise_for_status()
    return r.json()["jobs"]

def fetch_description(url):
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    container = soup.find("div", id="content") or soup.find("main")

    if not container:
        return ""

    return container.get_text(separator=" ").lower()

def title_contains_any(title, keywords):
    title = title.lower()
    return any(k in title for k in keywords)

def is_salary_role(description):
    has_salary = any(k in description for k in SALARY_KEYWORDS)
    has_hourly = any(k in description for k in HOURLY_KEYWORDS)
    return has_salary and not has_hourly

def degree_matches(description):
    return any(k in description for k in DEGREE_KEYWORDS)

def description_matches_resume(description):
    core_hits = sum(1 for k in RESUME_KEYWORDS if k in description)
    return core_hits >= 3

# ================== MAIN ==================

def main():
    jobs = get_all_jobs()
    print(f"Found {len(jobs)} total SpaceX jobs\n")
    print(
        "MATCHING YOUR RESUME "
        "(CE / Physics BS, Hawthorne, Salary, Non-Senior, Non-Mechanical):\n"
    )

    matches = 0

    for job in jobs:
        # 1) Location
        location = job.get("location", {}).get("name", "")
        if TARGET_LOCATION not in location:
            continue

        title = job["title"]

        # 2) Hard title exclusions
        if title_contains_any(title, EXCLUDED_TITLE_KEYWORDS):
            continue

        # 3) Title relevance
        if not title_contains_any(title, TITLE_KEYWORDS):
            continue

        url = job["absolute_url"]
        description = fetch_description(url)

        # 4) Salary-only roles
        if not is_salary_role(description):
            continue

        # 5) REQUIRED degree match (this is the gate)
        if not degree_matches(description):
            continue

        # 6) Resume skill alignment
        if not description_matches_resume(description):
            continue

        matches += 1
        print(f"{matches}. {title}")
        print(f"Location: {location}")
        print(url)
        print("-" * 75)

        time.sleep(0.25)

    print(f"\nTOTAL MATCHES: {matches}")

if __name__ == "__main__":
    main()
