from src.utils.time_decorator import time_decorator


@time_decorator
def dict_to_markdown(data, indent=0):
    md = ""
    prefix = "  " * indent

    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                md += f"{prefix}- **{key}**:\n"
                md += dict_to_markdown(value, indent + 1)
            else:
                md += f"{prefix}- **{key}**: {value}\n"
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                md += dict_to_markdown(item, indent)
            else:
                md += f"{prefix}- {item}\n"
    else:
        md += f"{prefix}{data}\n"

    return md
