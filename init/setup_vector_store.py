from openai import OpenAI
from helpers.Logger import logger

DEFAULT_NAME = "Rylan"


def init_vector_store(client: OpenAI, vector_store_id: str | None = None, name: str = DEFAULT_NAME):
    if vector_store_id:
        vector_store = client.vector_stores.retrieve(vector_store_id)
        logger.info(f"[VectorStore] Using configured store: {vector_store.id}")
        return vector_store

    for vector_store in client.vector_stores.list():
        if vector_store.name == name:
            logger.info(f"[VectorStore] Reusing store '{name}': {vector_store.id}")
            return vector_store

    vector_store = client.vector_stores.create(name=name)
    logger.info(f"[VectorStore] New store '{name}' created: {vector_store.id}")
    return vector_store
