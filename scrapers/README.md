# scrapers - owner: Ardhendu (Data Acquisition)
## Playwright scraper
1. pip install playwright
2. playwright install chromium
3. Put one URL per line in scrapers/urls.txt
4. python scrapers/scraper_playwright.py
Output goes to scrapers/output/playwright/ (git-ignored): one .txt and one .json (links) per page.