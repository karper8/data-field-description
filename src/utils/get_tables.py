from src.utils.time_decorator import time_decorator
from src.utils.clients import get_big_query_client


@time_decorator
def get_tables_list(project_id):

    project_id = f"{project_id}"

    client = get_big_query_client()

    datasets = list(client.list_datasets())

    datasets = [dataset.dataset_id for dataset in datasets]

    return datasets
