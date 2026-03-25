"""
05_process_pool_executor.py — Easy Parallelism with ProcessPoolExecutor
========================================================================

CONCEPT
-------
ProcessPoolExecutor (from the concurrent.futures module) is a high-level
wrapper around multiprocessing that makes it easy to distribute work across
multiple CPU cores without managing processes manually.

It maintains a pool of worker processes and distributes submitted tasks among
them automatically. When used as a context manager (with statement), it also
handles cleanup — waiting for all tasks to finish and terminating workers.

HOW IT COMPARES TO multiprocessing.Process
-------------------------------------------
    Feature             ProcessPoolExecutor     multiprocessing.Process
    ---------------     --------------------    -----------------------
    API complexity      Low                     Higher
    Process management  Automatic               Manual (start/join)
    Reuse of workers    Yes (pool)              No (one-shot)
    Result collection   Built-in (map/submit)   Manual (Queue/Pipe)
    Exception handling  Propagated naturally    Manual
    Recommended for     Most use cases          Fine-grained control

KEY METHODS
-----------
    executor.map(fn, iterable)
        Applies fn to every item in iterable in parallel.
        Returns results in the same order as the input (lazy iterator).
        Blocks until all results are ready when consumed.

    executor.submit(fn, *args)
        Submits a single call. Returns a Future object immediately.
        Use future.result() to retrieve the value (blocks until done).
        Better when tasks have different arguments or you want non-blocking
        submission.

    executor.shutdown(wait=True)
        Signals the pool to free resources after pending tasks complete.
        Called automatically when exiting the `with` block.

POOL SIZE
---------
By default, ProcessPoolExecutor uses os.cpu_count() workers.
You can override: ProcessPoolExecutor(max_workers=4)

Choosing pool size:
- CPU-bound: max_workers = cpu_count (default is good)
- Mixed:     experiment — too many workers adds inter-process overhead

EXPECTED OUTPUT
---------------
    [1, 4, 9, 16, 25]

The results are returned in input order, even though tasks may complete
out of order internally.

WHEN TO USE ProcessPoolExecutor
--------------------------------
    Use                             Avoid
    ------------------------------  --------------------------------
    Applying a function to a list   Tasks with lots of shared state
    Embarrassingly parallel work    Very short tasks (pool overhead
    Batch data processing           may outweigh the benefit)
    Independent CPU-heavy tasks     I/O-bound tasks (use
                                    ThreadPoolExecutor instead)

THREADPOOLEXECUTOR — THE I/O SIBLING
--------------------------------------
concurrent.futures also provides ThreadPoolExecutor, which has the
identical API but uses threads instead of processes. Swap it in for
I/O-bound workloads (HTTP calls, file reads) without changing any
other code.

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor() as executor:
        results = executor.map(fetch_url, urls)

See also:
- 04_multiprocessing.py — lower-level multiprocessing.Process API
"""

from concurrent.futures import ProcessPoolExecutor


def square(n):
    """Return the square of n. A simple CPU-bound operation."""
    return n * n


if __name__ == "__main__":
    numbers = [1, 2, 3, 4, 5]

    # The `with` block starts the pool, distributes work, collects results,
    # and shuts down the pool cleanly — all automatically.
    with ProcessPoolExecutor() as executor:
        # map() applies square() to each number in parallel across workers.
        # Results are returned as a lazy iterator in input order.
        results = executor.map(square, numbers)

    print(list(results))   # [1, 4, 9, 16, 25]
