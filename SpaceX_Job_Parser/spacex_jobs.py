import requests
from bs4 import BeautifulSoup
import time
import json

API_URL = "https://boards-api.greenhouse.io/v1/boards/spacex/jobs"
HEADERS = {"User-Agent": "Mozilla/5.0"}

def get_job_ids():
    r = requests.get(API_URL, headers=HEADERS)
    r.raise_for_status()
    return r.json()["jobs"]

def fetch_description(job_url):
    r = requests.get(job_url, headers=HEADERS, timeout=10)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    content = soup.find("div", class_="content")

    return content.get_text("\n").strip() if content else "No description found"

def main():
    jobs = get_job_ids()
    print(f"Found {len(jobs)} job\n")

    for job in jobs:
        job_id = job["id"]
        title = job["title"]
        url = job["absolute_url"]

        print(f"Job ID: {job_id}")
        print(f"Title: {title}")

        description = fetch_description(url)

        print(f"Description preview: {description[:300]}...\n")

        time.sleep(0.5)

if __name__ == "__main__":
    main()
