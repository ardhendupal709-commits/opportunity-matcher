import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()


def load_opportunities():
    """Read all rows from the Supabase 'opportunities' table (read-only)."""
    url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    key = os.getenv("SUPABASE_KEY", "").strip()
    if not url or not key:
        raise RuntimeError("SUPABASE_URL or SUPABASE_KEY is missing in .env")

    headers = {"apikey": key}
    # Older-style keys are JWTs (start with "eyJ") and also go in Authorization
    if key.startswith("eyJ"):
        headers["Authorization"] = f"Bearer {key}"

    response = requests.get(
        f"{url}/rest/v1/opportunities",
        headers=headers,
        params={"select": "*"},
        timeout=15,
    )
    if response.status_code != 200:
        raise RuntimeError(
            f"Supabase returned {response.status_code}: {response.text[:200]}"
        )
    return response.json()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    rows = load_opportunities()
    print(f"Loaded {len(rows)} opportunities")
    for row in rows:
        print("-", row.get("id"), row.get("title"), "|", row.get("deadline"))
