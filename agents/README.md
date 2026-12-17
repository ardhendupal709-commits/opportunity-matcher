# agents/ (owner: Arign)
Extraction agent (Groq). Run: `python agents/extract_poc.py <page_text_file> [source]`

Output: a JSON list, one dict per scheme. Keys, in this order:
title, category, organization, description, eligibility, deadline, deadline_note, link, source, rules

- deadline: "YYYY-MM-DD" or null. Never guessed: a rule without a year ("due 30 November every year") gives null.
- deadline_note: only when deadline is null and the page gives a yearly rule with no year; the exact words from the page, checked against the page text. Otherwise null.
- organization, description, link, source: often null (the page text does not give them).
- rules: object with only these keys, only when an eligibility quote states them, else {}
  - numbers: min_cgpa, max_income (rupees per year), max_age, max_experience
  - lists: years (numbers), genders ("female"/"male"), states (e.g. "Rajasthan", allowed states only)
  - text: skill (lowercase)
- Exclusions ("do not belong to Rajasthan...") and unclear text give {}.

Offline tests (no Groq tokens): `python agents/test_rules.py`, `python agents/test_deadline_note.py`
Real model runs are limited by the Groq daily token limit: run once or twice a day at most.
The agent sends `temperature=0` and `seed=0` to Groq, so the same page text gives the same answer more often (Groq treats the seed as best effort, not a guarantee).
If Groq's per-minute token limit (429, TPM) is hit, the agent waits the time Groq asks for and retries, 4 tries in total. For the daily limit (tokens per day) it stops at once. Offline tests for this: `python agents/test_rate_wait.py`, `python agents/test_seed.py`.