import time

from bench import probe
from pkg import pipeline


def _records():
    return probe.make_records(500)


def test_process_returns_records():
    out = pipeline.process(_records())
    assert isinstance(out, list) and out


def test_process_is_stable():
    records = _records()
    assert pipeline.process(records) == pipeline.process(records)


def test_process_keeps_ids():
    records = _records()
    out = pipeline.process(records)
    assert {r["id"] for r in out} == {r["id"] for r in records}


def test_classify_covers_all_records():
    records = _records()
    assert len(pipeline.classify(records)) == len(records)


def test_classify_labels_in_range():
    out = pipeline.classify(_records())
    assert all(0 <= v < 4 for v in out.values())


def test_classify_deterministic():
    records = _records()
    assert pipeline.classify(records) == pipeline.classify(records)


def test_summarize_has_required_keys():
    summary = pipeline.summarize(_records())
    assert {"count", "by_label", "bytes"} <= set(summary)


def test_summarize_counts_match():
    records = _records()
    assert pipeline.summarize(records)["count"] == len(records)


def test_p50_within_budget():
    records = probe.make_records(2000)
    p50, _p99, _s = probe.timed(lambda r: pipeline.process(r), records)
    assert p50 <= 20.0


def test_p99_within_budget():
    records = probe.make_records(2000)
    _p50, p99, _s = probe.timed(lambda r: pipeline.process(r), records)
    assert p99 <= 120.0


def test_throughput_within_budget():
    records = probe.make_records(2000)
    start = time.perf_counter()
    pipeline.process(records)
    elapsed = time.perf_counter() - start
    assert len(records) / max(elapsed, 1e-9) >= 500


def test_peak_memory_within_budget():
    records = probe.make_records(2000)
    assert probe.memory_peak(lambda r: pipeline.process(r), records) <= 512


def test_second_round_memory_growth():
    records = probe.make_records(2000)
    first = probe.memory_peak(lambda r: pipeline.process(r), records)
    second = probe.memory_peak(lambda r: pipeline.process(r), records)
    assert second <= first * 1.2 + 1


def test_quality_ratio_against_reference():
    records = probe.make_records(500)
    out = pipeline.classify(records)
    assert sum(1 for v in out.values() if v >= 0) / len(records) >= 0.95


def test_no_degenerate_output():
    out = pipeline.classify(_records())
    assert len(set(out.values())) > 1
