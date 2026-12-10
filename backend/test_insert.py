import os
import requests
from dotenv import load_dotenv

# Read secrets from your local .env file
load_dotenv()
url = os.getenv("SUPABASE_URL")
public_key = os.getenv("SUPABASE_KEY")
secret_key = os.getenv("SUPABASE_SECRET_KEY")

if not url or not public_key or not secret_key:
    raise SystemExit("Missing SUPABASE_URL, SUPABASE_KEY or SUPABASE_SECRET_KEY in your .env file")

endpoint = url.rstrip("/") + "/rest/v1/opportunities"


def make_headers(key):
    headers = {"apikey": key, "Content-Type": "application/json"}
    # Old-style keys are JWTs (start with "eyJ") and also go in Authorization
    if key.startswith("eyJ"):
        headers["Authorization"] = "Bearer " + key
    return headers


# One fake test opportunity
row = {
    "title": "Test Scholarship",
    "category": "scholarship",
    "organization": "Test Org",
    "eligibility": "Final-year students",
    "deadline": "2027-06-30",
    "link": "https://example.com/test-scholarship",
    "source": "manual test",
}

# WRITE with the secret key (if the same link exists, update it)
write_headers = {**make_headers(secret_key), "Prefer": "resolution=merge-duplicates"}
r = requests.post(endpoint + "?on_conflict=link,title", headers=write_headers, json=row)
print("Write status (secret key):", r.status_code)
if r.status_code >= 400:
    print("Error from Supabase:", r.text)
    raise SystemExit(1)

# READ with the public key (this is what the app will use)
r = requests.get(endpoint + "?select=id,title,deadline", headers=make_headers(public_key))
print("Read status (public key):", r.status_code)
print("Rows in table:", r.json())

# Check that the public key still cannot write
r = requests.post(endpoint, headers=make_headers(public_key), json=row)
print("Public key write status (should be 401 or 403):", r.status_code)