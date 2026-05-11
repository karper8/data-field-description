import streamlit as st
import requests
from src.components.download_options import download_options


def big_query_config():
    st.subheader("Big Query Configuration")

    project_name = st.text_input("Project ID")

    # Initialize session state
    if "datasets" not in st.session_state:
        st.session_state["datasets"] = []

    if "previous_project" not in st.session_state:
        st.session_state["previous_project"] = None

    if "bigQuery" not in st.session_state:
        st.session_state["bigQuery"] = None

    # Detect project change
    if project_name != st.session_state["previous_project"]:
        st.session_state["datasets"] = []
        st.session_state["previous_project"] = project_name
        st.session_state["bigQuery"] = None

        # Fetch datasets for new project
        if project_name:
            try:
                response = requests.post(
                    "http://localhost:8000/getTables",
                    params={"project_id": project_name},
                )

                if response.status_code == 200:
                    st.session_state["datasets"] = response.json()
                else:
                    st.error(f"Error: {response.status_code}")

            except Exception as e:
                st.error(f"Failed to fetch tables for the given project id: {str(e)}")

    # Render dropdown only if datasets exist
    if st.session_state["datasets"]:
        dataset_name = st.selectbox("Select the dataset", st.session_state["datasets"])

        if st.button("Generate Descriptions"):
            with st.spinner("Processing BigQuery data..."):
                try:
                    response = requests.post(
                        "http://localhost:8000/bigquery",
                        params={
                            "project_id": project_name,
                            "dataset_id": dataset_name,
                        },
                    )

                    if response.status_code == 200:
                        result = response.json()

                        if isinstance(result, list):
                            result = result[0]["text"]

                        st.session_state["bigQuery"] = result

                    else:
                        st.error(f"Error: {response.status_code}")

                except Exception as e:
                    st.error(f"Request failed: {str(e)}")

    # Render output
    if st.session_state["bigQuery"] is not None:
        st.markdown(st.session_state["bigQuery"])

        download_options(st.session_state["bigQuery"])
