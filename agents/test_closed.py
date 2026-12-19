from extract_poc import drop_closed_names

PAGE = """All India Council For Technical Education (AICTE) Scholarships 2026-27
Apply Now
Swanath Scholarship Scheme (Technical Diploma/Degree):
This scholarship is awarded to students enrolled in technical diploma or degree courses.
AICTE Swanath Scholarship Scheme 2026-27
AICTE Swanath Scholarship Scheme 2026-27 | Deadline Date: 31-Dec-2026
View Details
Apply Now
AICTE Saksham Scholarship Scheme for Specially Abled Student 2025-26
AICTE Saksham Scholarship Scheme for Specially Abled Student 2025-26 | Deadline Date: 15-Dec-2025
View Details
Application Closed
AICTE \u2013 Swanath Scholarship Scheme (Technical Diploma/Degree) 2024-25
AICTE \u2013 Swanath Scholarship Scheme (Technical Diploma/Degree) 2024-25 | Deadline Date: 15-Dec-2024
View Details
Application Closed
Last Scheme 2026-27
Last Scheme 2026-27 | Deadline Date: 31-Dec-2026
"""

def run(names, page=PAGE):
    return drop_closed_names(names, page)

N_OPEN = "AICTE Swanath Scholarship Scheme 2026-27"
N_C1 = "AICTE Saksham Scholarship Scheme for Specially Abled Student 2025-26"
N_C2 = "AICTE \u2013 Swanath Scholarship Scheme (Technical Diploma/Degree) 2024-25"
N_INTRO = "Swanath Scholarship Scheme (Technical Diploma/Degree)"
N_LAST = "Last Scheme 2026-27"

# 1. Closed names dropped, open one kept, order kept
assert run([N_C2, N_OPEN, N_C1]) == [N_OPEN]
# 2. A name without a year that is also at an open place is kept
assert run([N_INTRO]) == [N_INTRO]
# 3. Last block with no marker after it is kept
assert run([N_LAST]) == [N_LAST]
# 4. A name that is not on the page is kept
assert run(["Some Other Scheme"]) == ["Some Other Scheme"]
# 5. A page without markers: nothing is dropped
plain = "Scheme A 2024-25\nDeadline Date: 01-01-2025\nScheme B 2026-27\n"
assert run(["Scheme A 2024-25", "Scheme B 2026-27"], plain) == ["Scheme A 2024-25", "Scheme B 2026-27"]
# 6. Capital letters and dash style do not matter
assert run(["aicte - swanath scholarship scheme (technical diploma/degree) 2024-25"]) == []
# 7. Empty list, and the input list is not changed
assert run([]) == []
names = [N_C1, N_OPEN]
before = list(names)
run(names)
assert names == before
# 8. A name split over two page lines is not found line by line: kept
split = "Big Scheme\n2024-25\nView Details\nApplication Closed\n"
assert run(["Big Scheme 2024-25"], split) == ["Big Scheme 2024-25"]
print("closed OK")
