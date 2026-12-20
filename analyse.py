"""Cleans the job posts and counts skills, cities and experience asked for."""
import re

import pandas as pd

SKILLS = {
    "SQL": r"\bsql\b",
    # "Excel" the tool, not the verb ("to excel", "excel in").
    "Excel": r"(?<!to )(?<!will )(?<!you )(?<!who )\bexcel\b(?!\s+(?:in|at)\b)",
    "Python": r"\bpython\b",
    "R": r"\bR\b(?=\s*(?:,|/|\bor\b|\band\b|programming))",
    "Power BI": r"\bpower ?bi\b",
    "Tableau": r"\btableau\b",
    "Looker": r"\blooker\b",
    "Statistics": r"\bstatistic(?:s|al)\b",
    "A/B testing": r"\ba/b[ -]?test",
    "Machine learning": r"\bmachine learning\b",
    "Generative AI": r"\bgen(?:erative)? ?ai\b|\bllms?\b|\blarge language model",
    "Snowflake": r"\bsnowflake\b",
    "BigQuery": r"\bbig ?query\b",
    "dbt": r"\bdbt\b",
    "Communication": r"\bcommunicat(?:e|ion|ing)\b",
}
# "R" must be a capital letter; every other skill ignores capitals.
CASE_SENSITIVE = {"R"}

CITIES = {"Bengaluru": r"bengaluru|bangalore", "Gurugram": r"gurgaon|gurugram", "Pune": r"pune",
          "Mumbai": r"mumbai", "Hyderabad": r"hyderabad", "Chennai": r"chennai", "Noida": r"noida",
          "Delhi": r"delhi"}


def find_skills(text):
    return [name for name, pattern in SKILLS.items()
            if re.search(pattern, text, 0 if name in CASE_SENSITIVE else re.I)]


def find_city(location):
    for city, pattern in CITIES.items():
        if re.search(pattern, location, re.I):
            return city
    return "Other or not stated"


def min_experience(text):
    """Lowest number of years asked for, for example '3-5 years of experience' gives 3."""
    match = re.search(r"(\d{1,2})\s*(?:\+|(?:-|–|to)\s*\d{1,2}\s*\+?)?\s*(?:years?|yrs?)\b"
                      r"(?=[^.]{0,80}experience)", text, re.I)
    if not match:
        match = re.search(r"experience[^.\d]{0,30}(\d{1,2})\s*(?:\+|(?:-|–|to)\s*\d{1,2})?\s*(?:years?|yrs?)",
                          text, re.I)
    years = int(match.group(1)) if match else None
    return years if years is not None and years <= 20 else None


def role_type(title):
    for role, pattern in [("Data scientist", r"data scien"), ("Data engineer", r"data engineer"),
                          ("Business analyst", r"business.*analyst"),
                          ("Data / BI / analytics", r"data|\bbi\b|business intelligence|analytics|insights")]:
        if re.search(pattern, title, re.I):
            return role
    return "Other analyst"


def prepare(posts):
    """One clean row per post. Descriptions are left out of the result."""
    text = posts["title"] + " " + posts["description"].fillna("")
    clean = posts[["company", "title", "url", "collected_on"]].copy()
    clean["city"] = posts["location"].fillna("").map(find_city)
    clean["role"] = posts["title"].map(role_type)
    clean["min_years"] = text.map(min_experience).astype("Int64")
    clean["skills"] = text.map(lambda t: "; ".join(find_skills(t)))
    return clean


def skill_share(clean):
    """Percentage of posts that mention each skill."""
    counts = clean["skills"].str.split("; ").explode().value_counts()
    counts = counts[counts.index != ""]
    return (100 * counts / len(clean)).round(1).rename("percent_of_posts").rename_axis("skill")


def main():
    clean = prepare(pd.read_csv("data/posts_raw.csv"))
    clean.to_csv("data/posts_clean.csv", index=False)
    share = skill_share(clean)
    share.to_csv("data/skill_share.csv")

    print(f"Posts: {len(clean)}   Companies: {clean['company'].nunique()}")
    print("\nSkills (% of posts)\n" + share.to_string())
    print("\nCities\n" + clean["city"].value_counts().to_string())
    print("\nRoles\n" + clean["role"].value_counts().to_string())
    early = clean[clean["min_years"] <= 2]
    print(f"\nPosts stating experience: {clean['min_years'].notna().sum()}, of which 0-2 years: {len(early)}")
    print("Top skills for 0-2 years:\n" + skill_share(early).head(6).to_string())


if __name__ == "__main__":
    main()
