from matcher import check_match

# Made-up opportunities, using the same fields as the database table.
# The last one has an old deadline on purpose, to test expired schemes.
opportunities = [
    {"title": "Merit Scholarship for Engineering Students", "category": "Scholarship",
     "deadline": "2027-01-31", "rules": {"min_cgpa": 7.5, "max_income": 800000}},
    {"title": "Summer Software Internship", "category": "Internship",
     "deadline": "2027-02-15", "rules": {"years": [2, 3], "skill": "python"}},
    {"title": "State Women in Tech Scholarship", "category": "Government scheme",
     "deadline": "2027-03-10", "rules": {"genders": ["female"], "states": ["Sample State"]}},
    {"title": "Junior Data Analyst Job", "category": "Job",
     "deadline": "2027-02-28", "rules": {"years": [4], "skill": "sql", "max_experience": 1}},
    {"title": "National Hackathon Fellowship", "category": "Fellowship",
     "deadline": "2027-01-20", "rules": {"max_age": 24}},
    {"title": "Expired Sample Scholarship", "category": "Scholarship",
     "deadline": "2026-10-31", "rules": {"min_cgpa": 6.0}},
    {"title": "Scheme with no rules written", "category": "Government scheme",
     "deadline": None},
]

students = {
    "Student A (3rd year, CGPA 8.0, Python, female, Sample State)": {
        "year": 3, "cgpa": 8.0, "skills": ["python"], "family_income": 500000,
        "gender": "female", "state": "Sample State", "age": 21, "experience_years": 0},
    "Student B (4th year, CGPA 6.5, no skills, male, other state)": {
        "year": 4, "cgpa": 6.5, "skills": [], "family_income": 1200000,
        "gender": "male", "state": "Other State", "age": 22, "experience_years": 0},
    "Student C (4th year, CGPA 7.0, SQL, 28 years old, 8 years experience)": {
        "year": 4, "cgpa": 7.0, "skills": ["sql", "excel"], "family_income": 300000,
        "gender": "male", "state": "Other State", "age": 28, "experience_years": 8},
}

for name, profile in students.items():
    print(name)
    for opp in opportunities:
        status, failed, passed, unclear = check_match(profile, opp)
        notes = failed + unclear
        print(f"  {status:15} {opp['title']}  {notes}")
    print()
