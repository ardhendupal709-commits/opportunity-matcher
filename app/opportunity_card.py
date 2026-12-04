import streamlit as st

st.title("Opportunity Finder")
st.caption("Prototype: one hardcoded opportunity card")

# This data is typed in by hand for now. Later it will come from the database.
opportunity = {
    "title": "Sample Merit Scholarship",
    "type": "Scholarship",
    "deadline": "2026-12-31",
    "eligibility": "Final-year engineering students with 7.5+ CGPA",
    "link": "https://example.com",
}

with st.container(border=True):
    st.subheader(opportunity["title"])
    st.write(f"**Type:** {opportunity['type']}")
    st.write(f"**Deadline:** {opportunity['deadline']}")
    st.write(f"**Eligibility:** {opportunity['eligibility']}")
    st.link_button("Learn more", opportunity["link"])
