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


## Keys and permissions

- `SUPABASE_KEY` is the public (anon) key. It can only **read** `opportunities`. Use it in the app (`app/`).
- `SUPABASE_SECRET_KEY` is the secret key. It can **write** to `opportunities`. Use it only in backend and scraper code, and keep it only in your own local `.env`. Never commit it, paste it in chat, or use it in the app.
- Check the connection with `python backend/test_insert.py`. Expected results: write 200 or 201, public read 200, public write 401 or 403.
- If the `supabase` Python library is blocked by Windows ("Application Control policy"), use the REST approach in `backend/test_insert.py` with the `requests` library.
## API

Live: https://opportunity-matcher-fe11.onrender.com

- `GET /` returns `{"status": "ok"}`
- `GET /opportunities` returns opportunities that haven't expired (Indian time), including those with no deadline

The free server sleeps when idle, so the first request can be slow.

## API

Live: https://opportunity-matcher-fe11.onrender.com

- `GET /` returns `{"status": "ok"}`
- `GET /opportunities` returns opportunities that haven't expired (Indian time), including those with no deadline

The free server sleeps when idle, so the first request can be slow.
