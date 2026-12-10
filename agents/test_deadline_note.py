from extract_poc import verified_deadline_note as v

page = "KSB Scholarship application is due 30 November every year.\nOther Scheme last date is 31-10-2026."
names = ["KSB Scholarship", "Other Scheme"]
q = "due 30 November every year"

assert v("KSB Scholarship", q, None, page, names) == q
assert v("KSB Scholarship", q, "2026-11-30", page, names) is None   # full date exists
assert v("KSB Scholarship", None, None, page, names) is None
assert v("KSB Scholarship", "due 1 May every year", None, page, names) is None   # not on page
assert v("KSB Scholarship", "last date 31-10-2026", None, page, names) is None   # not yearly
assert v("Other Scheme", q, None, page, names) is None   # line names a different scheme
print("deadline_note tests OK")
