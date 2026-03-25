"""
02_blocking_sequential.py — Blocking / Sequential Execution
============================================================

CONCEPT
-------
This file demonstrates the problem that async and threading solve:
blocking sequential code.

When a function calls time.sleep() (or waits for a network response, file
read, etc.), the entire program halts. Nothing else can run. This is called
"blocking" execution.

BLOCKING vs NON-BLOCKING
-------------------------
    Mode            What happens during a wait
    --------------- ------------------------------------------
    Blocking        The whole program stops and waits
    Non-blocking    Other work continues while waiting

EXPECTED TIMING
---------------
fetch_data() takes 2 seconds each call.
Running it twice sequentially = 4 seconds total.

    Fetching...           ← t=0s
    Done!                 ← t=2s
    Fetching...           ← t=2s  (second call only starts after first finishes)
    Done!                 ← t=4s

Compare to the async version (03_asyncio.py) which would complete in ~2s
by doing both fetches concurrently.

WHY THIS MATTERS
----------------
In real applications, most of the time is spent waiting for external
resources (APIs, databases, file I/O). Sequential blocking code wastes
all that waiting time. Concurrency (threads or asyncio) lets you do
useful work during those waits.

See also:
- 01_threading.py   — concurrency with threads
- 03_asyncio.py     — concurrency with asyncio (non-blocking)
"""

import time


def fetch_data():
    """Simulate a blocking network request that takes 2 seconds."""
    print("Fetching...")
    time.sleep(2)   # Blocks the entire program — nothing else runs here
    print("Done!")


# Both calls run sequentially — second waits for the first to fully complete
fetch_data()
fetch_data()
