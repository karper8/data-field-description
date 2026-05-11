from src.utils.time_decorator import time_decorator
from src.utils.clients import get_big_query_client
import bigframes.pandas as bpd
import pandas as pd


@time_decorator
def big_query_schema(project_id, dataset_id):
    try:
        dataset_id = f"{project_id}.{dataset_id}"

        client = get_big_query_client()
        # Fetch the table object
        tables = client.list_tables(dataset_id)

        print(f"{tables =}")
        print(f"Type of tables: {type(tables)}")

        available_tables = []
        print("Available tables: ")
        for idx, item in enumerate(tables):
            this_table = {}
            this_table["name"] = item.table_id
            this_table["columns"] = []
            print(f"\nTable : {item.table_id}")
            table_id = f"{dataset_id}.{item.table_id}"

            df = bpd.read_gbq(table_id)

            table = client.get_table(table_id)

            local_head = df.head(25).to_pandas()

            head_json = local_head.map(lambda x: None if pd.isna(x) else x).to_json(
                orient="records", index=False
            )

            schema = table.schema
            this_table["head"] = head_json
            for field in schema:
                fields = {}
                fields["column"] = field.name
                fields["Type"] = field.field_type
                fields["Mode"] = field.mode
                fields["Description"] = field.description
                fields["DefaultValueExpression"] = field.default_value_expression
                if field.policy_tags:
                    fields["PolicyTags"] = str(field.policy_tags)
                if field.field_type == "RECORD":
                    fields["Nested Fields Count"] = len(field.fields)
                if fields["Type"] == "STRING":
                    unique = {}
                    unique_count = int(df[field.name].nunique())
                    unique = {"Column Name": field.name, "count": unique_count}
                    if unique_count <= 100:
                        unique_values = df[field.name].unique().to_pandas().tolist()

                        unique["values"] = unique_values
                    fields["unique"] = unique
                this_table["columns"].append(fields)

            this_table["Discriptive statistics for numerical columns"] = (
                df.describe().to_pandas().to_dict()
            )
            available_tables.append(this_table)

        return available_tables
    except Exception as e:
        return e.message
