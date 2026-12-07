import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup

# Default file where the cleaned text is saved (next to this script)
DEFAULT_OUTPUT = Path(__file__).parent / "output_text.txt"


def fetch_page(url):
    """Download the page and return its HTML, or stop with a friendly message."""
    headers = {"User-Agent": "Mozilla/5.0 (student project scraper)"}
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except (
        requests.exceptions.MissingSchema,
        requests.exceptions.InvalidSchema,
        requests.exceptions.InvalidURL,
    ):
        sys.exit(f"Error: '{url}' is not a valid web address. It must start with http:// or https://")
    except requests.exceptions.Timeout:
        sys.exit("Error: the website took too long to answer. Please try again later.")
    except requests.exceptions.ConnectionError:
        sys.exit("Error: could not connect. Check your internet, or check that the web address is spelled correctly.")
    except requests.exceptions.HTTPError as err:
        code = err.response.status_code
        if code == 404:
            sys.exit("Error: page not found (404). Check the web address.")
        sys.exit(f"Error: the website returned an error (status code {code}).")
    except requests.exceptions.RequestException as err:
        sys.exit(f"Error: something went wrong while downloading the page ({err}).")
    return response.text


def clean_text(html):
    """Keep only the readable text: no scripts, no styles, no empty lines."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()  # remove code parts that are not real text
    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def main():
    if len(sys.argv) < 2:
        sys.exit(
            "Usage: python scrapers/scraper_v2.py <url> [output_file]\n"
            "Example: python scrapers/scraper_v2.py https://scholarships.gov.in/"
        )
    url = sys.argv[1].strip()
    output_file = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUTPUT

    html = fetch_page(url)
    text = clean_text(html)
    if not text:
        sys.exit("Error: the page has no readable text (it may load its content with JavaScript).")

    try:
        output_file.write_text(text, encoding="utf-8")
    except OSError as err:
        sys.exit(f"Error: could not save the file ({err}).")
    print(f"Saved {len(text)} characters to {output_file}")


if __name__ == "__main__":
    main()