# Rule-based matcher, version 2.
# Opportunity fields match the Supabase "opportunities" table
# (title, category, organization, description, eligibility, deadline, link, rules).
# "rules" is a JSON column in that table. It holds only the rules the free-text
# "eligibility" column clearly states, because a computer can't check free text directly.
from datetime import date
KNOWN_RULES = {"years", "states", "genders", "min_cgpa", "max_income",
               "max_age", "max_experience", "skill"}

def check_match(profile, opp, today=None):
    today = today or date.today()
    failed, passed, unclear = [], [], []

    # Rule 1: has the deadline passed?
    deadline = opp.get("deadline")
    if deadline is None:
        note = opp.get("deadline_note")
        if note:
            unclear.append("deadline: " + note)
        else:
            unclear.append("deadline not listed, please check the official page")
    elif date.fromisoformat(deadline) < today:
        failed.append("deadline passed on " + deadline)
    else:
        passed.append("deadline still open")

    rules = opp.get("rules")
    if not rules:
        if (opp.get("eligibility") or "").strip():
            unclear.append("we couldn't check this automatically, please read the eligibility text")
        else:
            unclear.append("no eligibility text was found, please open the link and read the official page")
        rules = {}
    unknown = [k for k in rules if k not in KNOWN_RULES]
    if unknown:
        unclear.append("some rules couldn't be checked: " + ", ".join(unknown))

    # Rules where the student's value must be in an allowed list
    for rule, key, label in [("years", "year", "year"),
                             ("states", "state", "state"),
                             ("genders", "gender", "gender")]:
        if rule in rules:
            value = profile.get(key)
            if value is None:
                unclear.append(label + " is missing from your profile, so we can't check it")
            elif str(value).lower() in [str(v).lower() for v in rules[rule]]:
                passed.append(label + " fits")
            else:
                failed.append(label + " does not fit")

    # Rules with a minimum or maximum number
    # Units: max_income and the student's family_income are in rupees per year
    # (8 lakh = 800000). CGPA is on a 10-point scale.
    for rule, key, label, kind in [("min_cgpa", "cgpa", "CGPA", "min"),
                                   ("max_income", "family_income", "family income", "max"),
                                   ("max_age", "age", "age", "max"),
                                   ("max_experience", "experience_years", "experience", "max")]:
        if rule in rules:
            value = profile.get(key)
            if value is None:
                unclear.append(label + " is missing from your profile, so we can't check it")
            elif (kind == "min" and value < rules[rule]) or (kind == "max" and value > rules[rule]):
                failed.append(label + " does not fit")
            else:
                passed.append(label + " fits")

        # Rule: a required skill
    if "skill" in rules:
        skills = profile.get("skills")
        if skills is None:
            unclear.append("skills are missing from your profile, so we can't check the skill rule")
        elif str(rules["skill"]).lower() in [str(s).lower() for s in skills]:
            passed.append("has skill " + rules["skill"])
        else:
            failed.append("missing skill " + rules["skill"])

    if failed:
        status = "NOT ELIGIBLE"
    elif unclear:
        status = "CHECK MANUALLY"
    else:
        status = "ELIGIBLE"
    return status, failed, passed, unclear
