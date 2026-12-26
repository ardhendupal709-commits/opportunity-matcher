import os
from datetime import date, datetime, timedelta, timezone
import requests
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv("../.env")
SUPABASE_URL = os.getenv("SUPABASE_URL")
PUBLIC_KEY = os.getenv("SUPABASE_KEY")
IST = timezone(timedelta(hours=5, minutes=30))

app = FastAPI()

def _headers():
    return {"apikey": PUBLIC_KEY, "Authorization": f"Bearer {PUBLIC_KEY}"}

def is_open(row):
    deadline = row.get("deadline")
    if not deadline:
        return True
    today = datetime.now(IST).date()
    return date.fromisoformat(deadline) >= today

@app.get("/")
def home():
    return {"status": "ok"}

@app.get("/opportunities")
def list_opportunities():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/opportunities?select=*",
        headers=_headers(),
        timeout=30,
    )
    r.raise_for_status()
    return [row for row in r.json() if is_open(row)]