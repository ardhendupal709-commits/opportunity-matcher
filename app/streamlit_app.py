import streamlit as st

from matcher import check_match
from supabase_loader import load_opportunities

st.set_page_config(page_title="Opportunity Matcher", page_icon="🎓", layout="centered")

students = {
    "Student A (3rd year, CGPA 8.0, Python, female, Sample State)": {
        "year": 3, "cgpa": 8.0, "skills": ["python"], "family_income": 500000,
        "gender": "female", "state": "Sample State", "age": 21, "experience_years": 0},
    "Student B (4th year, CGPA 6.5, no skills, male, other state)": {
        "year": 4, "cgpa": 6.5, "skills": [], "family_income": 1200000,
        "gender": "male", "state": "Other State", "age": 22, "experience_years": 0},
    "Student C (4th year, CGPA 7.0, SQL, 28 years old, 8 years experience)": {
        "year": 4, "cgpa": 7.0, "skills": ["sql", "excel"], "family_income": 300000,
        "gender": "male", "state": "Other State", "age": 28, "experience_years": 8},
}

ORDER = {"ELIGIBLE": 0, "CHECK MANUALLY": 1, "NOT ELIGIBLE": 2}


@st.cache_data(ttl=60)
def get_opportunities():
    return load_opportunities()


def show(value):
    return value if value else "Not listed"


st.title("Opportunity Matcher")
st.caption("Matches a student profile against the live Supabase opportunities.")

choice = st.selectbox("Choose a student profile", list(students.keys()))
profile = students[choice]

if st.button("Refresh opportunities"):
    get_opportunities.clear()

try:
    opportunities = get_opportunities()
except Exception as error:
    st.error(f"Could not load opportunities: {error}")
    st.stop()

results = []
for opp in opportunities:
    try:
        status, failed, passed, unclear = check_match(profile, opp)
    except Exception as error:
        status, failed, passed, unclear = "CHECK MANUALLY", [], [], [f"could not check: {error}"]
    results.append((status, failed, passed, unclear, opp))

results.sort(key=lambda r: ORDER[r[0]])

col1, col2, col3 = st.columns(3)
col1.metric("🟢 Eligible", sum(r[0] == "ELIGIBLE" for r in results))
col2.metric("🟡 Check manually", sum(r[0] == "CHECK MANUALLY" for r in results))
col3.metric("🔴 Not eligible", sum(r[0] == "NOT ELIGIBLE" for r in results))
st.caption(f"{len(results)} opportunities checked")
st.divider()

for status, failed, passed, unclear, opp in results:
    deadline_text = opp.get("deadline") or opp.get("deadline_note") or "deadline not listed"
    icon = {"ELIGIBLE": "🟢", "CHECK MANUALLY": "🟡", "NOT ELIGIBLE": "🔴"}[status]
    label = f"{icon} {status} - {show(opp.get('title'))} ({deadline_text})"
    with st.expander(label):
        if status == "ELIGIBLE":
            st.success(status)
        elif status == "NOT ELIGIBLE":
            st.error(status)
        else:
            st.warning(status)
        st.write(f"**Category:** {show(opp.get('category'))}")
        st.write(f"**Organization:** {show(opp.get('organization'))}")
        st.write(f"**Deadline:** {show(opp.get('deadline') or opp.get('deadline_note'))}")
        if opp.get("link"):
            st.write(f"**Link:** {opp['link']}")
        else:
            st.write("**Link:** Not listed")
        for label, items in [("Does not fit", failed), ("Needs checking", unclear), ("Fits", passed)]:
            if items:
                st.write(f"**{label}:**")
                for item in items:
                    st.write("- " + item)
        if opp.get("eligibility"):
            st.write("**Eligibility text:** " + opp["eligibility"])
