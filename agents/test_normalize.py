import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import extract_poc as e

ok = True
for ch in ["\u2010", "\u2011", "\u2013", "\u2014", "\u2015", "\u2212", "\ufe63", "\uff0d"]:
    same = e.normalize("Scholarship 2026-27 open") == e.normalize("Scholarship 2026" + ch + "27 open")
    print("OK  " if same else "FAIL", hex(ord(ch)))
    ok = ok and same

page = "The SML Saarthi Scholarship 2026\u201127 aims to support\n  girl students.\u00a0Income must not exceed INR 6,00,000."
quotes = ["The SML Saarthi Scholarship 2026-27 aims to support girl students.", "Income must not exceed INR 6,00,000."]
got = e.verified_text(quotes, page)
same = got == " ".join(quotes)
print("OK  " if same else "FAIL", "verified_text keeps both quotes")
ok = ok and same

print("ALL PASSED" if ok else "SOME FAILED")
