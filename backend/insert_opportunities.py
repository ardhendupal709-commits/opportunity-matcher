import os
from datetime import date, datetime

import requests
from dotenv import load_dotenv

load_dotenv()
URL = os.getenv("SUPABASE_URL")
SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

# Columns that exist in the opportunities table.
# If the agent sends another field, add its column to Supabase and to this set.
ALLOWED_COLUMNS = {
    "title", "category", "organization", "description", "eligibility", "deadline",
    "deadline_note", "link", "source", "rules",
}


def _headers():
    headers = {
        "apikey": SECRET_KEY,
        "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates",
    }
    if SECRET_KEY.startswith("eyJ"):
        headers["Authorization"] = "Bearer " + SECRET_KEY
    return headers


def _clean(row):
    """Keep known columns, turn empty text into None, check the deadline date."""
    cleaned, dropped = {}, []
    for key, value in row.items():
        if key not in ALLOWED_COLUMNS:
            dropped.append(key)
            continue
        if isinstance(value, str) and value.strip() == "":
            value = None
        cleaned[key] = value

    deadline = cleaned.get("deadline")
    if deadline is not None:
        try:
            datetime.strptime(str(deadline), "%Y-%m-%d")
        except ValueError:
            print(f"Warning: '{deadline}' is not YYYY-MM-DD, saving deadline as empty "
                  f"for '{cleaned.get('title')}'")
            cleaned["deadline"] = None
    return cleaned, dropped


def _skip_reason(cleaned):
    """Return why a row should not be saved, or None if it is fine."""
    deadline = cleaned.get("deadline")
    note = cleaned.get("deadline_note")
    if not deadline and not note:
        return "no deadline (looks like an umbrella row)"
    if deadline and str(deadline) < date.today().isoformat():
        return f"already closed on {deadline}"
    return None


def save_opportunities(rows):
    """Save a list of scheme dicts. Same link = update, new link = insert."""
    if not URL or not SECRET_KEY:
        raise SystemExit("Missing SUPABASE_URL or SUPABASE_SECRET_KEY in your .env file")
    endpoint = URL.rstrip("/") + "/rest/v1/opportunities"

    # Supabase needs every row in one request to have the same keys,
    # so rows are grouped by which keys they have.
    groups, skipped = {}, 0
    for row in rows:
        cleaned, dropped = _clean(row)
        if dropped:
            print("Ignored unknown fields:", ", ".join(dropped))
        if not cleaned.get("title") or not cleaned.get("link"):
            print("Skipped (needs a title and a link):", cleaned.get("title") or row)
            skipped += 1
            continue
        reason = _skip_reason(cleaned)
        if reason:
            print(f"Skipped ({reason}): {cleaned.get('title')}")
            skipped += 1
            continue
        group = groups.setdefault(tuple(sorted(cleaned)), {})
        group[(cleaned["link"], cleaned["title"])] = cleaned  # same link twice in one batch: keep the last

    saved = 0
    for group in groups.values():
        batch = list(group.values())
        r = requests.post(endpoint + "?on_conflict=link,title", headers=_headers(), json=batch)
        if r.status_code >= 400:
            print("Error from Supabase:", r.status_code, r.text)
            continue
        saved += len(batch)

    print(f"Saved {saved} row(s), skipped {skipped}.")
    return saved


if __name__ == "__main__":
    # Demo: a scheme with no full date, only a recurring rule
    save_opportunities([{
        "title": "Helper Test Scheme",
        "category": "scholarship",
        "organization": "Test Org",
        "eligibility": "Any student",
        "deadline": "",
        "deadline_note": "Due 30 November every year",
        "link": "https://example.com/helper-test",
        "source": "helper demo",
    }])