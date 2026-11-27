"""Small list-based oracle; independent event and policy implementation."""

import math


def reference(requests, policy, cap, resolve, factors):
    data = {r.index: r for r in requests}
    calendar = [(r.arrival, 2, j, "arrival", r.index) for j, r in enumerate(requests)]
    serial = len(calendar)
    completed_prefixes = []
    running = {}
    pending = {}
    rows = {}

    def schedule(t, priority, kind, i):
        nonlocal serial
        calendar.append((t, priority, serial, kind, i))
        serial += 1

    def hit(r):
        n = 0
        for key in r.keys:
            if not any(key in p for p in completed_prefixes):
                break
            n += 512
        return n

    def start(i, t):
        r = data[i]
        n = r.tokens - hit(r)
        rows[i].update(work=n, dispatch=t, wait=t - r.arrival)
        if n == 0:
            rows[i]["done"] = t
        else:
            running[i] = (t + n * resolve / 1000, r.keys)
            schedule(t + n * resolve / 1000 * factors[i], 0, "done", i)

    while calendar:
        event = min(calendar)
        calendar.remove(event)
        t, _, _, kind, i = event
        r = data[i]
        if kind == "done":
            completed_prefixes.append(r.keys)
            del running[i]
            rows[i]["done"] = t
            for child, owner in list(pending.items()):
                if owner == i:
                    del pending[child]
                    start(child, t)
        elif kind == "expire":
            if i in pending:
                del pending[i]
                rows[i]["timeout"] = True
                start(i, t)
        else:
            current = hit(r)
            choices = []
            for owner, (forecast, keys) in running.items():
                shared = 0
                for left, right in zip(r.keys, keys):
                    if left != right:
                        break
                    shared += 512
                if shared > current:
                    choices.append((-shared, forecast, owner))
            choice = min(choices) if choices else None
            wait = 0
            rows[i] = {"index": i, "arrival": t, "timeout": False}
            if choice:
                negative_shared, forecast, owner = choice
                if policy == "complete":
                    wait = math.inf
                elif policy == "fixed":
                    wait = cap
                elif policy in {"forecast", "deadline"}:
                    limit = cap
                    if policy == "deadline":
                        tail = (r.tokens + negative_shared) * resolve / 1000
                        limit = max(0, min(cap, r.arrival + 5000 - t - tail))
                    if max(0, forecast - t) <= limit:
                        wait = limit
            if wait:
                pending[i] = owner
                if math.isfinite(wait):
                    schedule(t + wait, 1, "expire", i)
            else:
                start(i, t)
    for row in rows.values():
        row["latency"] = row["done"] - row["arrival"]
        row["miss"] = row["latency"] > 5000
    return [rows[r.index] for r in requests]
