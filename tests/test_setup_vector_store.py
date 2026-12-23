from types import SimpleNamespace

from init.setup_vector_store import init_vector_store


class FakeVectorStores:
    def __init__(self, stores):
        self.stores = [SimpleNamespace(id=id, name=name) for id, name in stores]

    def retrieve(self, vector_store_id):
        return next(store for store in self.stores if store.id == vector_store_id)

    def list(self):
        return iter(self.stores)

    def create(self, name):
        store = SimpleNamespace(id="vs_new", name=name)
        self.stores.append(store)
        return store


def make_client(*stores):
    return SimpleNamespace(vector_stores=FakeVectorStores(stores))


def test_uses_the_configured_store():
    client = make_client(("vs_1", "Rylan"), ("vs_2", "Other"))

    assert init_vector_store(client, "vs_2").id == "vs_2"


def test_without_an_id_reuses_the_store_with_the_same_name():
    client = make_client(("vs_1", "Other"), ("vs_2", "Rylan"))

    assert init_vector_store(client).id == "vs_2"


def test_without_an_id_creates_one_store_and_leaves_the_others_alone():
    client = make_client(("vs_1", "Other"))

    assert init_vector_store(client).id == "vs_new"
    assert init_vector_store(client).id == "vs_new"
    assert [store.name for store in client.vector_stores.stores] == ["Other", "Rylan"]
