from langchain_google_genai import ChatGoogleGenerativeAI
from google.cloud import bigquery
import bigframes.pandas as bpd
from src.config import MODEL
import os


def get_llm():
    llm = ChatGoogleGenerativeAI(model=MODEL, temperature=0)

    return llm


def get_big_query_client():

    service_account_dir = os.path.join(os.getcwd(), "service_key")

    if os.path.exists(service_account_dir):
        for filename in os.listdir(service_account_dir):
            if filename.endswith(".json"):
                file_path = os.path.join(service_account_dir, filename)

    if file_path:
        try:
            client = bigquery.Client.from_service_account_json(file_path)
            bpd.options.display.progress_bar = None

            return client
        except Exception as e:
            raise e
