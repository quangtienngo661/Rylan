import os

from dotenv import load_dotenv
from openai import OpenAI

from init.setup_vector_store import init_vector_store
from scraper.fetcher import get_articles
from scraper.writer import generate_data
from uploader.bulk_upload import upload_articles
from uploader.openai_store import OpenAIVectorStore

if __name__ == "__main__":
    load_dotenv()
    api_key = os.getenv("API_KEY")

    vector_store = init_vector_store(OpenAI(api_key=api_key), os.getenv("OPENAI_VECTOR_STORE_ID"))
    openai_instance = OpenAIVectorStore(
        api_key=api_key,
        vector_store_id=vector_store.id,
        chunk_size=800,
        overlap=400
    )
    upload_articles(openai_instance, generate_data(get_articles()))
