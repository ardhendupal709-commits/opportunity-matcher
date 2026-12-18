from extract_poc import drop_umbrella_rows

def row(title, **kw):
    r = {"title": title, "deadline": None, "deadline_note": None, "eligibility": None, "rules": {}}
    r.update(kw)
    return r

def titles(rows):
    return [r["title"] for r in rows]

D = "2026-12-31"

# 1. Page 8 pattern: umbrella + 2 children -> umbrella dropped, order kept
rows = [row("Dr. Rajendra Prasad Scholarship Program 2026-27"),
        row("Dr. Rajendra Prasad Scholarship Program 2026-27 - 10th Passed", deadline=D),
        row("Dr. Rajendra Prasad Scholarship Program 2026-27 - 12th Passed", deadline=D)]
assert titles(drop_umbrella_rows(rows)) == [rows[1]["title"], rows[2]["title"]]

# 2. Indic AI pattern: umbrella + 4 children -> umbrella dropped
rows = [row("Indic AI Scholarship Program 2026-27")] + [
    row(f"Indic AI Scholarship Program 2026-27 - {x}", deadline=D) for x in ("CAT", "CUET", "CLAT", "JEE")]
assert len(drop_umbrella_rows(rows)) == 4

# 3. Fresh CSSS pattern: only ONE longer title -> kept, even with no deadline
rows = [row("CSSS"), row("CSSS (Merit Based Scheme)", deadline="2026-10-31")]
assert titles(drop_umbrella_rows(rows)) == ["CSSS", "CSSS (Merit Based Scheme)"]

# 4. Umbrella with a deadline, a deadline_note, eligibility or rules -> kept
kids = [row("X 2026-27 - A", deadline=D), row("X 2026-27 - B", deadline=D)]
for extra in ({"deadline": D}, {"deadline_note": "due 30 November every year"},
              {"eligibility": "Girl students"}, {"rules": {"genders": ["female"]}}):
    rows = [row("X 2026-27", **extra)] + kids
    assert len(drop_umbrella_rows(rows)) == 3, extra

# 5. Word boundary: "PM" is not the start of "PMSS ..." words
rows = [row("PM"), row("PMSS Scheme One", deadline=D), row("PMSS Scheme Two", deadline=D)]
assert len(drop_umbrella_rows(rows)) == 3

# 6. Dash and capital letters do not matter
rows = [row("SML Scholarship 2026\u201327"),
        row("sml scholarship 2026-27 - A", deadline=D),
        row("SML SCHOLARSHIP 2026-27 - B", deadline=D)]
assert len(drop_umbrella_rows(rows)) == 2

# 7. Edge cases: empty list, single row, input list not changed
assert drop_umbrella_rows([]) == []
one = [row("Only scheme")]
assert drop_umbrella_rows(one) == one
rows = [row("Y"), row("Y - 1", deadline=D), row("Y - 2", deadline=D)]
before = list(rows)
drop_umbrella_rows(rows)
assert rows == before
print("umbrella OK")
