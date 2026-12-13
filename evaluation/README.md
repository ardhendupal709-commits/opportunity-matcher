# evaluation - owner: Aisha (Evaluation)
## Matcher evaluation

`test_cases.py` holds test cases. Each has a student profile, an opportunity and the status we expect. `run_eval.py` runs them all through `check_match` and prints PASS or FAIL for each case plus an accuracy score.

Run from the repo root:
```
python -m evaluation.run_eval
```

To add a case, copy an existing entry in `test_cases.py`, change the values and set `expected` to `ELIGIBLE`, `NOT ELIGIBLE` or `CHECK MANUALLY`. Every new rule type or bug fix should get a case.
### Skills rule (agreed with the team)
- Student profile has no `skills` key: CHECK MANUALLY (unknown).
- Skills given but the required skill is missing (including an empty list `[]`): NOT ELIGIBLE.
- Opportunity has no skill rule: the skill check is skipped.
- Missing data must never become NOT ELIGIBLE.

The test cases "skills missing from profile" and "missing required skill" cover these.
All cases should pass before opening a PR.
