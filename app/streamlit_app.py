import html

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
CSS_CLASS = {"ELIGIBLE": "ok", "CHECK MANUALLY": "warn", "NOT ELIGIBLE": "bad"}
BADGE_TEXT = {"ELIGIBLE": "🟢 Eligible", "CHECK MANUALLY": "🟡 Check manually", "NOT ELIGIBLE": "🔴 Not eligible"}
NOTE = {
    "ELIGIBLE": "This profile meets all the listed rules.",
    "CHECK MANUALLY": "Some details are missing or unclear, so please check this one yourself.",
    "NOT ELIGIBLE": "This profile does not meet one or more rules.",
}

st.markdown(
    """
<style>
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 1.5rem; max-width: 860px; }

.hero {
  background: linear-gradient(135deg, #16385C 0%, #1F4E79 55%, #2F7BB8 100%);
  color: #FFFFFF; border-radius: 16px; padding: 1.6rem 1.6rem 1.4rem 1.6rem;
  margin-bottom: 1.1rem;
}
.hero h1 { color: #FFFFFF; font-size: 2rem; margin: 0 0 0.3rem 0; padding: 0; }
.hero p { color: #DCE9F5; margin: 0; font-size: 1rem; }

.profile-box {
  background: #F3F6FA; border: 1px solid #DDE5EE; border-radius: 12px;
  padding: 0.7rem 0.9rem; margin: 0.4rem 0 0.8rem 0;
}
.profile-box .title { font-size: 0.75rem; font-weight: 700; color: #5A6B7F;
  text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.4rem; }

.chip {
  display: inline-block; background: #FFFFFF; border: 1px solid #D5DEE9; color: #1B2430;
  border-radius: 999px; padding: 0.15rem 0.65rem; margin: 0.15rem 0.3rem 0.15rem 0;
  font-size: 0.82rem;
}

.summary-row { display: flex; gap: 0.6rem; margin: 0.6rem 0 0.3rem 0; }
.summary-card {
  flex: 1; min-width: 0; padding: 0.75rem 0.4rem; border-radius: 12px;
  text-align: center; border: 1px solid transparent;
}
.summary-card .count { font-size: 2rem; font-weight: 700; line-height: 1.1; }
.summary-card .name { font-size: 0.8rem; font-weight: 600; }
.summary-card.ok { background: #E8F5EC; border-color: #B7DFC2; color: #1E6B35; }
.summary-card.warn { background: #FFF4DC; border-color: #F2D794; color: #8A5A00; }
.summary-card.bad { background: #FDE9E9; border-color: #F1B8B8; color: #A12626; }

.opp-card {
  background: #FFFFFF; border: 1px solid #DDE5EE; border-left: 6px solid #9AA8B8;
  border-radius: 12px; padding: 0.9rem 1rem; margin: 0.7rem 0;
  box-shadow: 0 1px 3px rgba(20, 40, 70, 0.06);
}
.opp-card.ok { border-left-color: #2E9E55; }
.opp-card.warn { border-left-color: #E0A100; }
.opp-card.bad { border-left-color: #D64545; }
.opp-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 0.6rem; flex-wrap: wrap; }
.opp-title { font-size: 1.05rem; font-weight: 700; color: #1B2430; flex: 1; min-width: 55%; }
.badge { font-size: 0.75rem; font-weight: 700; border-radius: 999px; padding: 0.2rem 0.7rem; white-space: nowrap; }
.badge.ok { background: #E8F5EC; color: #1E6B35; }
.badge.warn { background: #FFF4DC; color: #8A5A00; }
.badge.bad { background: #FDE9E9; color: #A12626; }
.opp-note { color: #5A6B7F; font-size: 0.85rem; margin: 0.35rem 0 0.2rem 0; }
.meta { margin: 0.4rem 0 0.2rem 0; }
.meta .chip { background: #F3F6FA; }
.meta a { color: #1F4E79; font-weight: 600; text-decoration: none; }
.reasons { margin-top: 0.5rem; }
.reasons .rtitle { font-size: 0.82rem; font-weight: 700; margin-top: 0.4rem; }
.reasons ul { margin: 0.15rem 0 0.2rem 1.1rem; padding: 0; font-size: 0.88rem; color: #2B3645; }
.elig-text { margin-top: 0.5rem; font-size: 0.78rem; color: #6B7A8C; }
.page-footer { text-align: center; color: #7B8998; font-size: 0.78rem; margin-top: 1.5rem; }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data(ttl=60)
def get_opportunities():
    return load_opportunities()


def show(value):
    return value if value else "Not listed"


def esc(value):
    return html.escape(str(value))


def chip(text):
    return f'<span class="chip">{esc(text)}</span>'


def summary_card(css_class, name, count):
    return (
        f'<div class="summary-card {css_class}">'
        f'<div class="count">{count}</div><div class="name">{esc(name)}</div></div>'
    )


def reason_block(title, mark, items):
    if not items:
        return ""
    lis = "".join(f"<li>{esc(item)}</li>" for item in items)
    return f'<div class="rtitle">{mark} {esc(title)}</div><ul>{lis}</ul>'


def card_html(status, failed, passed, unclear, opp):
    css = CSS_CLASS[status]
    deadline = show(opp.get("deadline") or opp.get("deadline_note"))
    link = opp.get("link")
    if link and str(link).startswith(("http://", "https://")):
        link_html = f'<a href="{html.escape(str(link), quote=True)}" target="_blank" rel="noopener noreferrer">Open page ↗</a>'
    else:
        link_html = '<span class="chip">Link not listed</span>'
    meta = (
        chip("📂 " + show(opp.get("category")))
        + chip("🏛️ " + show(opp.get("organization")))
        + chip("📅 " + deadline)
        + link_html
    )
    reasons = (
        reason_block("Does not fit", "❌", failed)
        + reason_block("Needs checking", "⚠️", unclear)
        + reason_block("Fits", "✅", passed)
    )
    text = opp.get("eligibility")
    if text:
        text = str(text)
        if len(text) > 400:
            text = text[:400].rstrip() + "…"
        elig = f'<div class="elig-text"><b>Eligibility text:</b> {esc(text)}</div>'
    else:
        elig = ""
    return (
        f'<div class="opp-card {css}">'
        f'<div class="opp-top"><div class="opp-title">{esc(show(opp.get("title")))}</div>'
        f'<span class="badge {css}">{esc(BADGE_TEXT[status])}</span></div>'
        f'<div class="opp-note">{esc(NOTE[status])}</div>'
        f'<div class="meta">{meta}</div>'
        f'<div class="reasons">{reasons}</div>{elig}</div>'
    )


st.markdown(
    '<div class="hero"><h1>🎓 Opportunity Matcher</h1>'
    "<p>Find the scholarships and schemes a student profile fits, checked against live data.</p></div>",
    unsafe_allow_html=True,
)

choice = st.selectbox("Choose a student profile", list(students.keys()))
profile = students[choice]
skills_text = ", ".join(profile["skills"]) if profile["skills"] else "none"
st.markdown(
    '<div class="profile-box"><div class="title">Selected profile</div>'
    + chip(f"Year {profile['year']}")
    + chip(f"CGPA {profile['cgpa']}")
    + chip(f"Age {profile['age']}")
    + chip(f"{profile['experience_years']} yrs experience")
    + chip(f"Skills: {skills_text}")
    + chip(str(profile["gender"]).capitalize())
    + chip(profile["state"])
    + chip(f"Family income ₹{profile['family_income']:,}")
    + "</div>",
    unsafe_allow_html=True,
)

if st.button("🔄 Refresh opportunities"):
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

eligible = [r for r in results if r[0] == "ELIGIBLE"]
manual = [r for r in results if r[0] == "CHECK MANUALLY"]
not_eligible = [r for r in results if r[0] == "NOT ELIGIBLE"]

st.markdown(
    '<div class="summary-row">'
    + summary_card("ok", "🟢 Eligible", len(eligible))
    + summary_card("warn", "🟡 Check manually", len(manual))
    + summary_card("bad", "🔴 Not eligible", len(not_eligible))
    + "</div>",
    unsafe_allow_html=True,
)
st.caption(f"{len(results)} opportunities checked")


def render(group, empty_text):
    if not group:
        st.info(empty_text)
        return
    for status, failed, passed, unclear, opp in group:
        st.markdown(card_html(status, failed, passed, unclear, opp), unsafe_allow_html=True)


tab_all, tab_ok, tab_warn, tab_bad = st.tabs(
    [
        f"All ({len(results)})",
        f"Eligible ({len(eligible)})",
        f"Check manually ({len(manual)})",
        f"Not eligible ({len(not_eligible)})",
    ]
)
with tab_all:
    render(results, "No opportunities found yet. New ones appear here once they are loaded into the database.")
with tab_ok:
    render(eligible, "No fully eligible opportunities for this profile right now.")
with tab_warn:
    render(manual, "Nothing needs manual checking.")
with tab_bad:
    render(not_eligible, "No opportunities were ruled out for this profile.")

with st.expander("How does the matching work?"):
    st.markdown(
        "- 🟢 **Eligible**: the profile meets every rule written for the opportunity.\n"
        "- 🟡 **Check manually**: some information is missing, so it is never marked as not eligible by guesswork.\n"
        "- 🔴 **Not eligible**: the profile clearly fails at least one rule.\n\n"
        "Results are a guide only. Always confirm details on the official page before applying."
    )

st.markdown(
    '<div class="page-footer">Opportunity Matcher · Rule-based matching on live Supabase data</div>',
    unsafe_allow_html=True,
)