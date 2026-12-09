# agents/ (owner: Arign)
Extraction agent (Groq). Run: `python agents/extract_poc.py <page_text_file> [source]`

Output: a JSON list, one dict per scheme. Keys, in this order:
title, category, organization, description, eligibility, deadline, link, source, rules

- deadline: "YYYY-MM-DD" or null. Never guessed: a rule without a year ("due 30 November every year") gives null.
- organization, description, link, source: often null (the page text does not give them).
- rules: object with only these keys, only when an eligibility quote states them, else {}
  - numbers: min_cgpa, max_income (rupees per year), max_age, max_experience
  - lists: years (numbers), genders ("female"/"male"), states (e.g. "Rajasthan", allowed states only)
  - text: skill (lowercase)
- Exclusions ("do not belong to Rajasthan...") and unclear text give {}.

Offline test (no Groq tokens): `python agents/test_rules.py`
Real model runs are limited by the Groq daily token limit: run once or twice a day at most.
