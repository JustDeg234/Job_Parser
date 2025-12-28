import requests
from bs4 import BeautifulSoup

API_URL = "https://boards-api.greenhouse.io/v1/boards/spacex/jobs"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

def get_all_jobs():
    """
    Returns list of job dicts from Greenhouse API
    """
    r = requests.get(API_URL, headers=HEADERS)
    r.raise_for_status()
    return r.json()["jobs"]

def fetch_job_description(job_url):
    """
    Fetch full job description text from Greenhouse job page
    """
    r = requests.get(job_url, headers=HEADERS, timeout=10)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    content = soup.find("div", class_="content")

    if not content:
        return ""

    return content.get_text(separator="\n").lower()
