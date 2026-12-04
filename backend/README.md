# backend - owner: Arijit (Cloud & Backend)
## Database: Supabase

Table: `opportunities`

| Column | Type | Meaning |
|---|---|---|
| id | bigint | Auto-generated row number (primary key) |
| title | text | Name of the opportunity (required) |
| category | text | scholarship, scheme, internship or job |
| organization | text | Who offers it |
| description | text | Short details |
| eligibility | text | Who can apply |
| deadline | date | Last date to apply |
| link | text | Page URL (unique, so no duplicates) |
| source | text | Website it was scraped from |
| created_at | timestamptz | Time the row was added (automatic) |

Keys: `SUPABASE_URL` and `SUPABASE_KEY` live only in each person's local `.env` and are never committed.