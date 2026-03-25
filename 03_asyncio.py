"""
03_asyncio.py — Concurrency with Asyncio
=========================================

─────────────────────────────────────────
 STEP 1 — WHAT IS ASYNCIO?
─────────────────────────────────────────
Asyncio is Python's built-in library for writing concurrent code using a
single thread and an event loop. Instead of creating multiple threads,
asyncio switches between tasks whenever one is waiting (e.g., for a network
response or a timer). This switching is controlled by the programmer using
`await` — not by the OS.

─────────────────────────────────────────
 STEP 2 — WHAT IS A COROUTINE?
─────────────────────────────────────────
A regular function runs immediately when called and returns a value.
An async function (coroutine) works differently:

    make_tea()          # returns a coroutine object — NOT running yet
    await make_tea()    # NOW it runs

Calling an async function does NOT execute it. It returns a coroutine
object — think of it as a "recipe card" that describes work to be done.
The event loop is the chef that actually executes it.

To run a coroutine you must either:
  - await it            (from inside another async function)
  - asyncio.run(coro)   (entry point — top-level code)
  - asyncio.gather()    (run multiple coroutines concurrently)

─────────────────────────────────────────
 STEP 3 — WHAT DOES `await` ACTUALLY DO?
─────────────────────────────────────────
`await` does TWO things at the same time — this is where most confusion comes from:

    1. STARTS the coroutine (or I/O operation) you're pointing it at
    2. SUSPENDS the current coroutine until that thing finishes

They are not opposites. They happen together, every single time.

Analogy — think of yourself doing homework:

    ANALOGY                               CODE
    ──────────────────────────────────    ──────────────────────────────
    You (main) are doing homework         main() is running
    You ask mom to make tea  ─────────►   await make_tea()  ← starts it
    You pause your homework to wait       main() is suspended
    Mom starts boiling water              make_tea() runs
    Mom waits for kettle (idle)           await asyncio.sleep(2)
    Event loop is free → starts sister    make_toast() runs concurrently
    Sister puts bread in toaster          make_toast() runs
    Sister waits for toaster (idle)       await asyncio.sleep(3)
    Kettle boils, mom finishes ✅          make_tea() completes
    Toaster pops, sister finishes ✅       make_toast() completes
    You resume homework                   main() resumes after gather()
    "Breakfast is ready!"                 print("Breakfast is ready!")

So `await` always means:
    "Start this. Pause myself. Event loop — run others while I wait."

`await` is not only for sleep. Anything that involves waiting works:

    await asyncio.sleep(2)        # waiting for time to pass
    await aiohttp.get(url)        # waiting for a network response
    await db.fetchone(query)      # waiting for a database result
    await some_coroutine()        # waiting for another coroutine to finish

─────────────────────────────────────────
 STEP 4 — HOW THE EVENT LOOP WORKS
─────────────────────────────────────────
The event loop is the engine that drives all of this:

  1. asyncio.run(main()) creates an event loop and hands it main().
  2. The loop keeps a queue of tasks ready to run.
  3. It runs a task until it hits `await` — then that task is suspended.
  4. The loop picks up the next ready task from the queue and runs it.
  5. When a suspended task's wait completes, it is put back in the queue.
  6. Repeat until all tasks are done, then the loop closes.

All of this happens in a SINGLE thread — no OS thread switching, no GIL issues.

There are three levels of suspension in this example:

    Who pauses       Why                         Resumes when
    ─────────────    ──────────────────────────  ──────────────────────────
    main()           hit gather()                ALL inner tasks are done
    make_tea()       hit await sleep(2)          2 seconds have passed
    make_toast()     hit await sleep(3)          3 seconds have passed

─────────────────────────────────────────
 STEP 5 — EVENT LOOP DIAGRAM
─────────────────────────────────────────

  asyncio.run(main())
        │
        ▼
  ┌─────────────────────────────────────────────────────────┐
  │                      EVENT LOOP                         │
  │                                                         │
  │   Task Queue                                            │
  │   ┌──────────────┐   ┌──────────────┐                   │
  │   │   make_tea   │   │  make_toast  │                   │
  │   └──────┬───────┘   └──────┬───────┘                   │
  │          │                  │                           │
  └──────────┼──────────────────┼───────────────────────────┘
             │                  │
  ── TIME ──────────────────────────────────────────────▶
  t=0s       ├─ print("Boiling water...")
             │  await asyncio.sleep(2)  ←── make_tea suspends
             │  [control returned to event loop]
             │                  ├─ print("Toasting bread...")
             │                  │  await asyncio.sleep(3)
             │                  │  [control returned]
             │                  │
  t=2s       ├─ (sleep done) — loop resumes make_tea
             │  print("Tea is ready!")
             │  [make_tea complete → control returned to event loop]
             │
  t=3s       │                  └─ (sleep done) — loop resumes make_toast
             │                     print("Toast is ready!")
             │                     [make_toast complete → control returned to event loop]
             │
             both tasks done — gather() resolves — main() resumes
             │
             ▼
  asyncio.run() closes the loop

  Total wall time: ~3s (not 5s) — tasks overlapped on one thread.

How `await` hands control back to the loop (cooperative switching):

   make_tea coroutine                  Event Loop
   ──────────────────                  ──────────
   print("Boiling water...")
   await asyncio.sleep(2) ──────────►  suspends make_tea
                                       checks task queue
                                       resumes make_toast
                          ◄──────────  sleep(2) callback fires
   print("Tea is ready!")
   coroutine exits        ──────────►  marks task done

─────────────────────────────────────────
 STEP 6 — KEY CONCEPTS CHEATSHEET
─────────────────────────────────────────
    Concept             Meaning
    ───────────────     ───────────────────────────────────────────────
    async def fn()      Declares a coroutine function (returns coroutine
                        object when called — does NOT run immediately)
    await expr          Two things: starts expr AND suspends the current
                        coroutine until expr completes
    asyncio.sleep(n)    Non-blocking sleep — other tasks run during wait
    asyncio.gather()    Schedules multiple coroutines as concurrent tasks;
                        suspends caller until ALL of them finish
    asyncio.run(coro)   Entry point: creates event loop, runs coro,
                        then closes the loop (call once, at top level)

─────────────────────────────────────────
 STEP 7 — ASYNCIO vs THREADING
─────────────────────────────────────────
    Feature             Asyncio             Threading
    ───────────────     ────────────────    ────────────────
    Concurrency model   Cooperative         Preemptive
    Thread count        Single thread       Multiple threads
    Switching           Explicit (await)    OS-controlled
    Overhead            Very low            Low–Medium
    GIL impact          None                Limits CPU tasks
    Best for            Many I/O tasks      Mixed I/O tasks

─────────────────────────────────────────
 WHEN TO USE ASYNCIO
─────────────────────────────────────────
    Use                         Avoid
    ──────────────────────────  ────────────────────────────
    High-volume API calls       CPU-heavy computation
    Web scraping                Blocking libraries (use
    WebSocket / chat servers    threading or run_in_executor
    Database async drivers      for those instead)
    Async web frameworks
    (FastAPI, aiohttp, etc.)
"""

