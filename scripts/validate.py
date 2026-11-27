"""Independent source, completion-accounting and metric recount of saved runs."""

import gzip
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def quantile(values, p):
    ordered = sorted(values)
    at = (len(ordered) - 1) * p / 100
    left, right = math.floor(at), math.ceil(at)
    return ordered[left] + (ordered[right] - ordered[left]) * (at - left)


def recount(rows):
    n = len(rows)
    return {
        "requests": n,
        "computed_tokens": sum(r["work"] for r in rows),
        "input_tokens": sum(r["input_tokens"] for r in rows),
        "deadline_misses": sum(r["latency"] > 5000 for r in rows),
        "miss_rate": sum(r["latency"] > 5000 for r in rows) / n,
        "waited": sum(r["wait"] > 0 for r in rows),
        "timeouts": sum(r["timeout"] for r in rows),
        "mean_wait_ms": math.fsum(r["wait"] for r in rows) / n,
        "mean_latency_ms": math.fsum(r["latency"] for r in rows) / n,
        **{
            f"p{p}_latency_ms": quantile([r["latency"] for r in rows], p)
            for p in [50, 95, 99]
        },
    }


def check_run(rows, raw, indices, policy, cap):
    assert [r["index"] for r in rows] == list(indices)
    by_id = {r["index"]: r for r in rows}
    keys = {
        i: [
            tuple(raw[i]["hash_ids"][: j + 1])
            for j in range(raw[i]["input_length"] // 512)
        ]
        for i in indices
    }
    availability = {}
    for row in rows:
        if row["work"] > 0:
            for key in keys[row["index"]]:
                availability[key] = min(availability.get(key, math.inf), row["done"])
    start, end = raw[indices.start]["timestamp"], raw[indices.stop - 1]["timestamp"]
    scale = 1000 * (len(rows) - 1) / 100 / (end - start)

    def cached(i, when):
        count = 0
        for key in keys[i]:
            if availability.get(key, math.inf) > when:
                break
            count += 512
        return count

    for row in rows:
        i = row["index"]
        arrival = (raw[i]["timestamp"] - start) * scale
        assert math.isclose(row["arrival"], arrival, abs_tol=1e-8)
        assert row["input_tokens"] == raw[i]["input_length"]
        assert row["cached_at_dispatch"] == cached(i, row["dispatch"])
        assert row["initial_cached"] == cached(i, arrival)
        assert row["work"] == row["input_tokens"] - row["cached_at_dispatch"]
        assert row["wait"] >= 0 and math.isclose(
            row["dispatch"] - arrival, row["wait"], abs_tol=1e-8
        )
        digest = hashlib.sha256(f"toolagent:{i}:42".encode()).digest()
        factor = [0.5, 1, 2][int.from_bytes(digest[:8], "big") % 3]
        done = row["dispatch"] + row["work"] * 0.5 * factor
        assert math.isclose(row["done"], done, abs_tol=1e-7)
        assert math.isclose(row["latency"], done - arrival, abs_tol=1e-7)
        assert row["miss"] == (row["latency"] > 5000)
        assert row["state"] == "done"
        owner_id = row["producer"]
        if owner_id is not None:
            owner = by_id[owner_id]
            assert owner["dispatch"] <= arrival < owner["done"]
            expected = owner["dispatch"] + owner["work"] * 0.5
            assert math.isclose(row["producer_forecast"], expected, abs_tol=1e-8)
            shared = 0
            for a, b in zip(keys[i], keys[owner_id]):
                if a != b:
                    break
                shared += 512
            assert row["prospective_reuse"] == shared > row["initial_cached"]
        if (
            policy == "immediate"
            or owner_id is None
            or cap == 0
            and policy != "complete"
        ):
            assert row["wait"] == 0
        if row["wait"] > 0:
            owner = by_id[owner_id]
            limit = math.inf
            if policy != "complete":
                limit = cap
            if policy == "deadline":
                suffix = (row["input_tokens"] - row["prospective_reuse"]) * 0.5
                limit = max(0, min(cap, 5000 - suffix))
            if policy in {"forecast", "deadline"}:
                assert max(0, row["producer_forecast"] - arrival) <= limit
            expected_dispatch = min(owner["done"], arrival + limit)
            assert math.isclose(row["dispatch"], expected_dispatch, abs_tol=1e-8)
            assert row["timeout"] == (owner["done"] > arrival + limit)


def compare(actual, expected):
    for key, value in actual.items():
        assert math.isclose(value, expected[key], rel_tol=1e-10, abs_tol=1e-7), (
            key,
            value,
            expected[key],
        )


def main():
    manifest = json.loads((ROOT / "sources/mooncake-manifest.json").read_text())
    raw = None
    for item in manifest["files"]:
        path = ROOT / item["local"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
        if "toolagent_trace" in item["path"]:
            raw = [json.loads(line) for line in path.read_text().splitlines()]
    assert len(raw) == 23608
    development = json.loads((ROOT / "results/development.json").read_text())
    runs = json.loads(
        gzip.decompress((ROOT / "results/development-records.json.gz").read_bytes())
    )
    boundary = int(0.3 * len(raw))
    checked = 0
    for name, rows in runs.items():
        policy, cap = name.split(":")
        check_run(rows, raw, range(boundary), policy, int(cap))
        measured = recount(rows)
        compare(
            measured,
            development["development"][policy]
            if policy == "immediate"
            else development["development"][policy][cap],
        )
        checked += len(rows)
    choices = {}
    ceiling = development["development"]["immediate"]["miss_rate"] + 0.02
    for policy in ["fixed", "forecast", "deadline"]:
        feasible = [
            (m["computed_tokens"], m["p95_latency_ms"], int(c))
            for c, m in development["development"][policy].items()
            if m["miss_rate"] <= ceiling
        ]
        choices[policy] = min(feasible)[2]
    assert choices == development["selected_caps_ms"]
    summary = json.loads((ROOT / "results/summary.json").read_text())
    recounted = {}
    for policy in ["immediate", "complete", "fixed", "forecast", "deadline"]:
        rows = [
            json.loads(line)
            for line in gzip.decompress(
                (ROOT / f"results/primary-{policy}.jsonl.gz").read_bytes()
            ).splitlines()
        ]
        check_run(rows, raw, range(boundary, len(raw)), policy, choices.get(policy, 0))
        recounted[policy] = recount(rows)
        compare(recounted[policy], summary["primary"][policy])
        checked += len(rows)
    base, control, extension = (
        recounted[p] for p in ["immediate", "forecast", "deadline"]
    )
    saved = base["computed_tokens"] - control["computed_tokens"]
    retained = (
        (base["computed_tokens"] - extension["computed_tokens"]) / saved
        if saved > 0
        else None
    )
    conditions = {
        "miss_reduction_1pp": control["miss_rate"] - extension["miss_rate"] >= 0.01,
        "retained_savings_95_percent": retained is not None and retained >= 0.95,
        "p95_within_105_percent": extension["p95_latency_ms"]
        <= 1.05 * control["p95_latency_ms"],
    }
    assert conditions == summary["success_conditions"]
    assert all(conditions.values()) == summary["primary_success"]
    assert summary["selected_caps_ms"] == choices
    for file in [
        "protocol-freeze.sha256",
        "code-before-outcomes.sha256",
        "results/selection-freeze.sha256",
    ]:
        for line in (ROOT / file).read_text().splitlines():
            expected, relative = line.split(None, 1)
            assert (
                hashlib.sha256((ROOT / relative.strip()).read_bytes()).hexdigest()
                == expected
            )
    report = {
        "status": "pass",
        "records_checked": checked,
        "development_candidates": len(runs),
        "primary_policies": 5,
        "source_files_checked": len(manifest["files"]),
        "checked": [
            "whole split index ranges",
            "source hashes",
            "full-prefix availability at arrival/dispatch",
            "hidden jitter completion arithmetic",
            "producer activity/forecast/prefix",
            "wait and timeout rules",
            "all development/primary metrics",
            "development cap selection",
            "primary combined success rule",
            "protocol/code/selection freezes",
        ],
        "limits": [
            "Does not independently recount secondary-scenario metrics or bootstrap intervals.",
            "Independent event replay is tested on small exact/random traces; full-record checks recount saved accounting rather than repeat a second whole production replay.",
        ],
    }
    (ROOT / "results/validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
