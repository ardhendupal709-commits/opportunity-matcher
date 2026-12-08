import sys
sys.path.insert(0, ".")
from app.matcher import check_match
from evaluation.test_cases import CASES

correct = 0
for case in CASES:
    status = check_match(case["profile"], case["opp"])[0]
    ok = status == case["expected"]
    correct += ok
    print(("PASS" if ok else "FAIL"), "-", case["name"],
          "| expected", case["expected"], "| got", status)

print(f"\nAccuracy: {correct}/{len(CASES)} = {100 * correct / len(CASES):.0f}%")