import asyncio


async def make_tea():
    """Non-blocking tea preparation — yields control while waiting."""
    print("Boiling water...")
    await asyncio.sleep(2)   # Suspends this coroutine; event loop runs others
    print("Tea is ready!")


async def make_toast():
    """Non-blocking toast preparation — yields control while waiting."""
    print("Toasting bread...")
    await asyncio.sleep(3)   # Suspends this coroutine; event loop runs others
    print("Toast is ready!")


async def main():
    """
    Run make_tea and make_toast concurrently using gather().

    Analogy: main() is YOU doing homework. You ask mom (make_tea) and
    sister (make_toast) to work at the same time, then wait for both
    to finish before continuing ("Breakfast is ready!").

    gather() schedules both coroutines as tasks and suspends main()
    until all of them complete. They run interleaved on the same thread
    via the event loop — no extra threads needed.
    """
    await asyncio.gather(
        make_tea(),
        make_toast(),
    )


# asyncio.run() is the standard entry point for async programs in Python 3.7+.
# It creates a new event loop, runs main() to completion, then closes the loop.
asyncio.run(main())


# --- Demonstrating the coroutine type ---

async def check_coroutine_type():
    """
    Shows the difference between calling and awaiting an async function.

    make_tea()        → returns a coroutine object (not yet executed)
    await make_tea()  → executes the coroutine and returns its result (None)
    """
    result = make_tea()            # Coroutine object — nothing runs yet
    print(type(result))            # <class 'coroutine'>

    returned = await make_tea()    # Now it runs; make_tea() returns None
    print(type(returned))          # <class 'NoneType'>


asyncio.run(check_coroutine_type())
