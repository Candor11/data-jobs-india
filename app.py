"""Web app for the results. Run: streamlit run app.py"""
import pandas as pd
import streamlit as st

from analyse import skill_share

st.set_page_config(page_title="Data jobs in India", layout="wide")
st.title("What do data jobs in India ask for?")

posts = pd.read_csv("data/posts_clean.csv")
posts["skills"] = posts["skills"].fillna("")
st.caption(f"{len(posts)} job posts from {posts['company'].nunique()} company career boards, "
           f"collected on {posts['collected_on'].max()}. A sample, not the whole market.")

cities = st.multiselect("City", sorted(posts["city"].unique()))
roles = st.multiselect("Role", sorted(posts["role"].unique()))
early_only = st.checkbox("Only posts asking for 0 to 2 years")

view = posts
if cities:
    view = view[view["city"].isin(cities)]
if roles:
    view = view[view["role"].isin(roles)]
if early_only:
    view = view[view["min_years"] <= 2]

st.metric("Matching posts", len(view))
if view.empty:
    st.info("No posts match. Remove a filter.")
else:
    st.subheader("Skills mentioned (% of matching posts)")
    st.bar_chart(skill_share(view), horizontal=True, sort="-percent_of_posts")
    st.subheader("The posts")
    st.dataframe(view[["company", "title", "city", "min_years", "url"]], hide_index=True,
                 column_config={"url": st.column_config.LinkColumn("link")})
