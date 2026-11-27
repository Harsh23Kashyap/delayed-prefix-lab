import random
from dataclasses import fields

import pytest

from src.replay import Producer, Request, allowed_wait, replay
from tests.reference import reference


def req(i, t, length, hashes):
    return Request(
        i, t, length, tuple(tuple(hashes[: j + 1]) for j in range(length // 512))
    )


def test_shared_prefix_work_and_wait():
    requests = [req(0, 0, 1024, [1, 2]), req(1, 10, 1536, [1, 2, 3])]
    immediate = replay(requests, "immediate", resolve=1000, jitter=lambda _: 1)
    deferred = replay(requests, "complete", resolve=1000, jitter=lambda _: 1)
    timed = replay(requests, "fixed", cap=100, resolve=1000, jitter=lambda _: 1)
    assert [r["work"] for r in immediate] == [1024, 1536]
    assert [r["work"] for r in deferred] == [1024, 512]
    assert deferred[1]["wait"] == 1014 and deferred[1]["done"] == 1536
    assert timed[1]["timeout"] and timed[1]["work"] == 1536
    assert timed[1]["done"] == 1646


def test_completion_before_equal_time_arrival_and_timeout():
    requests = [
        req(0, 0, 512, [1]),
        req(1, 12, 1024, [1, 2]),
        req(2, 512, 1024, [1, 3]),
    ]
    rows = replay(requests, "fixed", cap=500, resolve=1000, jitter=lambda _: 1)
    assert rows[1]["work"] == 512 and not rows[1]["timeout"]
    assert rows[2]["initial_cached"] == 512


def test_partial_blocks_and_full_prefix_identity():
    requests = [
        req(0, 0, 513, [1, 2]),
        req(1, 1000, 513, [1, 2]),
        req(2, 2000, 1024, [9, 2]),
    ]
    rows = replay(requests, "immediate", resolve=1000, jitter=lambda _: 1)
    assert [r["work"] for r in rows] == [513, 1, 1024]


def test_policy_view_has_no_actual_finish_or_jitter():
    assert {f.name for f in fields(Producer)} == {
        "index",
        "nominal_finish",
        "reusable_tokens",
    }
    producer = Producer(0, 100, 512)
    assert allowed_wait("deadline", 800, 90, 95, 10, producer) == 0
    assert allowed_wait("deadline", 800, 90, 150, 20, producer) == 40
    assert allowed_wait("forecast", 5, 90, 150, 20, producer) == 0


def test_late_requests_stay_in_denominator():
    requests = [req(0, 0, 4096, list(range(8))), req(1, 1, 4096, list(range(8)))]
    rows = replay(requests, "complete", resolve=1000, jitter=lambda _: 2)
    assert len(rows) == 2 and all(r["miss"] for r in rows)
    assert rows[1]["work"] == 0 and rows[1]["done"] == 8192


@pytest.mark.parametrize("seed", range(6))
def test_independent_reference_on_random_interference(seed):
    rng = random.Random(seed)
    requests = []
    for i in range(30):
        prefix = rng.randrange(4)
        length = rng.randrange(1, 9) * 512 + rng.randrange(2)
        hashes = [prefix] + [prefix * 100 + j for j in range(1, (length + 511) // 512)]
        requests.append(req(i, i * rng.randrange(1, 30), length, hashes))
    requests.sort(key=lambda r: (r.arrival, r.index))
    factors = {r.index: rng.choice([0.5, 1, 2]) for r in requests}
    for policy in ["immediate", "complete", "fixed", "forecast", "deadline"]:
        for cap in [0, 100, 800]:
            actual = replay(
                requests, policy, cap=cap, resolve=500, jitter=lambda i: factors[i]
            )
            expected = reference(requests, policy, cap, 500, factors)
            for a, b in zip(actual, expected):
                for key in [
                    "work",
                    "dispatch",
                    "wait",
                    "done",
                    "latency",
                    "miss",
                    "timeout",
                ]:
                    assert a[key] == pytest.approx(b[key]), (
                        seed,
                        policy,
                        cap,
                        key,
                        a,
                        b,
                    )
