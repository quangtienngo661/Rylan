import pytest
import requests

from scraper import fetcher


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code

    def json(self):
        return self.payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


API = "https://support.optisigns.com/api/v2/help_center/en-us/articles"
YOUTUBE = {"id": 360051014713}


@pytest.fixture(autouse=True)
def default_base_url(monkeypatch):
    monkeypatch.delenv("BASE_URL", raising=False)


def serve(monkeypatch, pages):
    monkeypatch.setattr(fetcher.requests, "get", lambda url, **kwargs: pages[url])


def test_fetches_30_articles_plus_the_pinned_youtube_guide(monkeypatch):
    serve(monkeypatch, {
        f"{API}.json?per_page=30": FakeResponse({"articles": [{"id": 1}, {"id": 2}]}),
        f"{API}/360051014713.json": FakeResponse({"article": YOUTUBE}),
    })

    assert fetcher.get_articles() == [{"id": 1}, {"id": 2}, YOUTUBE]


def test_does_not_duplicate_a_pinned_article_already_in_the_list(monkeypatch):
    serve(monkeypatch, {f"{API}.json?per_page=30": FakeResponse({"articles": [YOUTUBE, {"id": 1}]})})

    assert fetcher.get_articles() == [YOUTUBE, {"id": 1}]


@pytest.mark.parametrize("list_status, article_status", [(500, 200), (200, 500)])
def test_failed_request_stops_the_run(monkeypatch, list_status, article_status):
    serve(monkeypatch, {
        f"{API}.json?per_page=30": FakeResponse({"articles": [{"id": 1}]}, list_status),
        f"{API}/360051014713.json": FakeResponse({"article": YOUTUBE}, article_status),
    })

    with pytest.raises(requests.HTTPError, match="HTTP 500"):
        fetcher.get_articles()
