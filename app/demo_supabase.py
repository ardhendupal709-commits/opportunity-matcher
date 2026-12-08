import sys

from matcher import check_match
from supabase_loader import load_opportunities

sys.stdout.reconfigure(encoding="utf-8")

students = {
    "Student A (3rd year, CGPA 8.0, Python, female, Sample State)": {
        "year": 3, "cgpa": 8.0, "skills": ["python"], "family_income": 500000,
        "gender": "female", "state": "Sample State", "age": 21, "experience_years": 0},
    "Student B (4th year, CGPA 6.5, no skills, male, other state)": {
        "year": 4, "cgpa": 6.5, "skills": [], "family_income": 1200000,
        "gender": "male", "state": "Other State", "age": 22, "experience_years": 0},
}

opportunities = load_opportunities()
print(f"Loaded {len(opportunities)} opportunities from Supabase\n")

for name, profile in students.items():
    print(name)
    for opp in opportunities:
        try:
            status, failed, passed, unclear = check_match(profile, opp)
        except Exception as error:
            print(f"  ERROR           {opp.get('title')}  [{error}]")
            continue
        print(f"  {status:15} {opp.get('title')}  {failed + unclear}")
    print()
