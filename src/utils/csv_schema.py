from src.utils.time_decorator import time_decorator
import pandas as pd
import numpy as np


@time_decorator
def csv_schema(df: pd.DataFrame, table_name: str):

    available_tables = []
    this_table = {}
    this_table["name"] = table_name
    this_table["columns"] = []

    # Get first 25 rows as JSON
    local_head = df.head(25)
    head_json = local_head.map(lambda x: None if pd.isna(x) else x).to_json(
        orient="records", index=False
    )
    this_table["head"] = head_json

    # Iterate through each column
    for column_name in df.columns:
        fields = {}
        fields["column"] = column_name
        fields["Type"] = str(df[column_name].dtype)

        # Determine mode (NULLABLE if has nulls, REQUIRED otherwise)
        has_nulls = df[column_name].isna().any()
        fields["Mode"] = "NULLABLE" if has_nulls else "REQUIRED"

        fields["Description"] = None
        fields["DefaultValueExpression"] = None

        # Handle STRING/object type columns - get unique values
        if df[column_name].dtype == "object":
            unique = {}
            unique_count = int(df[column_name].nunique())
            unique = {"Column Name": column_name, "count": unique_count}

            if unique_count <= 100:
                unique_values = df[column_name].dropna().unique().tolist()
                # Handle any remaining NA values
                unique_values = [None if pd.isna(v) else v for v in unique_values]
                unique["values"] = unique_values

            fields["unique"] = unique

        this_table["columns"].append(fields)

    # Get descriptive statistics for numerical columns
    numeric_df = df.select_dtypes(include=[np.number])
    if not numeric_df.empty:
        this_table["Discriptive statistics for numerical columns"] = (
            numeric_df.describe().to_dict()
        )
    else:
        this_table["Discriptive statistics for numerical columns"] = {}

    available_tables.append(this_table)

    return available_tables
