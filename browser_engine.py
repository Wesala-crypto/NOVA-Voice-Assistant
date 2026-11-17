from playwright.sync_api import sync_playwright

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