import functools
import time


def traced(name: str):
    def decorate(node):
        @functools.wraps(node)
        async def wrapper(state):
            started = time.perf_counter()
            update = dict(await node(state))
            details = update.pop("traceDetails", {})
            entry = {"node": name, "seconds": round(time.perf_counter() - started, 2), **details}
            return {**update, "trace": [entry]}

        return wrapper

    return decorate
