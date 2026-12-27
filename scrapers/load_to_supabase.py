"""Load scraped pages into Supabase.

For each page listed in scrapers/urls.txt this script:
  1. reads the scraped text   (scrapers/output/playwright/NN_*.txt)
  2. asks Arign's agent to pull out the schemes
  3. fills in link (the page URL) and source (the site name)
  4. saves the rows with Arijit's helper, but only when you pass --save

Usage (run from the project folder):
  python scrapers/load_to_supabase.py              # all pages, dry run (nothing saved)
  python scrapers/load_to_supabase.py 1            # only page 1, dry run
  python scrapers/load_to_supabase.py 1 2 --save   # pages 1 and 2, really save
"""
import re
import sys
import time
import unicodedata 
from datetime import date  
from pathlib import Path
from urllib.parse import urlparse

WAIT_BETWEEN_PAGES = 60  # seconds, keeps us under Groq's per-minute limit


def normalize_title(title):
    """Make the same scheme title come out the same every run."""
    if not title:
        return title
    t = unicodedata.normalize("NFKC", title)
    t = t.replace("\u2018", "'").replace("\u2019", "'")
    t = t.replace("\u201c", '"').replace("\u201d", '"')
    for d in ("\u2013", "\u2014", "\u2212"):
        t = t.replace(d, "-")
    t = t.replace("\u25a1", "").replace("\ufffd", "")
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s*\([A-Z]{2,10}\)$", "", t).strip()
    return t

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))             # lets us import backend.insert_opportunities
sys.path.insert(0, str(ROOT / "agents"))  # lets us import extract_poc

from groq import RateLimitError  # noqa: E402
import extract_poc  # noqa: E402  (Arign's agent)
from backend.insert_opportunities import save_opportunities  # noqa: E402

URLS_FILE = ROOT / "scrapers" / "urls.txt"
TEXT_DIR = ROOT / "scrapers" / "output" / "playwright"
WAIT_BETWEEN_PAGES = 60  # seconds, keeps us under Groq's per-minute limit


def read_urls():
    """The web addresses in urls.txt, in order (blank lines and # lines are ignored)."""
    urls = []
    for line in URLS_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            urls.append(line)
    return urls


def site_name(url):
    """https://www.buddy4study.com/scholarships -> buddy4study.com"""
    return urlparse(url).netloc.replace("www.", "")


def make_link(page_url, title):
    """Page URL + #title-words, so a scheme gets the same link on every run."""
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return f"{page_url}#{slug}"

def clean_buddy4study(text):
    """Buddy4Study pages: drop the site menu (top) and the "Featured Scholarships" sidebar (bottom),
    and put each scheme's name on the same line as its deadline."""
    lines = text.split("\n")
    for i, line in enumerate(lines[:100]):
        if line.strip() == "SSP Postmetric":
            lines = lines[:1] + lines[i + 1:]   # keep line 1 (page title), drop the menu
            break
    else:
        print("   Note: menu end 'SSP Postmetric' not found, menu kept")
    for i, line in enumerate(lines):
        if line.strip() == "Featured Scholarships":
            lines = lines[:i]                   # drop the sidebar and everything after it
            break
    text = "\n".join(lines)
    # the date is on the line after "Deadline Date:"; join them so the agent's quote matches
    text = re.sub(r"Deadline Date:\s*\n\s*", "Deadline Date: ", text)
    text = re.sub(r"Deadline:\s*\n\s*", "Deadline: ", text)   # <-- ADD THIS LINE
    # a scheme block is: name / Eligibility / Deadline Date: ...  Put the name in front of the deadline
    lines = text.split("\n")
    for i in range(2, len(lines)):
        if lines[i].strip().startswith("Deadline Date:") and lines[i - 1].strip() == "Eligibility":
            lines[i] = lines[i - 2].strip() + " | " + lines[i].strip()
    return "\n".join(lines)


def extract(text, source):
    """Run the agent. If Groq's per-minute limit is hit, wait and try again."""
    if "buddy4study" in str(source).lower():
        text = clean_buddy4study(text)
    
    for attempt in range(1, 5):
        try:
            return extract_poc.extract_opportunities(text, source)
        except RateLimitError:
            print(f"   Groq per-minute limit hit, waiting 65 seconds (try {attempt} of 4)...")
            time.sleep(65)
    return None


def main():
    args = sys.argv[1:]
    save = "--save" in args
    numbers = [int(a) for a in args if a.isdigit()]

    urls = read_urls()
    if not numbers:
        numbers = list(range(1, len(urls) + 1))

    done = 0
    total_rows = 0
    for n in numbers:
        if n < 1 or n > len(urls):
            print(f"\n[{n}] not in urls.txt, skipping")
            continue
        page_url = urls[n - 1]
        files = list(TEXT_DIR.glob(f"{n:02d}_*.txt"))
        print(f"\n[{n}] {page_url}")
        if not files:
            print("   No scraped text file found for this page, skipping")
            continue

        if done > 0:
            print(f"   (waiting {WAIT_BETWEEN_PAGES} seconds for Groq's per-minute limit)")
            time.sleep(WAIT_BETWEEN_PAGES)
        done += 1

        text = files[0].read_text(encoding="utf-8")
        try:
            rows = extract(text, site_name(page_url))
        except Exception as error:  # keep going with the other pages
            print(f"   Agent failed: {error}")
            continue
        if rows is None:
            print("   Still rate limited after 4 tries, skipping this page")
            continue
        if not rows:
            print("   No schemes found on this page")
            continue
        today = date.today().isoformat()
        kept = []
        for row in rows:
            row["source"] = site_name(page_url)
            row["title"] = normalize_title(row.get("title") or "")
            deadline = row.get("deadline")

            if len(rows) > 1 and not deadline and not row.get("deadline_note"):
                print(f"   Skipped (no deadline): {row['title'][:70]}")
                continue
            if deadline and str(deadline) < today:
                print(f"   Skipped (closed {deadline}): {row['title'][:70]}")
                continue

            if not row.get("link"):
                row["link"] = make_link(page_url, row["title"])
            kept.append(row)

        rows = kept
        if not rows:
            print("   Nothing left to save on this page")
            continue
        links = [row["link"] for row in rows]
        if len(set(links)) != len(links):
            print("   WARNING: two schemes got the same link, one would overwrite the other")

        for row in rows:
            print(f"   - {(row.get('title') or '')[:70]} | deadline: {row.get('deadline')}")
        total_rows += len(rows)

        if save:
            save_opportunities(rows)

    print(f"\nTotal: {total_rows} scheme(s) found.")
    if not save:
        print("Dry run: nothing was saved. Add --save to save to Supabase.")


if __name__ == "__main__":
    main()
