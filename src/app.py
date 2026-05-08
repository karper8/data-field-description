import streamlit as st
import requests
from src.components.download_options import download_options
from src.components.big_query import big_query_config

st.title("Data Source Selection")
# Create two columns for the buttons
col1, col2 = st.columns(2)
with col1:
    if st.button("Upload CSV"):
        st.session_state.source = "csv"
with col2:
    if st.button("Use Big Query"):
        st.session_state.source = "bigquery"
# Initialize session state
if "source" not in st.session_state:
    st.session_state.source = None
# Show appropriate interface based on selection
if "service_account" not in st.session_state:
    st.session_state["service_account"] = None

if st.session_state.source == "csv":
    if "csv_data" not in st.session_state:
        st.session_state["csv_data"] = None
    st.subheader("Upload CSV File")
    uploaded_files = st.file_uploader(
        "Choose CSV files", type=["csv"], accept_multiple_files=True
    )
    if uploaded_files:
        st.success(f"{len(uploaded_files)} file(s) uploaded")
        if st.button("Generate Descriptions"):
            with st.spinner("Processing..."):
                # Prepare files for upload
                files = [
                    ("files", (file.name, file, "text/csv")) for file in uploaded_files
                ]
                # Send request to FastAPI
                try:
                    response = requests.post("http://localhost:8000/csv", files=files)
                    if response.status_code == 200:
                        result = response.json()
                        # st.success(f"Processed {result['files_processed']} files")
                        if isinstance(result, list):
                            result = result[0]["text"]

                        st.session_state["csv_data"] = result
                    else:
                        st.error(f"Error: {response.status_code}")
                except Exception as e:
                    st.error(f"Request failed: {str(e)}")

        if st.session_state["csv_data"] is not None:
            # csv_data = markdown_tables_to_csv(st.session_state["csv_data"])
            # st.download_button(
            #     "Download CSV", data=csv_data, file_name="table.csv"
            # )
            st.markdown(st.session_state["csv_data"])
            download_options(st.session_state["csv_data"])

elif st.session_state.source == "bigquery":
    if "bigQuery" not in st.session_state:
        st.session_state["bigQuery"] = None

    st.subheader("Upload service account json file")
    service_account = st.file_uploader(
        "Upload the json file containing the service account authentication key",
        type=["json"],
        accept_multiple_files=False,
    )

    if service_account:
        if st.session_state["service_account"] is None:
            files = {
                "file": (
                    service_account.name,
                    service_account.getvalue(),
                    service_account.type,
                )
            }
            try:
                response = requests.post(
                    "http://localhost:8000/serviceAccount", files=files
                )
            except Exception as e:
                st.error(f"Request error : {e}")
                st.write("Please upload the json file of the service account key")

        st.session_state["service_account"] = True

        big_query_config()
