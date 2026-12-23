import logging

import pytest

from uploader import bulk_upload
from uploader.base import AIKnowledgeBase


class FakeStore(AIKnowledgeBase):
    def __init__(self, added=(), updated=(), skipped=(), broken=()):
        super().__init__(chunk_size=800, overlap=400)
        self.delta = (list(added), list(updated), list(skipped))
        self.broken = broken
        self.calls = []

    def list_uploaded_files(self):
        return {}

    def detect_delta(self, articles):
        return self.delta

    def upload_file(self, article):
        if article["slug"] in self.broken:
            raise RuntimeError("upload refused")
        self.calls.append(("upload", article["slug"]))

    def delete_file(self, file_id):
        self.calls.append(("delete", file_id))


def article(slug, **extra):
    return {"slug": slug, "content": "one two", **extra}


def test_uploads_new_articles_replaces_updated_ones_and_leaves_the_rest(caplog):
    caplog.set_level(logging.INFO)
    store = FakeStore(added=[article("new")], updated=[article("edited", file_id="file_2")],
                      skipped=[article("same")])

    bulk_upload.upload_articles(store, [])

    assert store.calls == [("upload", "new"), ("delete", "file_2"), ("upload", "edited")]
    assert "[Upload] added=1 updated=1 skipped=1" in caplog.messages
    assert "[Upload] Total articles uploaded: 2 | Failed: 0" in caplog.messages


def test_one_failed_upload_does_not_stop_the_others(caplog):
    caplog.set_level(logging.INFO)
    store = FakeStore(added=[article("broken"), article("fine")], broken=["broken"])

    bulk_upload.upload_articles(store, [])

    assert store.calls == [("upload", "fine")]
    assert "[Upload] Failed 'broken': upload refused" in caplog.messages
    assert "[Upload] Total articles uploaded: 1 | Failed: 1" in caplog.messages


@pytest.mark.parametrize("tokens, chunks", [
    (0, 1), (1, 1), (800, 1), (801, 2), (1200, 2), (1201, 3), (1600, 3),
])
def test_estimates_chunks_of_800_tokens_overlapping_by_400(monkeypatch, tokens, chunks):
    monkeypatch.setattr(bulk_upload._encoder.__class__, "encode", lambda self, text: [0] * tokens)

    assert bulk_upload.estimated_chunk_count(FakeStore(), "text") == chunks
