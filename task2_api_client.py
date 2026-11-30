import logging
import requests

DEFAULT_URL = "https://jsonplaceholder.typicode.com/posts"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

FALLBACK_DOCS = [
    {
        "doc_id": -1,
        "title": "Fallback Document 1: Offline Mode",
        "content": "API is currently unreachable. Using cached fallback document.",
        "word_count": 9,
    },
    {
        "doc_id": -2,
        "title": "Fallback Document 2: Service Notice",
        "content": "Please check network connectivity or retry the request later.",
        "word_count": 9,
    },
]


def fetch_posts(url: str = DEFAULT_URL, timeout: int = 10) -> list[dict]:
    """Fetch up to 5 posts from the API, returning 2 fallback docs on failure."""
    logger.info("Starting GET request to %s (timeout=%ss)", url, timeout)

    try:
        response = requests.get(url, timeout=timeout)
        # Raise HTTPError for 4xx/5xx responses so they are handled as failures
        response.raise_for_status()
        posts = response.json()

        cleaned_posts = []
        for post in posts[:5]:
            body = post["body"]
            cleaned_posts.append(
                {
                    "doc_id": post["id"],
                    "title": post["title"].strip(),
                    "content": body.replace("\n", " ").strip(),
                    "word_count": len(body.split()),
                }
            )

        logger.info("Successfully fetched and transformed %d posts", len(cleaned_posts))
        return cleaned_posts

    except requests.exceptions.Timeout:
        logger.warning("Request timed out after %s seconds. Returning fallback docs.", timeout)
    except requests.exceptions.ConnectionError:
        logger.warning("Connection error while reaching %s. Returning fallback docs.", url)
    except requests.exceptions.HTTPError as exc:
        logger.warning("HTTP error received (%s). Returning fallback docs.", exc)
    except requests.exceptions.RequestException as exc:
        logger.warning("Unexpected request failure (%s). Returning fallback docs.", exc)
    except ValueError:
        logger.warning("Failed to parse JSON response from %s. Returning fallback docs.", url)

    # Return copies so downstream code cannot accidentally mutate FALLBACK_DOCS
    return [dict(doc) for doc in FALLBACK_DOCS]


def main() -> None:
    """Fetch sample posts and print the transformed records."""
    docs = fetch_posts()
    for doc in docs:
        print(doc)


if __name__ == "__main__":
    main()
