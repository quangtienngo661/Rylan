from types import SimpleNamespace

import pytest

from uploader.openai_store import OpenAIVectorStore


class FakeClient:
    """Records calls in order, and serves the vector store files it is given."""

    def __init__(self, stored=()):
        self.calls = []
        self.files = SimpleNamespace(
            create=lambda **kwargs: self._record("files.create", kwargs, SimpleNamespace(id="file_new")),
            delete=lambda file_id: self._record("files.delete", file_id),
        )
        self.vector_stores = SimpleNamespace(files=SimpleNamespace(
            list=lambda vector_store_id: iter(stored),
            create=lambda **kwargs: self._record("vector_stores.files.create", kwargs),
            delete=lambda **kwargs: self._record("vector_stores.files.delete", kwargs),
        ))

    def _record(self, name, arguments, result=None):
        self.calls.append((name, arguments))
        return result


def stored_file(file_id, slug, hash):
    return SimpleNamespace(id=file_id, attributes={"slug": slug, "hash": hash})


@pytest.fixture
def make_store():
    def make(stored=()):
        store = OpenAIVectorStore(api_key="test", vector_store_id="vs_1", chunk_size=800, overlap=400)
        store.client = FakeClient(stored)
        return store
    return make


def test_sorts_articles_into_added_updated_and_skipped(make_store):
    store = make_store([stored_file("file_1", "same", "h1"), stored_file("file_2", "edited", "old")])
    same, edited, new = ({"slug": "same", "hash": "h1"}, {"slug": "edited", "hash": "new"},
                         {"slug": "brand-new", "hash": "h3"})

    added, updated, skipped = store.detect_delta([same, edited, new])

    assert added == [new]
    assert updated == [{**edited, "file_id": "file_2"}]
    assert skipped == [same]


def test_ignores_stored_files_that_this_pipeline_did_not_upload(make_store):
    store = make_store([SimpleNamespace(id="file_1", attributes=None)])

    assert store.list_uploaded_files() == {}


def test_uploads_the_markdown_with_its_hash_and_chunk_size(make_store):
    store = make_store()

    store.upload_file({"id": 42, "slug": "pair", "hash": "h1", "url": "https://x.test/42", "content": "Hé"})

    assert store.client.calls == [
        ("files.create", {"file": ("pair.md", "Hé".encode("utf-8")), "purpose": "assistants"}),
        ("vector_stores.files.create", {
            "vector_store_id": "vs_1",
            "file_id": "file_new",
            "attributes": {"slug": "pair", "hash": "h1", "url": "https://x.test/42", "article_id": "42"},
            "chunking_strategy": {
                "type": "static",
                "static": {"max_chunk_size_tokens": 800, "chunk_overlap_tokens": 400},
            },
        }),
    ]


def test_delete_removes_the_file_from_the_store_and_from_openai(make_store):
    store = make_store()

    store.delete_file("file_1")

    assert store.client.calls == [
        ("vector_stores.files.delete", {"vector_store_id": "vs_1", "file_id": "file_1"}),
        ("files.delete", "file_1"),
    ]
