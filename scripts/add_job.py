#!/usr/bin/env python3
"""Add a job interactively, validate it, then rebuild the site.

Usage: python3 scripts/add_job.py
Copy details from the OFFICIAL notice. Write the summary in your own words.
"""
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "jobs.json"


def ask(label, required=True, default=None):
    while True:
        v = input(f"{label}{' [' + default + ']' if default else ''}: ").strip() or (default or "")
        if v or not required:
            return v
        print("  required")


def main():
    jobs = json.loads(DATA.read_text(encoding="utf-8"))
    title = ask("Title (e.g. XYZ Engineer Trainee Recruitment 2026)")
    jid = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    job = {
        "id": jid, "title": title,
        "organisation": ask("Organisation"),
        "category": ask("Category (PSU / Defence / Space / Central Government / State)"),
        "posts": ask("Post name(s)"),
        "vacancies": ask("Vacancies (blank = see official notice)", False),
        "qualification": ask("Qualification"),
        "branches": [b.strip() for b in ask("Branches, comma separated (ECE, CSE/IT, Mechanical, EEE, Civil)", False).split(",") if b.strip()],
        "location": ask("Location", False, "All India"),
        "start_date": ask("Start date YYYY-MM-DD (blank if unknown)", False) or None,
        "last_date": ask("Last date YYYY-MM-DD"),
        "apply_url": ask("Official apply URL (https://...)"),
        "official_site": ask("Official site domain (e.g. careers.bhel.in)"),
        "summary": ask("Summary in YOUR OWN words (2-3 sentences)"),
        "how_to_apply": [],
        "tips": ask("Your note for readers (optional)", False),
        "verified": ask("Checked against the official PDF? (y/n)", True, "n").lower().startswith("y"),
        "posted": date.today().isoformat(),
    }
    print("How to apply steps, one per line, blank line to finish:")
    while True:
        s = input("  step: ").strip()
        if not s:
            break
        job["how_to_apply"].append(s)
    if any(j["id"] == jid for j in jobs):
        sys.exit(f"A job with id '{jid}' already exists.")
    jobs.append(job)
    DATA.write_text(json.dumps(jobs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True)


if __name__ == "__main__":
    main()
