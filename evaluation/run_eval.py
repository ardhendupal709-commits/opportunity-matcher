import sys
sys.path.insert(0, ".")
from app.matcher import check_match
from evaluation.test_cases import CASES

correct = 0
for case in CASES:
    status, failed, passed, unclear = check_match(case["profile"], case["opp"])
    ok = status == case["expected"]
    note = case.get("expected_note")
    if note:
        ok = ok and any(note in reason for reason in unclear)
    correct += ok
    print(("PASS" if ok else "FAIL"), "-", case["name"],
          "| expected", case["expected"], "| got", status)

print(f"\nAccuracy: {correct}/{len(CASES)} = {100 * correct / len(CASES):.0f}%")
