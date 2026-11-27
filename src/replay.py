"""Delayed prefix visibility, with policy inputs separated from completion events."""

import hashlib
import heapq
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    index: int
    arrival: float
    tokens: int
    keys: tuple


@dataclass(frozen=True)
class Producer:
    index: int
    nominal_finish: float
    reusable_tokens: int


def requests_from_rows(rows, indices, rate):
    selected = [rows[i] for i in indices]
    span = selected[-1]["timestamp"] - selected[0]["timestamp"]
    if span <= 0 or rate <= 0:
        raise ValueError("A positive trace span and arrival rate are required")
    scale = 1000 * (len(selected) - 1) / rate / span
    result = []
    for i, row in zip(indices, selected):
        full = row["input_length"] // 512
        keys = tuple(tuple(row["hash_ids"][: j + 1]) for j in range(full))
        result.append(
            Request(
                i,
                (row["timestamp"] - selected[0]["timestamp"]) * scale,
                row["input_length"],
                keys,
            )
        )
    return result


def multiplier(trace, index, seed):
    digest = hashlib.sha256(f"{trace}:{index}:{seed}".encode()).digest()
    return (0.5, 1.0, 2.0)[int.from_bytes(digest[:8], "big") % 3]


def allowed_wait(policy, cap, now, deadline, suffix_ms, producer):
    """The decision sees a nominal forecast, never the actual finish event."""
    if policy == "immediate" or producer is None:
        return 0.0
    if policy == "complete":
        return math.inf
    if policy == "fixed":
        return float(cap)
    forecast_wait = max(0.0, producer.nominal_finish - now)
    if policy == "forecast":
        return float(cap) if forecast_wait <= cap else 0.0
    if policy == "deadline":
        effective = max(0.0, min(cap, deadline - now - suffix_ms))
        return effective if forecast_wait <= effective else 0.0
    raise ValueError(f"Unknown policy: {policy}")


def replay(
    requests, policy, cap=0, resolve=500, seed=42, trace="toolagent", jitter=None
):
    if resolve <= 0 or cap < 0:
        raise ValueError("Resolve time must be positive and cap nonnegative")
    if policy not in {"immediate", "complete", "fixed", "forecast", "deadline"}:
        raise ValueError(policy)
    if len({r.index for r in requests}) != len(requests):
        raise ValueError("Request indices must be unique")
    by_id = {r.index: r for r in requests}
    ready = set()
    active = {}
    by_key = {}
    waiters = {}
    records = {}
    events = []
    sequence = 0

    def enqueue(time, priority, kind, index):
        nonlocal sequence
        sequence += 1
        heapq.heappush(events, (time, priority, sequence, kind, index))

    def cached(r):
        count = 0
        for key in r.keys:
            if key not in ready:
                break
            count += 1
        return count * 512

    def finish(index, now):
        rec = records[index]
        rec["done"] = now
        rec["latency"] = now - rec["arrival"]
        rec["miss"] = rec["latency"] > 5000
        rec["state"] = "done"

    def dispatch(index, now):
        r, rec = by_id[index], records[index]
        hit = cached(r)
        rec["dispatch"] = now
        rec["cached_at_dispatch"] = hit
        rec["work"] = r.tokens - hit
        rec["wait"] = now - r.arrival
        rec["state"] = "computing"
        if not rec["work"]:
            finish(index, now)
            return
        nominal = rec["work"] * resolve / 1000
        active[index] = now + nominal
        for key in r.keys:
            by_key.setdefault(key, set()).add(index)
        scale = jitter(r.index) if jitter else multiplier(trace, r.index, seed)
        if not math.isfinite(scale) or scale <= 0:
            raise ValueError("Compute multiplier must be finite and positive")
        enqueue(now + nominal * scale, 0, "complete", index)

    def producer_for(r, hit):
        for j in range(len(r.keys) - 1, hit // 512 - 1, -1):
            candidates = by_key.get(r.keys[j], ())
            if candidates:
                index = min(candidates, key=lambda i: (active[i], i))
                return Producer(index, active[index], (j + 1) * 512)
        return None

    for r in requests:
        enqueue(r.arrival, 2, "arrive", r.index)
    while events:
        now, _, _, kind, index = heapq.heappop(events)
        r = by_id[index]
        if kind == "complete":
            del active[index]
            for key in r.keys:
                ready.add(key)
                members = by_key[key]
                members.remove(index)
                if not members:
                    del by_key[key]
            finish(index, now)
            for waiting in waiters.pop(index, ()):
                if records[waiting]["state"] == "waiting":
                    records[waiting]["producer_done"] = now
                    dispatch(waiting, now)
        elif kind == "timeout":
            rec = records[index]
            if rec["state"] == "waiting":
                rec["timeout"] = True
                dispatch(index, now)
        else:
            hit = cached(r)
            producer = producer_for(r, hit)
            suffix_ms = (
                (r.tokens - producer.reusable_tokens) * resolve / 1000
                if producer
                else 0
            )
            wait = allowed_wait(policy, cap, now, now + 5000, suffix_ms, producer)
            rec = {
                "index": index,
                "arrival": now,
                "input_tokens": r.tokens,
                "initial_cached": hit,
                "state": "new",
                "timeout": False,
                "producer": producer.index if producer else None,
                "producer_forecast": producer.nominal_finish if producer else None,
                "prospective_reuse": producer.reusable_tokens if producer else hit,
                "wait_cap": wait if math.isfinite(wait) else None,
                "wait": 0.0,
            }
            records[index] = rec
            if wait > 0:
                rec["state"] = "waiting"
                waiters.setdefault(producer.index, []).append(index)
                if math.isfinite(wait):
                    enqueue(now + wait, 1, "timeout", index)
            else:
                dispatch(index, now)
    if len(records) != len(requests) or any(
        r["state"] != "done" for r in records.values()
    ):
        raise AssertionError("Every request must complete, including deadline misses")
    return [records[r.index] for r in requests]
