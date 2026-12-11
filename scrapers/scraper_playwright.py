import json
import sys
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

from scraper_batch import DEFAULT_URLS, OUTPUT_DIR, make_name, read_urls
from scraper_v3 import clean_text, extract_links

# Results go in their own folder, so the plain-scraper results stay untouched
JS_OUTPUT_DIR = OUTPUT_DIR / "playwright"

# A page with fewer characters than this probably did not load properly
MIN_CHARS = 2000


def fetch_rendered(page, url, extra_wait=2000):
    """Open the page in a real browser and return (html, final_url) after it loads."""
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except PlaywrightTimeout:
        pass  # some sites never go quiet; use whatever has loaded so far
    page.wait_for_timeout(extra_wait)  # extra wait for late-loading content
    return page.content(), page.url


def main():
    urls_file = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_URLS
    urls = read_urls(urls_file)
    JS_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    done = 0
    failed = []
    short = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(user_agent="Mozilla/5.0 (student project scraper)")
        for index, url in enumerate(urls, start=1):
            print(f"[{index}/{len(urls)}] {url}")
            try:
                html, final_url = fetch_rendered(page, url)
                text = clean_text(html)
                if 0 < len(text) < MIN_CHARS:
                    print(f"    only {len(text)} characters, trying once more with a longer wait...")
                    html, final_url = fetch_rendered(page, url, extra_wait=8000)
                    text = clean_text(html)
                if not text:
                    raise ValueError("the page has no readable text")
                links = extract_links(html, final_url)
                name = make_name(index, url)
                (JS_OUTPUT_DIR / f"{name}.txt").write_text(text, encoding="utf-8")
                (JS_OUTPUT_DIR / f"{name}.json").write_text(
                    json.dumps(links, indent=2, ensure_ascii=False), encoding="utf-8"
                )
                print(f"    saved {len(text)} characters and {len(links)} links as {name}")
                if len(text) < MIN_CHARS:
                    print("    WARNING: very short text, the page may not have loaded properly")
                    short.append(url)
                done += 1
            except (PlaywrightError, ValueError, OSError) as err:
                print(f"    skipped: {str(err).splitlines()[0]}")
                failed.append(url)
        browser.close()

    print(f"\nDone: {done} saved, {len(failed)} skipped.")
    for url in failed:
        print(f"  skipped: {url}")
    if short:
        print(f"\nCheck these {len(short)} short page(s) by hand:")
        for url in short:
            print(f"  short: {url}")


if __name__ == "__main__":
    main()