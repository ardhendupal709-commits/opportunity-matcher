import extract_poc as ep
def t(items, elig, expect):
    got = ep.clean_rules(items, elig)
    print("OK " if got == expect else "FAIL", got, "expected", expect)
r = lambda k, v, q: [{"key": k, "value": v, "quote": q}]
q1 = "Parental income should not exceed Rs. 8 lakh per annum"
t(r("max_income", 800000, q1), q1, {"max_income": 800000})
t(r("max_income", 8, q1), q1, {})
q2 = "Students who do not belong to Rajasthan, Keralam and Karnataka"
t(r("states", ["rajasthan", "keralam", "karnataka"], q2), q2, {})
q3 = "Final-year students only"
t(r("years", [4], q3), q3, {})
q4 = "Only 2nd year students can apply"
t(r("years", [2], q4), q4, {"years": [2]})
q5 = "Open to female students only"
t(r("genders", ["male"], q5), q5, {})
t(r("genders", ["female"], q5), q5, {"genders": ["female"]})
t(r("caste", ["obc"], "OBC students"), "OBC students", {})
t(r("max_age", 25, "Age below 25 years"), q1, {})
t([], q1, {})
q6 = "Open to students from Rajasthan and Karnataka only"
t(r("states", ["rajasthan", "Karnataka"], q6), q6, {"states": ["Rajasthan", "Karnataka"]})
q7 = "Students domiciled in JAMMU AND KASHMIR"
t(r("states", ["Jammu and Kashmir"], q7), q7, {"states": ["Jammu and Kashmir"]})
