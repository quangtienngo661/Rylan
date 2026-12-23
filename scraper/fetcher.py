import os

import requests

DEFAULT_BASE_URL = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json"
ARTICLE_COUNT = 30
# "How to Use YouTube with OptiSigns" is far down the list but answers the sample question.
PINNED_ARTICLE_IDS = [360051014713]


def get_articles(count: int = ARTICLE_COUNT) -> list:
    base_url = os.getenv("BASE_URL") or DEFAULT_BASE_URL
    articles = _get_json(f"{base_url}?per_page={count}")["articles"]

    fetched_ids = {article["id"] for article in articles}
    for article_id in PINNED_ARTICLE_IDS:
        if article_id not in fetched_ids:
            url = f"{base_url.removesuffix('.json')}/{article_id}.json"
            articles.append(_get_json(url)["article"])

    return articles


def _get_json(url: str) -> dict:
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()
