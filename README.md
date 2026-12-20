# What do data jobs in India ask for?

Real job posts from public company career boards, turned into answers for job seekers.

**Tools:** Python, pandas, Jupyter, Streamlit, GitHub Actions (weekly refresh). A Gemini AI check script is included but has not been run yet.

## Findings (120 posts, 22 companies, collected 20 December 2026)
- SQL appears in 55% of posts and Python in 48%.
- Generative AI (23%) appears more often than Power BI (20%) in this sample.
- Bengaluru has 69 of the 120 posts.
- In posts asking for 0 to 2 years, SQL (62%) and Power BI (46%) stand out. This is only 13 posts, so it is a hint, not proof.

## Limits
This is a sample from companies that use Greenhouse, Lever or SmartRecruiters, not the whole job market.
Skills are found by a word search, which can miss or over-count.
Job descriptions belong to the companies, so they are not stored in this repository.

## Run it
    pip install -r requirements.txt
    python collect.py
    python analyse.py
    streamlit run app.py
    python -m unittest

## AI check (needs your own Gemini key)
    $env:GEMINI_API_KEY = "your key"     # never save the key in a file here
    python ai_extract.py read
    python ai_extract.py sample          # then label 20 posts by hand
    python ai_extract.py score           # AI accuracy against word search accuracy
