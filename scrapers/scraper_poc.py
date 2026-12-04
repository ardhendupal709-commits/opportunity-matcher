import requests
from bs4 import BeautifulSoup
from pathlib import Path

# The public page we want to download
URL = "https://scholarships.gov.in/"

# The file where the page text will be saved (next to this script)
OUTPUT_FILE = Path(__file__).parent / "page_text.txt"


def main():
    # 1. Visit the page (like a browser would)
    headers = {"User-Agent": "Mozilla/5.0 (student project scraper)"}
    response = requests.get(URL, headers=headers, timeout=15)
    response.raise_for_status()  # stops with an error if the page failed to load

    # 2. Read the HTML and keep only the visible text
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()  # remove code parts that are not real text
    text = soup.get_text(separator="\n", strip=True)

    # 3. Save the text to a file
    OUTPUT_FILE.write_text(text, encoding="utf-8")
    print(f"Saved {len(text)} characters to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()