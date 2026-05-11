from fastapi import FastAPI, UploadFile, File, HTTPException
from langchain_core.messages import HumanMessage, SystemMessage

# from dotenv import load_dotenv
import os
import shutil
from typing import List
import pandas as pd
from src.config import SYSTEM_PROMPT

# from src.utils.time_decorator import time_decorator
from fastapi.middleware.cors import CORSMiddleware
from src.utils.clients import get_llm
from src.utils.big_query_schema import big_query_schema
from src.utils.csv_schema import csv_schema
from src.utils.dict_to_markdown import dict_to_markdown
from src.utils.get_tables import get_tables_list

os.environ["GOOGLE_API_KEY"] = "AIzaSyAQZHJmOQrzjiqscKCrZvRLuTELcoRXpIg"

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501/"],  # Allow all origins (for development)
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Allow all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)


@app.get("/")
def root():
    return {"message": "This is the API for field description generation utility"}


@app.post("/bigquery")
def big_query(project_id, dataset_id):
    model = get_llm()

    data = big_query_schema(project_id, dataset_id)
    markdown_content = dict_to_markdown(data)

    # Create messages
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=markdown_content),
    ]

    # Get response
    response = model.invoke(messages)

    return response.content


@app.post("/getTables")
def get_tables(project_id):

    tables = get_tables_list(project_id)

    return tables


@app.post("/serviceAccount")
async def upload_service_account(file: UploadFile = File()):
    if not file.filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="File must be a .json file")

    cwd = os.getcwd()
    # src = os.path.join(cwd,"src")
    dir_name = "service_key"
    target_dir = os.path.join(cwd, dir_name)

    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir)

    file_path = os.path.join(target_dir, file.filename)

    try:
        # 'wb' ensures we write in binary mode as received from the stream
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not save file: {e}")

    return {"message": f"File '{file.filename}' saved to {file_path}"}


@app.post("/csv")
def upload_csv(files: List[UploadFile] = File(...)):

    model = get_llm()

    all_data = []

    # Process each uploaded file
    for file in files:
        # Convert to DataFrame
        df = pd.read_csv(file.file)

        # Extract schema
        schema_data = csv_schema(df, file.filename)
        all_data.extend(schema_data)

    # Convert to markdown
    markdown_content = dict_to_markdown(all_data)

    # Create messages
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=markdown_content),
    ]

    # Get response
    response = model.invoke(messages)

    return response.content
