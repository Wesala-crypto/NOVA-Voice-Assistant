
import os
import json
import urllib.request
import urllib.error

from pathlib import Path
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv


# Load environment variables from NOVA's project directory.
PROJECT_DIR = Path(__file__).resolve().parent
load_dotenv(PROJECT_DIR / ".env")

EXA_API_KEY = os.getenv("EXA_API_KEY")

EXA_SEARCH_URL = "https://api.exa.ai/search"


def search_web(query, num_results=5, category=None):
    query = query.strip()

    if not query:
        return None

    if not EXA_API_KEY:
        return {
            "success": False,
            "error": "Exa API key is missing.",
            "results": []
        }

    payload = {
        "query": query,
        "type": "auto",
        "numResults": num_results,
        "contents": {
            "text": {
                "maxCharacters": 3000
            }
        }
    }

    if category:
        payload["category"] = category

    if category == "news":

        today = datetime.now(timezone.utc).date()
        seven_days_ago = today - timedelta(days=7)

        payload["startPublishedDate"] = (
            seven_days_ago.isoformat()
        )

        payload["endPublishedDate"] = (
            today.isoformat()
        )

    request = urllib.request.Request(
        EXA_SEARCH_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "x-api-key": EXA_API_KEY,
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:

        with urllib.request.urlopen(
            request,
            timeout=30
        ) as response:

            data = json.loads(
                response.read().decode("utf-8")
            )

        retrieved_at = datetime.now(
            timezone.utc
        ).isoformat()

        results = []

        for item in data.get("results", []):

            results.append({
                "title": item.get("title"),
                "url": item.get("url"),
                "author": item.get("author"),
                "published_date": item.get("publishedDate"),
                "text": item.get("text", ""),
                "retrieved_at": retrieved_at
            })

        return {
            "success": True,
            "provider": "Exa",
            "query": query,
            "retrieved_at": retrieved_at,
            "results": results
        }

    except urllib.error.HTTPError as error:

        return {
            "success": False,
            "error": f"Exa API returned HTTP {error.code}.",
            "results": []
        }

    except urllib.error.URLError:

        return {
            "success": False,
            "error": "NOVA could not connect to Exa.",
            "results": []
        }

    except (json.JSONDecodeError, ValueError):

        return {
            "success": False,
            "error": "NOVA received an invalid response from Exa.",
            "results": []
        }


# Run this test only when this file is executed directly.
if __name__ == "__main__":

    response = search_web(
        "latest technology news",
        category="news"
    )

    print(json.dumps(
        response,
        indent=4,
        ensure_ascii=False
    ))
