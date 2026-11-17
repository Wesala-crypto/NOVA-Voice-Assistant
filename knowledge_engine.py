from browser_engine import fetch_page
from urllib.parse import quote_plus


SEARCH_ENGINES = {
    "google": "https://www.google.com/search?q=",
    "brave": "https://search.brave.com/search?q="
}

DEFAULT_SEARCH_ENGINE = "google"
BACKUP_SEARCH_ENGINE = "brave"

def search_web(query):
    query = query.strip()

    if not query:
        return None

    search_url = (
        SEARCH_ENGINES[DEFAULT_SEARCH_ENGINE]
        + quote_plus(query)
    )

    results = fetch_page(search_url)

    if not results:
        print("Google Search failed. Trying Brave Search...")

        search_url = (
            SEARCH_ENGINES[BACKUP_SEARCH_ENGINE]
            + quote_plus(query)
        )

        results = fetch_page(search_url)

    return results