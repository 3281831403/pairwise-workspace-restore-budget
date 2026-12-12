"""运行时探针：生成负载、计时、统计内存与判定一致率。"""
import statistics
import time
import tracemalloc

from pkg import pipeline


def make_records(n, seed=7):
    import random
    rnd = random.Random(seed)
    return [{"id": f"r{i}", "kind": rnd.choice(["a", "b", "c", "d"]),
             "value": rnd.randint(0, 1000), "payload": "x" * rnd.randint(8, 40)}
            for i in range(n)]


def timed(fn, records, rounds=3):
    samples = []
    for _ in range(rounds):
        start = time.perf_counter()
        fn(records)
        samples.append((time.perf_counter() - start) * 1000)
    samples.sort()
    return statistics.median(samples), samples[-1], samples


def memory_peak(fn, records):
    tracemalloc.start()
    fn(records)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / (1024 * 1024)
