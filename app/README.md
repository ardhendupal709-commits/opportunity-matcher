# app - owner: Aisha (Matching & Frontend)
## Matcher and Streamlit app

Files:
- `matcher.py`: `check_match(profile, opp)` compares one student profile with one opportunity.
- `supabase_loader.py`: reads all rows from the Supabase `opportunities` table (read-only).
- `streamlit_app.py`: the web screen. Pick a student profile and see every opportunity with its status.
- `demo_matches.py`, `demo_supabase.py`: command-line demos with made-up data and live data.

Run the app from the repo root:
```
streamlit run app/streamlit_app.py
```
Supabase credentials go in your local `.env`, as in `.env.example`. Never commit `.env`.

### The three statuses
- **NOT ELIGIBLE**: at least one rule clearly fails (or the deadline has passed).
- **CHECK MANUALLY**: nothing failed, but something is unclear: no rules, an unknown rule key, a missing deadline, or a student value that wasn't given.
- **ELIGIBLE**: every rule passed and nothing was unclear.

A failed rule always wins over an unclear one. The matcher never guesses. When it can't tell, it says CHECK MANUALLY.

### Student profile keys
The matcher reads these keys from a student profile: `year`, `cgpa`, `skills` (a list), `family_income`, `gender`, `state`, `age`, `experience_years`. A key that is missing gives CHECK MANUALLY for any rule that needs it.

### Deadlines
If `deadline` is empty, the result is CHECK MANUALLY, and the card shows `deadline_note` if the opportunity has one.

### Live data
The Streamlit app caches the Supabase rows for 60 seconds. Use the Refresh opportunities button to reload them.

### The `rules` format
`rules` is a JSON object in the `opportunities` table. It holds only the rules the eligibility text clearly states.

| Key | Type | Meaning |
|---|---|---|
| `min_cgpa` | number | CGPA must be at least this |
| `max_income` | number | family income must be at most this, in rupees per year |
| `max_age` | number | age must be at most this |
| `max_experience` | number | years of experience must be at most this |
| `years` | list of numbers | allowed study years |
| `genders` | list of text | allowed genders (`"female"`, `"male"`) |
| `states` | list of text | states where students can apply |
| `skill` | text | one required skill |

Rules for writing `rules`:
- Leave out any rule the text doesn't state. Never use `null` and never guess.
- If there are no clear rules, store `{}`.
- Matching ignores capitalisation.
- A key that isn't in the table makes the result CHECK MANUALLY.
- `deadline` must be `YYYY-MM-DD` or null.
- Example: `{"min_cgpa": 7.5, "max_income": 800000, "years": [2, 3]}`
