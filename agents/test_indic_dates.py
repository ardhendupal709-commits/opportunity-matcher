import sys
sys.path.insert(0, "agents")
import extract_poc as E

T = "Indic AI Scholarship Program 2026-27"
page = "\n".join([T, "CAT", "Eligibility", "Deadline Date:", "31-Dec-2026", "Open to", "PAN-India"])
cases = [
    ("label and date quoted together (date is on the NEXT page line)", "2026-12-31", "Deadline Date: 31-Dec-2026", "2026-12-31"),
    ("quote is only the date line", "2026-12-31", "31-Dec-2026", "2026-12-31"),
    ("quote with U+2011 hyphens", "2026-12-31", "31\u2011Dec\u20112026", "2026-12-31"),
    ("quote is only the label, no date", "2026-12-31", "Deadline Date:", None),
    ("verification wording", "2026-12-31", "Verification Deadline Date: 31-Dec-2026", None),
    ("date not on the page", "2026-11-30", "Deadline Date: 30-Nov-2026", None),
]
bad = 0
for label, date, quote, expected in cases:
    got = E.verified_deadline(T, date, quote, page, [T])
    ok = got == expected
    bad += not ok
    print("OK  " if ok else "FAIL", label, "->", got, "(expected", expected, ")")
print("ALL PASSED" if bad == 0 else f"{bad} FAILED")
