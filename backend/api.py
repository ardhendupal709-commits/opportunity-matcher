import os
import requests
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv("../.env")
SUPABASE_URL = os.getenv("SUPABASE_URL")
PUBLIC_KEY = os.getenv("SUPABASE_KEY")

app = FastAPI()

def _headers():
    return {"apikey": PUBLIC_KEY, "Authorization": f"Bearer {PUBLIC_KEY}"}

@app.get("/")
def home():
    return {"status": "ok"}

@app.get("/opportunities")
def list_opportunities():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/opportunities?select=*",
        headers=_headers(),
    )
    r.raise_for_status()
    return r.json()