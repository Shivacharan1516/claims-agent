import functools
import time
import logging

logger = logging.getLogger(__name__)


def timed(func):
    """Log how long a function takes."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        seconds = time.perf_counter() - start
        logger.info("%s took %.3f ms", func.__name__, seconds * 1000)
        return result

    return wrapper
