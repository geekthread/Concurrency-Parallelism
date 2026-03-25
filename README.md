# Concurrency & Parallelism in Python

A beginner-friendly set of examples explaining the difference between concurrency and parallelism in Python — with clear analogies, ASCII diagrams, and inline documentation.

## The Big Picture

| | Concurrency | Parallelism |
|---|---|---|
| **What it means** | Switching between tasks | Tasks truly run at the same time |
| **Analogy** | One person juggling tasks | Multiple people working together |
| **Python tools** | `threading`, `asyncio` | `multiprocessing`, `ProcessPoolExecutor` |
| **Best for** | I/O-bound work | CPU-bound work |

## Files

| File | Topic | Key concept |
|---|---|---|
| [01_threading.py](01_threading.py) | Threading | OS threads, GIL, `thread.start()` / `.join()` |
| [02_blocking_sequential.py](02_blocking_sequential.py) | The problem async solves | Why blocking code is slow |
| [03_asyncio.py](03_asyncio.py) | Asyncio | Event loop, coroutines, `await`, `gather()` |
| [04_multiprocessing.py](04_multiprocessing.py) | Multiprocessing | Separate processes, bypassing the GIL |
| [05_process_pool_executor.py](05_process_pool_executor.py) | ProcessPoolExecutor | High-level parallel workers, `executor.map()` |

Read them in order — each file builds on the previous one.

## Quick Concept Summary

### Threading (`01_threading.py`)
- Multiple OS threads share the same process and memory
- The **GIL** (Global Interpreter Lock) prevents true parallel Python execution
- Effective for I/O tasks because the GIL is released while waiting for I/O
- Not useful for CPU-heavy work

### Blocking Sequential (`02_blocking_sequential.py`)
- Shows why plain sequential code is slow for I/O tasks
- `time.sleep()` blocks the entire program — nothing else can run
- Sets up the motivation for asyncio

### Asyncio (`03_asyncio.py`)
- Single thread + event loop — no OS thread switching
- `async def` declares a coroutine (does NOT run immediately when called)
- `await` does two things at once: starts the target AND suspends the caller
- The event loop runs other ready tasks while one is suspended at `await`
- Best for high-volume I/O: APIs, web scraping, async databases

```
await make_tea()
  │
  ├── starts make_tea()          ← run it
  └── suspends the caller        ← wait for it
         │
         └── event loop runs other tasks in the meantime
```

### Multiprocessing (`04_multiprocessing.py`)
- Spawns separate OS processes, each with its own Python interpreter
- Bypasses the GIL entirely — true parallelism across CPU cores
- Higher startup cost than threads; processes don't share memory
- Always use `if __name__ == "__main__":` guard (required on Windows)

### ProcessPoolExecutor (`05_process_pool_executor.py`)
- High-level wrapper around `multiprocessing` from `concurrent.futures`
- Manages a pool of worker processes automatically
- `executor.map(fn, iterable)` — applies a function to items in parallel
- Cleaner and safer than managing `Process` objects manually
- `ThreadPoolExecutor` is the identical API for I/O-bound work

## When to Use What

```
Task type        Tool                    Why
───────────────  ──────────────────────  ────────────────────────────────
I/O-bound        asyncio                 Low overhead, single thread
I/O-bound        threading               Works with blocking libraries
CPU-bound        multiprocessing         True parallelism, bypasses GIL
CPU-bound        ProcessPoolExecutor     Cleaner API over multiprocessing
```

Rule of thumb:
- **Waiting** for something external (network, disk, sleep) → `asyncio` or `threading`
- **Computing** something heavy (math, image processing, ML) → `multiprocessing`

## Requirements

- Python >= 3.14
- Dependencies managed with [uv](https://github.com/astral-sh/uv)

```bash
# Install dependencies
uv sync

# Run any example directly
python 01_threading.py
python 02_blocking_sequential.py
python 03_asyncio.py
python 04_multiprocessing.py
python 05_process_pool_executor.py
```
