import os, sys
os.environ.setdefault("GROQ_API_KEY", "test")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_poc as ep

PAGE = "\n".join([
    "Pragati Scholarship Scheme:",
    "Swanath Scholarship Scheme (Technical Diploma/Degree):",
    "AICTE Swanath Scholarship Scheme 2026-27",
    "Eligibility",
    "AICTE Swanath Scholarship Scheme 2026-27 | Deadline Date: 31-Dec-2026",
    "Apply Now",
    "AICTE \u2013 Swanath Scholarship Scheme (Technical Diploma/Degree) 2024-25 | Deadline Date: 15-Dec-2024",
    "Application Closed",
    "Who is eligible for Pragati Scholarship Scheme?",
])
NAMES = [
    "Pragati Scholarship Scheme",
    "Swanath Scholarship Scheme (Technical Diploma/Degree)",
    "AICTE Swanath Scholarship Scheme 2026-27",
    "AICTE - Swanath Scholarship Scheme (Technical Diploma/Degree) 2024-25",
]

# 1. generic names without a dated line are dropped; a dash that differs from the page still matches
assert ep.keep_dated_names(NAMES, PAGE) == [NAMES[2], NAMES[3]]
# 2. page without any dated line: nothing is dropped
plain = ["Scheme A", "Scheme B", "Scheme C"]
assert ep.keep_dated_names(plain, "Scheme A\nScheme B") == plain
# 3. together with the closed filter only the open dated scheme is left
assert ep.keep_dated_names(ep.drop_closed_names(NAMES, PAGE), PAGE) == [NAMES[2]]
print("dated OK")

# 4. the generic name "Saksham Scholarship Scheme" (inside the title) must not break the deadline check
PAGE2 = "\n".join([
    "Saksham Scholarship Scheme",
    "AICTE Swanath Scholarship Scheme 2026-27",
    "Eligibility",
    "AICTE Swanath Scholarship Scheme 2026-27 | Deadline Date: 31-Dec-2026",
    "Apply Now",
    "AICTE Saksham Scholarship Scheme for Specially Abled Students 2026-27",
    "Eligibility",
    "AICTE Saksham Scholarship Scheme for Specially Abled Students 2026-27 | Deadline Date: 31-Dec-2026",
    "Apply Now",
])
T = "AICTE Saksham Scholarship Scheme for Specially Abled Students 2026-27"
ALL = ["Saksham Scholarship Scheme", "AICTE Swanath Scholarship Scheme 2026-27", T]
Q = "Deadline Date: 31-Dec-2026"
assert ep.verified_deadline(T, "2026-12-31", Q, PAGE2, ALL) is None
assert ep.verified_deadline(T, "2026-12-31", Q, PAGE2, ep.keep_dated_names(ALL, PAGE2)) == "2026-12-31"
print("dated all_names OK")
