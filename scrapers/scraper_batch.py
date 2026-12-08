import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from scraper_v3 import clean_text, extract_links, fetch_page

SCRAPERS_DIR = Path(__file__).parent
DEFAULT_URLS = SCRAPERS_DIR / "urls.txt"
OUTPUT_DIR = SCRAPERS_DIR / "output"


def read_urls(path):
    """Read one web address per line, ignoring empty lines and # comments."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as err:
        sys.exit(f"Error: could not read {path} ({err}).")
    urls = [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]
    if not urls:
        sys.exit(f"Error: no web addresses found in {path}.")
    return urls


def make_name(index, url):
    """Turn a web address into a safe file name like 01_scholarships_gov_in."""
    parsed = urlparse(url)
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", f"{parsed.netloc}{parsed.path}").strip("_").lower()
    return f"{index:02d}_{slug[:60]}"


def main():
    urls_file = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_URLS
    urls = read_urls(urls_file)
    OUTPUT_DIR.mkdir(exist_ok=True)

    done = 0
    failed = []
    for index, url in enumerate(urls, start=1):
        print(f"[{index}/{len(urls)}] {url}")
        try:
            html, final_url = fetch_page(url)
            text = clean_text(html)
            if not text:
                raise SystemExit("the page has no readable text (it may need JavaScript)")
            links = extract_links(html, final_url)
            name = make_name(index, url)
            (OUTPUT_DIR / f"{name}.txt").write_text(text, encoding="utf-8")
            (OUTPUT_DIR / f"{name}.json").write_text(
                json.dumps(links, indent=2, ensure_ascii=False), encoding="utf-8"
            )
            print(f"    saved {len(text)} characters and {len(links)} links as {name}")
            done += 1
        except SystemExit as err:  # fetch_page stops with a friendly message; keep going
            print(f"    skipped: {err.code}")
            failed.append(url)
        except OSError as err:
            print(f"    skipped: could not save the files ({err})")
            failed.append(url)

    print(f"\nDone: {done} saved, {len(failed)} skipped.")
    for url in failed:
        print(f"  skipped: {url}")


if __name__ == "__main__":
    main()