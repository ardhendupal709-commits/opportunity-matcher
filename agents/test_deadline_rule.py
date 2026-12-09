# Offline test: a yearly rule with no year must never become a real date.
import extract_poc as ep

page = (
    "KSB Merit Scheme\n"
    "Applications are due by 30 November every year at online.ksb.gov.in.\n"
    "KSB Fresh Scheme last date 30-11-2026\n"
)
names = ["KSB Merit Scheme", "KSB Fresh Scheme"]

r1 = ep.verified_deadline(
    "KSB Merit Scheme", "2026-11-30",
    "Applications are due by 30 November every year", page, names)
print("rule, no year ->", r1, "(expected None)")

r2 = ep.verified_deadline(
    "KSB Fresh Scheme", "2026-11-30",
    "KSB Fresh Scheme last date 30-11-2026", page, names)
print("full date      ->", r2, "(expected 2026-11-30)")
