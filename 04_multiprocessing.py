"""
04_multiprocessing.py — True Parallelism with Multiprocessing
==============================================================

CONCEPT
-------
The multiprocessing module creates separate OS processes, each with its own
Python interpreter and memory space. Because each process bypasses the GIL
entirely, tasks run in true parallel across multiple CPU cores.

This is the right tool for CPU-bound work — tasks that spend their time
computing rather than waiting.

WHY NOT JUST USE THREADS FOR CPU WORK?
---------------------------------------
Python's Global Interpreter Lock (GIL) ensures only one thread executes
Python bytecode at a time, even on multi-core machines. For CPU-bound tasks,
threads actually serialize work and can be *slower* than single-threaded code
due to context-switching overhead.

Multiprocessing sidesteps the GIL by spawning separate interpreter processes.

PROCESS vs THREAD
-----------------
    Feature             Process                     Thread
    ---------------     -------------------------   -----------------------
    Memory              Separate (isolated)         Shared with parent
    GIL                 Each has its own (bypassed) Shared — limits CPU work
    Startup cost        Higher                      Lower
    Communication       Queue, Pipe, Manager        Shared variables (+ Lock)
    Best for            CPU-bound tasks             I/O-bound tasks
    Crash isolation     Yes (won't kill parent)     No

KEY PRIMITIVES
--------------
    multiprocessing.Process(target=fn)   Create a child process to run fn()
    process.start()                      Spawn the process and begin execution
    process.join()                       Wait for the process to finish
    process.pid                          OS-level process ID (for inspection)

if __name__ == "__main__" GUARD
--------------------------------
This guard is required on Windows (and best practice on macOS/Linux).
When Python spawns a new process, it imports the script. Without the guard,
the spawn would trigger another spawn, causing infinite recursion.

EXPECTED OUTPUT & TIMING
-------------------------
Both functions run in parallel across 2 CPU cores:

    Square: 0                           ← both start at t=0
    Cube:   0
    Square: 1
    Cube:   1
    ...                                 ← output interleaves
    Done processing!                    ← t≈5s (5 iterations × 1s sleep)

Without multiprocessing (sequential): ~10 seconds (5s + 5s)
With multiprocessing (parallel):      ~5 seconds

WHEN TO USE MULTIPROCESSING
----------------------------
    Use                         Avoid
    --------------------------  ------------------------------
    Number crunching            I/O-bound tasks (use asyncio /
    Image / video processing    threading instead — lower overhead)
    Data transformations        Tasks needing lots of shared state
    ML model training           Short-lived tasks (spawn cost is high)
    Scientific computing

See also:
- 05_process_pool_executor.py — cleaner API for mapping work across processes
"""

from multiprocessing import Process
import time


def square_numbers():
    """Compute squares of 0–4, printing each with a 1-second delay."""
    for i in range(5):
        print(f"Square: {i * i}")
        time.sleep(1)


def cube_numbers():
    """Compute cubes of 0–4, printing each with a 1-second delay."""
    for i in range(5):
        print(f"Cube: {i * i * i}")
        time.sleep(1)


if __name__ == "__main__":
    # Create two child processes
    p1 = Process(target=square_numbers)
    p2 = Process(target=cube_numbers)

    # Start both — they now run in parallel on separate CPU cores
    p1.start()
    p2.start()

    # Block the main process until both children have finished
    p1.join()
    p2.join()

    print("Done processing!")
