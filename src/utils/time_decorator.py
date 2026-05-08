from time import perf_counter
import functools
from src.utils.logger import get_logger
from os.path import basename

logger = get_logger(__name__)


def time_decorator(func):
    functools.wraps(func)

    def wrapper(*args, **kwargs):
        start = perf_counter()
        result = func(*args)
        logger.info(
            f"{basename(func.__code__.co_filename)} - {func.__name__}() - Execution duration: {perf_counter() - start}"
        )

        return result

    return wrapper
