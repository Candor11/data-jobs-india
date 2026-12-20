"""Collects analyst and data job posts in India from public company job boards."""
import html
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import pandas as pd
import requests

GREENHOUSE = ["purestorage", "rubrik", "stripe", "mongodb", "okta", "zscaler", "sumologic",
              "hackerrank", "inmobi", "zoominfo"]
LEVER = ["meesho", "cred", "paytm", "zeta", "fampay"]
SMARTRECRUITERS = ["Nagarro1", "Sutherland", "WNSGlobalServices144", "Continental", "Entain",
                   "BoschGroup", "Freshworks", "NielsenIQ", "Experian"]

# Data jobs only: an "Accounts Payable Analyst" or "Security Analyst" is not one.
TITLE = re.compile(r"\bdata\b|analytics|business intelligence|\bbi\b|insights|business.*analyst|"
                   r"reporting analyst|product analyst|decision scien", re.I)
INDIA = re.compile(r"india|bengaluru|bangalore|pune|mumbai|hyderabad|gurgaon|gurugram|delhi|noida|chennai", re.I)


def get(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def text_of(markup):
    """Turns web page markup into plain text."""
    return " ".join(re.sub(r"<[^>]+>", " ", html.unescape(markup or "")).split())


def wanted(title, location):
    return bool(TITLE.search(title) and INDIA.search(location or ""))


def post(company, title, location, description, url):
    return {"company": company, "title": title.strip(), "location": location,
            "description": description, "url": url}


def greenhouse(company):
    jobs = get(f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs?content=true")["jobs"]
    return [post(company, j["title"], j["location"]["name"], text_of(j["content"]), j["absolute_url"])
            for j in jobs if wanted(j["title"], j["location"]["name"])]


def lever(company):
    posts = []
    for j in get(f"https://api.lever.co/v0/postings/{company}?mode=json"):
        location = j["categories"].get("location", "")
        if wanted(j["text"], location):
            lists = " ".join(f"{part['text']} {text_of(part['content'])}" for part in j.get("lists", []))
            posts.append(post(company, j["text"], location, f"{j.get('descriptionPlain', '')} {lists}", j["hostedUrl"]))
    return posts


def smartrecruiters(company):
    base = f"https://api.smartrecruiters.com/v1/companies/{company}/postings"
    posts = []
    found, offset = [], 0
    while True:
        page = get(f"{base}?country=in&limit=100&offset={offset}")
        found += page["content"]
        offset += 100
        if offset >= page["totalFound"]:
            break
    for j in found:
        if not TITLE.search(j["name"]):
            continue
        detail = get(f"{base}/{j['id']}")
        sections = detail.get("jobAd", {}).get("sections", {})
        # Skip the "about the company" section: it is not about this job.
        description = " ".join(text_of(sections.get(key, {}).get("text"))
                               for key in ("jobDescription", "qualifications", "additionalInformation"))
        location = f"{j['location'].get('city', '')}, India"
        posts.append(post(company, j["name"], location, description, detail.get("postingUrl", "")))
    return posts


def main():
    sources = ([(greenhouse, c) for c in GREENHOUSE] + [(lever, c) for c in LEVER]
               + [(smartrecruiters, c) for c in SMARTRECRUITERS])

    def run(source):
        function, company = source
        try:
            return function(company)
        except (requests.RequestException, KeyError, ValueError) as error:
            print(f"  skipped {company}: {error}")
            return []

    with ThreadPoolExecutor(6) as pool:
        posts = [p for found in pool.map(run, sources) for p in found]

    frame = pd.DataFrame(posts).drop_duplicates(subset=["company", "title", "location", "description"])
    frame["collected_on"] = date.today().isoformat()
    Path("data").mkdir(exist_ok=True)
    frame.to_csv("data/posts_raw.csv", index=False)
    print(f"Saved {len(frame)} posts from {frame['company'].nunique()} companies")


if __name__ == "__main__":
    main()
