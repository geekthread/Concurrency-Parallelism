"""
01_threading.py — Concurrency with Threads
===========================================

CONCEPT
-------
Threading lets multiple tasks run "at the same time" by rapidly switching
between them on a single CPU core. It doesn't achieve true parallelism, but
it's effective for I/O-bound tasks where the program spends most of its time
waiting (e.g., network requests, file reads, sleep).

HOW PYTHON THREADS WORK
------------------------
Python threads are real OS-level threads, but they are limited by the
Global Interpreter Lock (GIL) — a mutex that allows only one thread to
execute Python bytecode at a time.

This means:
- For I/O-bound tasks: threads are effective because the GIL is released
  while waiting for I/O (e.g., during sleep, network, or disk operations).
- For CPU-bound tasks: threads give NO speedup because only one thread
  runs Python code at a time. Use multiprocessing instead.

KEY THREADING PRIMITIVES
-------------------------
- threading.Thread(target=fn)  Create a new thread to run fn()
- thread.start()               Begin execution of the thread
- thread.join()                Block the caller until this thread finishes
- threading.Lock()             Mutex to protect shared state across threads

EXPECTED OUTPUT & TIMING
-------------------------
Without threads (sequential): ~5 seconds (2 + 3)
With threads (concurrent):    ~3 seconds (max of 2, 3)

    Boiling water...      ← both start almost simultaneously
    Toasting bread...
    Tea is ready!         ← after 2s
    Toast is ready!       ← after 3s
    Breakfast is ready!

WHEN TO USE THREADING
---------------------
    Use                     Avoid
    ----------------------  -------------------------
    HTTP requests           Heavy number crunching
    File / disk I/O         Image / video processing
    Database queries        Scientific simulations
    Waiting on sleep/events Anything CPU-bound
"""

import threading
import time


def make_tea():
    """Simulate making tea — an I/O-bound task that takes 2 seconds."""
    print("Boiling water...")
    time.sleep(2)   # Simulates waiting (e.g., for a kettle / network response)
    print("Tea is ready!")


def make_toast():
    """Simulate making toast — an I/O-bound task that takes 3 seconds."""
    print("Toasting bread...")
    time.sleep(3)   # Simulates waiting (e.g., for a toaster / file write)
    print("Toast is ready!")


# --- Main ---

# Create two threads, each assigned a target function to run
t1 = threading.Thread(target=make_tea)
t2 = threading.Thread(target=make_toast)

# Start both threads — they begin executing concurrently from this point
t1.start()
t2.start()

# join() blocks the main thread until each worker thread completes.
# Without join(), the main thread could print "Breakfast is ready!" before
# the tasks finish.
t1.join()
t2.join()

print("Breakfast is ready!")
