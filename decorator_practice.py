import time


def announce(func):
    def wrapper(*args, **kwargs):
        print(f"Starting {func.__name__}")
        result = func(*args, **kwargs)
        print(f"Finished {func.__name__}")
        return result

    return wrapper


@announce
def add(a, b):
    return a + b


print(add(1, 2))


def timed(func):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        seconds = time.perf_counter() - start
        print(f"{func.__name__} took {seconds:.2f}s")
        return result

    return wrapper


@timed
def slow_add(a, b):
    time.sleep(1)
    return a + b


print(slow_add(2, 3))
