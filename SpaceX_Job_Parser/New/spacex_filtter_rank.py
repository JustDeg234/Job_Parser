import time
import json
from spacex_scraper import get_all_jobs, fetch_job_description

# ---------- KEYWORDS ----------

ELECTRICAL_KEYWORDS = [
    "electrical", "electronics", "analog", "power",
    "hardware", "pcb", "schematic", "signal integrity"
]

SILICON_KEYWORDS = [
    "silicon", "asic", "fpga", "rtl", "verilog",
    "vhdl", "soc", "timing closure"
]

ENTRY_LEVEL_KEYWORDS = [
    "entry level", "new grad", "early career",
    "0-2 years", "1-2 years", "bachelor", "bs", "b.s."
]

YOUR_RESUME_KEYWORDS = [
    "embedded", "firmware", "avionics", "rtos",
    "c++", "c", "stm32", "microcontroller",
    "fpga", "dsp", "signal processing",
    "hardware software", "data acquisition"
]

AVIONICS_TEST_KEYWORDS = [
    "avionics", "flight hardware", "test engineer", "test lab",
    "environmental testing", "thermal", "vibration", "tvac",
    "instrumentation", "daq", "screening"
]

SOFTWARE_TEST_KEYWORDS = [
    "python", "automation", "test software", "instrumentation",
    "c++", "c#", "matlab", "labview", "object-oriented"
]

HARDWARE_KEYWORDS = [
    "fpga", "pcb", "analog", "digital", "schematic",
    "electronics manufacturing", "flight computer"
]

EARLY_CAREER_SIGNALS = [
    "bachelor", "1+ years", "internship", "project experience"
]

SENIOR_SIGNALS = [
    "senior", "principal", "staff", "lead",
    "8+ years", "10+ years"
]

# ---------- SCORING ----------

def keyword_score(text, keywords):
    return sum(1 for kw in keywords if kw in text)

def score_job(description):
    desc = description.lower()

    avionics = keyword_score(desc, AVIONICS_TEST_KEYWORDS)
    software = keyword_score(desc, SOFTWARE_TEST_KEYWORDS)
    hardware = keyword_score(desc, HARDWARE_KEYWORDS)
    early = keyword_score(desc, EARLY_CAREER_SIGNALS)
    senior = keyword_score(desc, SENIOR_SIGNALS)

    # Hard rejection only if ZERO avionics relevance
    if avionics == 0 and hardware == 0:
        return 0

    score = (
        avionics * 4 +      # avionics test is VERY strong for you
        software * 3 +      # Python / automation
        hardware * 2 +      # FPGA / PCB exposure
        early * 2           # early-career signal
    )

    # Penalize senior-heavy roles
    score -= senior * 4

    return max(score, 0)

# ---------- RESUME BULLETS ----------

def generate_resume_bullets(description):
    bullets = []

    if "embedded" in description or "firmware" in description:
        bullets.append(
            "Developed embedded firmware in C/C++ for real-time hardware systems with strict timing constraints"
        )

    if "fpga" in description or "rtl" in description:
        bullets.append(
            "Designed and validated FPGA logic using Verilog/VHDL for high-speed data processing applications"
        )

    if "signal" in description or "dsp" in description:
        bullets.append(
            "Implemented signal-processing algorithms for sensor data acquisition and filtering"
        )

    if "hardware" in description and "software" in description:
        bullets.append(
            "Worked at the hardware–software interface integrating firmware with custom PCBs and sensors"
        )

    if "test" in description or "validation" in description:
        bullets.append(
            "Developed test and validation procedures to verify electrical and firmware performance"
        )

    return bullets

# ---------- MAIN PIPELINE ----------

def main():
    jobs = get_all_jobs()
    ranked = []

    print(f"Found {len(jobs)} total SpaceX jobs\n")

    for job in jobs:
        title = job["title"]
        url = job["absolute_url"]

        description = fetch_job_description(url)
        score = score_job(description)

        if score > 0:
            ranked.append({
                "id": job["id"],
                "title": title,
                "url": url,
                "score": score,
                "resume_bullets": generate_resume_bullets(description)
            })

        time.sleep(0.4)

    ranked.sort(key=lambda x: x["score"], reverse=True)

    print("\nTOP MATCHES:\n")
    for job in ranked[:15]:
        print(f"[Score {job['score']}] {job['title']}")
        print(job["url"])
        print("-" * 60)

    with open("spacex_ranked_jobs.json", "w", encoding="utf-8") as f:
        json.dump(ranked, f, indent=2)

    print(f"\nSaved {len(ranked)} ranked matches to spacex_ranked_jobs.json")

if __name__ == "__main__":
    main()
