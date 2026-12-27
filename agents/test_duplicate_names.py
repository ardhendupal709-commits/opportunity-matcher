import os
os.environ.setdefault("GROQ_API_KEY", "test")
from extract_poc import drop_duplicate_names as d

A, N = "POST GRADUATE SCHOLARSHIP SCHEME", "PG Scholarship 2026-27 Notification"
P, Q = "Prime Minister’s Scholarship Scheme", "PM Scholarship Scheme"
assert d([A, N]) == [A]
assert d([N]) == [N]
assert d([Q, P]) == [P]
assert d(["X 2025-26", "X 2026-27"]) == ["X 2025-26", "X 2026-27"]
assert d([A, "PG Scholarship 2026-27"]) == [A]
assert d(["EY Disha Scholarship Program 2026", "EY Disha Scholarship Program"]) == ["EY Disha Scholarship Program 2026"]
assert d(["X (Merit Based Scheme)", "X"]) == ["X (Merit Based Scheme)", "X"]
print("duplicate names OK")