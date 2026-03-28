# Build a downloader that downloads 5 web-pages from internet. Use the following approaches to implement the downloader:
# Normal (sequential)
# - asyncio
# - threads
# Create separate functions for each approach and compare the time taken by each approach to download the web-pages.
#
# =============================================================================
# OVERALL FLOW
# =============================================================================
#
# 1. SETUP
#    - A fixed list of 5 URLs is defined (URLS).
#    - aiohttp is used for the asyncio path (must be installed).
#
# 2. THREE DOWNLOAD APPROACHES (each receives the same URLS list)
#
#    a) Sequential  ──────────────────────────────────────────────────────────
#       download_sequential()
#       Iterates over URLs one by one. Each HTTP request must complete before
#       the next starts. Total time ≈ sum of all individual request times.
#
#    b) Threads  ─────────────────────────────────────────────────────────────
#       download_threads()  →  spawns one thread per URL via _thread_download()
#       All threads start before any are joined, so requests overlap in time.
#       The GIL is released during I/O, so threads genuinely run in parallel
#       for network waits. Total time ≈ slowest single request.
#
#    c) asyncio  ─────────────────────────────────────────────────────────────
#       download_asyncio()  →  opens an aiohttp.ClientSession and fans out
#       all requests with asyncio.gather(). A single thread handles all
#       requests via non-blocking I/O — no extra threads needed.
#       Total time ≈ slowest single request (same as threads).
#
# 3. BENCHMARKING
#    benchmark() wraps each approach: records wall-clock time with
#    time.perf_counter(), prints per-URL sizes, and returns elapsed seconds.
#
# 4. SUMMARY
#    After all three approaches run, a summary table prints the elapsed time
#    and speedup ratio (sequential time / concurrent time) for threads and
#    asyncio, making it easy to compare the approaches side-by-side.
#
# =============================================================================

import asyncio
import inspect
import threading
import time
import urllib.error
import urllib.request

import aiohttp

URLS = [
    "https://www.python.org",
    "https://www.mozilla.org",
    "https://httpbin.org/get",
    "https://quotes.toscrape.com",
    "https://news.ycombinator.com",
]


# --- Sequential ---


def download_sequential(urls: list[str]) -> list[int]:
    """Download URLs one at a time in the order provided.

    Blocks on each HTTP request before moving to the next, so total time is
    roughly the sum of all individual request latencies. Simple to reason
    about but slowest when requests are I/O-bound.

    Args:
        urls: List of URLs to fetch.

    Returns:
        List of response body sizes (bytes), in the same order as ``urls``.
        A size of 0 indicates the request failed.
    """
    sizes = []
    for url in urls:
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                content = response.read()
                sizes.append(len(content))
                print(f"  [sequential] {url} -> {len(content):,} bytes")
        except urllib.error.URLError as e:
            print(f"  [sequential] {url} -> ERROR: {e}")
            sizes.append(0)
    return sizes


# --- Threads ---


def _thread_download(url: str, results: dict, index: int) -> None:
    """Worker function executed by each thread to fetch a single URL.

    Writes the response body size into ``results[index]`` so the caller can
    collect results after all threads have joined. Thread-safe because each
    thread writes to a unique index.

    Args:
        url: The URL to fetch.
        results: Shared dict where the byte count is stored.
        index: Key in ``results`` corresponding to this URL's position.
    """
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            content = response.read()
            results[index] = len(content)
            print(f"  [threads]     {url} -> {len(content):,} bytes")
    except urllib.error.URLError as e:
        print(f"  [threads]     {url} -> ERROR: {e}")
        results[index] = 0


def download_threads(urls: list[str]) -> list[int]:
    """Download all URLs concurrently using one OS thread per URL.

    All threads are started before any are joined, so requests overlap in
    time. The GIL is released during I/O, meaning threads genuinely run in
    parallel for network operations despite CPython's GIL constraint.

    Args:
        urls: List of URLs to fetch.

    Returns:
        List of response body sizes (bytes), in the same order as ``urls``.
        A size of 0 indicates the request failed.
    """
    results: dict[int, int] = {}
    threads = [
        threading.Thread(target=_thread_download, args=(url, results, i))
        for i, url in enumerate(urls)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return [results.get(i, 0) for i in range(len(urls))]


# --- asyncio ---


async def download_asyncio(urls: list[str]) -> list[int]:
    """Download all URLs concurrently using aiohttp and asyncio.

    Opens a single ``ClientSession`` (connection pool) and fans out all
    requests with ``asyncio.gather()``. A single thread handles everything
    via non-blocking I/O — no extra threads needed.

    Args:
        urls: List of URLs to fetch.

    Returns:
        List of response body sizes (bytes), in the same order as ``urls``.
        A size of 0 indicates the request failed.
    """
    async def fetch(session: aiohttp.ClientSession, url: str) -> int:
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                content = await response.read()
                print(f"  [asyncio]     {url} -> {len(content):,} bytes")
                return len(content)
        except Exception as e:
            print(f"  [asyncio]     {url} -> ERROR: {e}")
            return 0

    async with aiohttp.ClientSession() as session:
        return await asyncio.gather(*[fetch(session, url) for url in urls])


# --- Benchmark ---


def benchmark(label: str, fn, urls: list[str]) -> float:
    """Run a download function and print its wall-clock time.

    Args:
        label: Human-readable name for the approach (used in output).
        fn: Callable with signature ``(urls: list[str]) -> list[int]``.
            May be a coroutine function (asyncio); detected via
            ``inspect.iscoroutinefunction()`` and run via ``asyncio.run()``.
        urls: List of URLs to pass to ``fn``.

    Returns:
        Elapsed wall-clock time in seconds.
    """
    print(f"\n{'='*50}")
    print(f"Approach: {label}")
    print(f"{'='*50}")
    start = time.perf_counter()
    sizes = asyncio.run(fn(urls)) if inspect.iscoroutinefunction(fn) else fn(urls)
    elapsed = time.perf_counter() - start
    print(f"  Total downloaded: {sum(sizes):,} bytes")
    print(f"  Time taken:       {elapsed:.2f}s")
    return elapsed


if __name__ == "__main__":
    t_seq   = benchmark("Sequential", download_sequential, URLS)
    t_thr   = benchmark("Threads",    download_threads,    URLS)
    t_async = benchmark("asyncio",    download_asyncio,    URLS)

    print(f"\n{'='*50}")
    print("Summary")
    print(f"{'='*50}")
    print(f"  Sequential : {t_seq:.2f}s")
    print(f"  Threads    : {t_thr:.2f}s  (speedup: {t_seq/t_thr:.1f}x)")
    print(f"  asyncio    : {t_async:.2f}s  (speedup: {t_seq/t_async:.1f}x)")
