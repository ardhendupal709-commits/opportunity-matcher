import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_poc as ep

Q = "Last date for students is 31-10-2026"
D = "2026-10-31"

# 1. two names joined by "and", one shared date: both get it
A, B = "Alpha Scholarship Scheme", "Beta Scholarship Scheme"
P1 = f'Applications for the "{A}" and "{B}" are open. {Q}.'
assert ep.verified_deadline(A, D, Q, P1, [A, B]) == D
assert ep.verified_deadline(B, D, Q, P1, [A, B]) == D

# 2. names in different sentences: only the closest one gets the date
P2 = f'Applications for "{A}" are closed. {B} is open. {Q}.'
assert ep.verified_deadline(A, D, Q, P2, [A, B]) is None
assert ep.verified_deadline(B, D, Q, P2, [A, B]) == D

# 3. two names on separate lines with nothing joining them: no grouping
P3 = f"{A}\n{B}\n{Q}."
assert ep.verified_deadline(A, D, Q, P3, [A, B]) is None
assert ep.verified_deadline(B, D, Q, P3, [A, B]) == D

# 4. a name that is only the first part of a longer name must not take the date
G1 = "Gamma Scholarship Scheme (CSSS)"
G2 = "Gamma Scholarship Scheme (CSSS) (Merit Based Scheme)"
G3 = "Delta Special Scheme (Merit Based Scheme)"
P4 = f'Renewal for the "{G2}" and "{G3}" is open. {Q}.'
ALL = [G1, G2, G3]
assert ep.verified_deadline(G1, D, Q, P4, ALL) is None
assert ep.verified_deadline(G2, D, Q, P4, ALL) == D
assert ep.verified_deadline(G3, D, Q, P4, ALL) == D
print("grouped OK")
