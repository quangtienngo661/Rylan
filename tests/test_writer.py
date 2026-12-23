import hashlib

from scraper.writer import generate_data

ARTICLE = {
    "id": 42,
    "html_url": "https://support.optisigns.com/hc/en-us/articles/42-Add-a-Screen",
    "title": "Add a Screen & Pair It",
    "body": "<h2>Pair</h2><p>Enter the code.</p>",
    "updated_at": "2026-12-01T00:00:00Z",
}
BODY = "## Pair\n\nEnter the code.\n"
BODY_HASH = hashlib.sha256(BODY.encode()).hexdigest()


def test_saves_each_article_as_slug_md_with_its_url_in_the_header(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    [article] = generate_data([ARTICLE])

    assert article["slug"] == "add-a-screen-pair-it"
    assert article["content"] == (
        "---\n"
        "Article URL: https://support.optisigns.com/hc/en-us/articles/42-Add-a-Screen\n"
        "ID: 42\n"
        'title: "Add a Screen & Pair It"\n'
        "Updated Date: 2026-12-01T00:00:00Z\n"
        f"Hash: {BODY_HASH}\n"
        "---\n\n"
        f"{BODY}"
    )
    saved = tmp_path / "data" / "markdown_files" / "add-a-screen-pair-it.md"
    assert saved.read_text(encoding="utf-8") == article["content"]


def test_hash_ignores_a_new_updated_at_when_the_text_is_the_same(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    [article] = generate_data([{**ARTICLE, "updated_at": "2027-01-01T00:00:00Z"}])

    assert article["hash"] == BODY_HASH
