from extract_poc import gender_values

cases = [
    (["girl"], "girl students", ["female"]),
    (["Female"], "Only female candidates", ["female"]),
    (["female"], "girl students", ["female"]),
    (["women"], "women", ["female"]),
    (["boy"], "boys", ["male"]),
    (["female"], "open to boys and girls", None),
    (["female"], "women and transgender students", None),
    (["girl"], "daughters of drivers", None),
    (["male"], "female students", None),
    (["men"], "women", None),
    (["girl", "boy"], "boys and girls", None),
    (["other"], "girl students", None),
    ([], "girl students", None),
    ("girl", "girl students", None),
]
for value, quote, expected in cases:
    got = gender_values(value, quote)
    assert got == expected, f"{value} | {quote}: expected {expected}, got {got}"
print("genders OK")
