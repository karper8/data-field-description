import streamlit as st
from src.utils.md_to_csv import markdown_tables_to_zip, markdown_tables_to_excel


def download_options(result):
    st.subheader("Download Options")
    col1, col2 = st.columns(2)

    with col1:
        # Option 1: Multiple CSV files in ZIP
        zip_data = markdown_tables_to_zip(result)
        st.download_button(
            "Download as ZIP (one CSV per table)",
            data=zip_data,
            file_name="table_descriptions.zip",
            mime="application/zip",
        )

    with col2:
        # Option 2: Single Excel with multiple sheets
        excel_data = markdown_tables_to_excel(result)
        st.download_button(
            "Download as Excel (multiple sheets)",
            data=excel_data,
            file_name="table_descriptions.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
