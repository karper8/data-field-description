import re
import pandas as pd
from zipfile import ZipFile
import io


def markdown_tables_to_csv(markdown_text):

    # Split markdown into sections using table headers
    pattern = r"###### Table:\s*(.+?)\n((?:\|.*\n?)+)"

    matches = re.findall(pattern, markdown_text)

    combined_csv = ""

    for table_name, table_md in matches:
        table_name = table_name.strip()

        lines = table_md.strip().split("\n")

        rows = []

        for line in lines:
            # Skip separator row
            if "---" in line:
                continue

            row = [cell.strip() for cell in line.strip("|").split("|")]

            rows.append(row)

        headers = rows[0]
        data_rows = rows[1:]

        df = pd.DataFrame(data_rows, columns=headers)

        # Add table name section to CSV
        combined_csv += f"Table Name,{table_name}\n"
        combined_csv += df.to_csv(index=False)
        combined_csv += "\n\n"

    return combined_csv


def markdown_tables_to_excel(markdown_text):
    """Single Excel file with multiple sheets (one per table)"""
    pattern = r"###### Table:\s*(.+?)\n((?:\|.*\n?)+)"
    matches = re.findall(pattern, markdown_text)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for table_name, table_md in matches:
            table_name = table_name.strip()
            lines = table_md.strip().split("\n")
            rows = []
            for line in lines:
                if "---" in line:
                    continue
                row = [cell.strip() for cell in line.strip("|").split("|")]
                rows.append(row)
            headers = rows[0]
            data_rows = rows[1:]
            df = pd.DataFrame(data_rows, columns=headers)

            # Excel sheet names have 31 char limit
            sheet_name = table_name[:31]
            df.to_excel(writer, sheet_name=sheet_name, index=False)

    output.seek(0)
    return output.getvalue()


def markdown_tables_to_zip(markdown_text):
    """Multiple CSV files in a ZIP (one file per table)"""
    pattern = r"###### Table:\s*(.+?)\n((?:\|.*\n?)+)"
    matches = re.findall(pattern, markdown_text)

    zip_buffer = io.BytesIO()
    with ZipFile(zip_buffer, "w") as zip_file:
        for table_name, table_md in matches:
            table_name = table_name.strip()
            lines = table_md.strip().split("\n")
            rows = []
            for line in lines:
                if "---" in line:
                    continue
                row = [cell.strip() for cell in line.strip("|").split("|")]
                rows.append(row)
            headers = rows[0]
            data_rows = rows[1:]
            df = pd.DataFrame(data_rows, columns=headers)

            # Create CSV for this table
            csv_content = df.to_csv(index=False)
            zip_file.writestr(f"{table_name}.csv", csv_content)

    zip_buffer.seek(0)
    return zip_buffer.getvalue()
