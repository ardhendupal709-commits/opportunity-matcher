import os
os.environ.setdefault("GROQ_API_KEY", "test")
from extract_poc import drop_duplicate_names as d

A, N = "POST GRADUATE SCHOLARSHIP SCHEME", "PG Scholarship 2026-27 Notification"
P, Q = "Prime Minister’s Scholarship Scheme", "PM Scholarship Scheme"
assert d([A, N]) == [A]
assert d([N]) == [N]
assert d([Q, P]) == [P]
assert d(["X 2025-26", "X 2026-27"]) == ["X 2025-26", "X 2026-27"]
print("duplicate names OK")