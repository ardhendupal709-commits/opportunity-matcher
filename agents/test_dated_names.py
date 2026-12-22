import os
os.environ.setdefault("GROQ_API_KEY", "test")
import extract_poc as ep

page = """Intro Scheme:
A Scheme 2026-27 | Deadline Date: 31-Dec-2026
Apply Now
B Scheme 2025-26 | Deadline Date: 15-Dec-2025
Application Closed"""
assert ep.dated_line_names(page) == ["A Scheme 2026-27", "B Scheme 2025-26"]
assert ep.dated_line_names("no dates here") == []

def boom(*args):
    raise AssertionError("the model name search must not run")

ep.find_scheme_names = boom
ep.extract_details = lambda name, *a: {"title": name, "deadline": None, "deadline_note": None,
                                       "eligibility": None, "rules": {}, "link": None}
assert [r["title"] for r in ep.extract_opportunities(page)] == ["A Scheme 2026-27"]
print("dated names OK")