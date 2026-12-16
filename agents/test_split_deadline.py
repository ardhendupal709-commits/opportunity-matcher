from extract_poc import verified_deadline

page = """SML Mahindra Scholarship Program 2026-27
Read More...
SML Saarthi Scholarship 2026–27
Eligibility
Deadline Date:
15-Dec-2026
Open to girl students
Application Closed
SML Unnati Scholarship 2026-27
Eligibility
Deadline Date:
30-Nov-2026
Open to girl students
Featured Scholarships
GSK Scholars Programme 2026–27
Deadline Date: 10-Jan-2027
TATA AIA Paras Scholarship Program 2026-27
Deadline Date: 07-Jan-2027
"""
names = ["SML Mahindra Scholarship Program 2026-27", "SML Saarthi Scholarship 2026–27",
         "SML Unnati Scholarship 2026–27", "GSK Scholars Programme 2026–27",
         "TATA AIA Paras Scholarship Program 2026-27"]
S, U, G, T = names[1], names[2], names[3], names[4]

assert verified_deadline(S, "2026-12-15", "Deadline Date: 15-Dec-2026", page, names) == "2026-12-15"
assert verified_deadline(U, "2026-11-30", "Deadline Date: 30-Nov-2026", page, names) == "2026-11-30"
assert verified_deadline(G, "2027-01-10", "Deadline Date: 10-Jan-2027", page, names) == "2027-01-10"
assert verified_deadline(S, "2026-11-30", "Deadline Date: 30-Nov-2026", page, names) is None  # Unnati's date
assert verified_deadline(names[0], "2026-12-15", "Deadline Date: 15-Dec-2026", page, names) is None  # parent
assert verified_deadline(G, "2027-01-07", "Deadline Date: 07-Jan-2027", page, names) is None  # TATA's date
print("ALL PASSED")