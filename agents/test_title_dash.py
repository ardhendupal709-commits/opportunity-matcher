import extract_poc
from extract_poc import clean_title, extract_details

assert clean_title("SML Unnati Scholarship 2026–27") == "SML Unnati Scholarship 2026-27"
assert clean_title("SML Unnati Scholarship 2026\u201127") == "SML Unnati Scholarship 2026-27"
assert clean_title("WINGS \u2014 Women INspiring Growth") == "WINGS - Women INspiring Growth"
assert clean_title("  Kotak   Kanya \u200bScholarship 2026-27 ") == "Kotak Kanya Scholarship 2026-27"
assert clean_title("Plain Title 2026-27") == "Plain Title 2026-27"

# The row's title is cleaned, whichever dash the model used (no Groq call: ask_model is replaced)
extract_poc.ask_model = lambda prompt, text: {}
a = extract_details("SML Unnati Scholarship 2026–27", "page text", None, ["SML Unnati Scholarship 2026–27"])
b = extract_details("SML Unnati Scholarship 2026-27", "page text", None, ["SML Unnati Scholarship 2026-27"])
assert a["title"] == b["title"] == "SML Unnati Scholarship 2026-27"
print("ALL PASSED")