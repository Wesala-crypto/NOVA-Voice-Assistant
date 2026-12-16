"""
NOVA Browser Engine

Provides browser launching, Google searching
and webpage content retrieval.

Windows is the current development adapter.
Android support remains part of NOVA's future architecture.
"""

import os
import subprocess
import shutil

from urllib.parse import quote_plus
from playwright.sync_api import sync_playwright


# ==========================================
# 1. BROWSER LOCATIONS
# ==========================================

CHROME_PATH = (
    "C:/Program Files/Google/Chrome/Application/chrome.exe"
)

BRAVE_PATH = (
    "C:/Users/u/AppData/Local/BraveSoftware/"
    "Brave-Browser/Application/brave.exe"
)

BROWSER_PRIORITY = [
    ("Chrome", None),
    ("Brave", BRAVE_PATH)
]


# ==========================================
# 2. OPEN A BROWSER FOR GOOGLE SEARCH
# ==========================================

def open_google_search(query):
    """Open a visible browser and search Google."""

    query = query.strip()

    if not query:
        return {
            "success": False,
            "message": "Please provide something to search for."
        }

    search_url = (
        "https://www.google.com/search?q="
        + quote_plus(query)
    )

    # Find available browsers
    browsers = [
        ("Chrome", CHROME_PATH),
        ("Chrome", shutil.which("chrome")),
        ("Brave", BRAVE_PATH),
        ("Brave", shutil.which("brave"))
    ]

    for browser_name, executable in browsers:

        if not executable:
            continue

        if not os.path.isfile(executable):
            continue

        try:
            subprocess.Popen([
                executable,
                search_url
            ])

            print(f"NOVA opened Google in {browser_name}.")

            return {
                "success": True,
                "browser": browser_name,
                "url": search_url,
                "message": f"Searching Google for {query}."
            }

        except OSError as error:
            print(f"{browser_name} launch failed: {error}")

    return {
        "success": False,
        "message": "NOVA could not find Chrome or Brave."
    }


# ==========================================
# 3. LAUNCH PLAYWRIGHT BROWSER
# ==========================================

def launch_browser():

    playwright = sync_playwright().start()

    for browser_name, executable_path in BROWSER_PRIORITY:

        try:

            if executable_path:

                browser = playwright.chromium.launch(
                    executable_path=executable_path,
                    headless=True
                )

            else:

                browser = playwright.chromium.launch(
                    channel="chrome",
                    headless=True
                )

            print(f"NOVA connected to {browser_name}.")

            return playwright, browser, browser_name

        except Exception as error:

            print(f"{browser_name} failed: {error}")

    playwright.stop()

    print("NOVA could not launch either browser.")

    return None, None, None


# ==========================================
# 4. FETCH WEBPAGE CONTENT
# ==========================================

def fetch_page(url):

    playwright, browser, browser_name = launch_browser()

    if not browser:
        return None

    try:

        page = browser.new_page()

        page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=30000
        )

        title = page.title()

        content = page.locator("body").inner_text()

        return {
            "browser": browser_name,
            "title": title,
            "url": page.url,
            "content": content[:10000]
        }

    except Exception as error:

        print(f"NOVA encountered a browsing error: {error}")

        return None

    finally:

        browser.close()
        playwright.stop()
