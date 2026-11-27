"""Freeze development choices before replaying the primary test window."""

import argparse
import gzip
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.replay import replay, requests_from_rows

CAPS = [0, 25, 50, 100, 200, 400, 800]
POLICIES = ["immediate", "complete", "fixed", "forecast", "deadline"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def inputs():
    manifest = json.loads((ROOT / "sources/mooncake-manifest.json").read_text())
    traces = {}
    for item in manifest["files"]:
        if not item["path"].endswith(".jsonl"):
            continue
        path = ROOT / item["local"]
        if digest(path) != item["sha256"]:
            raise ValueError("Raw trace hash differs from frozen source")
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        previous = -1
        for row in rows:
            assert set(row) == {
                "timestamp",
                "input_length",
                "output_length",
                "hash_ids",
            }
            assert (
                row["timestamp"] >= previous
                and row["input_length"] > 0
                and row["output_length"] >= 0
            )
            assert len(row["hash_ids"]) == math.ceil(row["input_length"] / 512)
            assert all(isinstance(h, int) for h in row["hash_ids"])
            previous = row["timestamp"]
        name = item["path"].split("/")[-1].split("_")[0]
        traces[name] = rows
    assert {k: len(v) for k, v in traces.items()} == {
        "toolagent": 23608,
        "conversation": 12031,
        "synthetic": 3993,
    }
    return traces


def metrics(rows):
    latency = np.array([r["latency"] for r in rows])
    return {
        "requests": len(rows),
        "computed_tokens": sum(r["work"] for r in rows),
        "input_tokens": sum(r["input_tokens"] for r in rows),
        "deadline_misses": sum(r["miss"] for r in rows),
        "miss_rate": sum(r["miss"] for r in rows) / len(rows),
        "waited": sum(r["wait"] > 0 for r in rows),
        "timeouts": sum(r["timeout"] for r in rows),
        "mean_wait_ms": sum(r["wait"] for r in rows) / len(rows),
        "mean_latency_ms": float(np.mean(latency)),
        **{f"p{p}_latency_ms": float(np.percentile(latency, p)) for p in [50, 95, 99]},
    }


def selected_caps(dev):
    chosen = {}
    ceiling = dev["immediate"]["miss_rate"] + 0.02
    for policy in ["fixed", "forecast", "deadline"]:
        feasible = [
            (m, int(cap)) for cap, m in dev[policy].items() if m["miss_rate"] <= ceiling
        ]
        chosen[policy] = min(
            feasible,
            key=lambda x: (x[0]["computed_tokens"], x[0]["p95_latency_ms"], x[1]),
        )[1]
    return chosen


def paired_intervals(records, width_seconds):
    left, right = records["forecast"], records["deadline"]
    block_ids = np.array([int(r["arrival"] // (width_seconds * 1000)) for r in left])
    groups = [np.flatnonzero(block_ids == b) for b in np.unique(block_ids)]
    miss_left = np.array([r["miss"] for r in left], dtype=float)
    miss_right = np.array([r["miss"] for r in right], dtype=float)
    work_left = np.array([r["work"] for r in left], dtype=float)
    work_right = np.array([r["work"] for r in right], dtype=float)
    latency_left = np.array([r["latency"] for r in left])
    latency_right = np.array([r["latency"] for r in right])
    rng = np.random.default_rng(2718)
    draws = []
    for _ in range(1000):
        take = np.concatenate(
            [groups[i] for i in rng.integers(0, len(groups), len(groups))]
        )
        draws.append(
            [
                float((miss_right[take] - miss_left[take]).mean()),
                float((work_right[take] - work_left[take]).mean()),
                float(
                    np.percentile(latency_right[take], 95)
                    - np.percentile(latency_left[take], 95)
                ),
            ]
        )
    intervals = np.percentile(draws, [2.5, 97.5], axis=0).T.tolist()
    return {
        "block_seconds": width_seconds,
        "blocks": len(groups),
        "draws": 1000,
        "undefined_draws": 0,
        "intervals": dict(
            zip(
                ["miss_rate_delta", "mean_work_delta", "p95_latency_delta_ms"],
                intervals,
            )
        ),
        "scope": "Conditional descriptive resampling of saved event outcomes; dependencies can cross blocks. No production independence or significance claim.",
    }


def development(traces):
    boundary = int(0.3 * len(traces["toolagent"]))
    requests = requests_from_rows(traces["toolagent"], range(boundary), 100)
    runs = {"immediate:0": replay(requests, "immediate")}
    result = {"immediate": metrics(runs["immediate:0"])}
    for policy in ["fixed", "forecast", "deadline"]:
        result[policy] = {}
        for cap in CAPS:
            rows = replay(requests, policy, cap)
            runs[f"{policy}:{cap}"] = rows
            result[policy][str(cap)] = metrics(rows)
    (ROOT / "results/development-records.json.gz").write_bytes(
        gzip.compress(
            json.dumps(runs, separators=(",", ":"), allow_nan=False).encode(), mtime=0
        )
    )
    selected = selected_caps(result)
    output = {
        "source_manifest_sha256": digest(ROOT / "sources/mooncake-manifest.json"),
        "protocol_sha256": digest(ROOT / "PROTOCOL.md"),
        "simulator_sha256": digest(ROOT / "src/replay.py"),
        "study_sha256": digest(Path(__file__)),
        "dev_original_indices": [0, boundary - 1],
        "test_original_indices": [boundary, len(traces["toolagent"]) - 1],
        "selection_rule": "Minimum work within Immediate miss rate +0.02; ties p95 then lower cap",
        "selected_caps_ms": selected,
        "development": result,
    }
    path = ROOT / "results/development.json"
    save(path, output)
    (ROOT / "results/selection-freeze.sha256").write_text(
        f"{digest(path)}  results/development.json\n"
    )
    print("Development selection saved and hashed; test has not run", selected)


def test(traces):
    selection_path = ROOT / "results/development.json"
    expected = (ROOT / "results/selection-freeze.sha256").read_text().split()[0]
    assert digest(selection_path) == expected
    selection = json.loads(selection_path.read_text())
    for key, path in [
        ("protocol_sha256", ROOT / "PROTOCOL.md"),
        ("simulator_sha256", ROOT / "src/replay.py"),
        ("study_sha256", Path(__file__)),
    ]:
        assert selection[key] == digest(path), f"Frozen {key} changed after development"
    caps = selection["selected_caps_ms"]
    boundary = selection["test_original_indices"][0]
    requests = requests_from_rows(
        traces["toolagent"], range(boundary, len(traces["toolagent"])), 100
    )
    primary = {
        policy: replay(requests, policy, caps.get(policy, 0)) for policy in POLICIES
    }
    summaries = {policy: metrics(rows) for policy, rows in primary.items()}
    baseline, control, extension = (
        summaries[p] for p in ["immediate", "forecast", "deadline"]
    )
    control_savings = baseline["computed_tokens"] - control["computed_tokens"]
    extension_savings = baseline["computed_tokens"] - extension["computed_tokens"]
    retained = extension_savings / control_savings if control_savings > 0 else None
    conditions = {
        "miss_reduction_1pp": control["miss_rate"] - extension["miss_rate"] >= 0.01,
        "retained_savings_95_percent": retained is not None and retained >= 0.95,
        "p95_within_105_percent": extension["p95_latency_ms"]
        <= 1.05 * control["p95_latency_ms"],
    }
    for name, rows in primary.items():
        payload = "".join(
            json.dumps(r, separators=(",", ":"), allow_nan=False) + "\n" for r in rows
        ).encode()
        (ROOT / f"results/primary-{name}.jsonl.gz").write_bytes(
            gzip.compress(payload, mtime=0)
        )
    secondary = []
    for name, raw in traces.items():
        indices = range(boundary, len(raw)) if name == "toolagent" else range(len(raw))
        for rate in [1, 10, 100]:
            for resolve in [100, 500, 1000]:
                if name == "toolagent" and rate == 100 and resolve == 500:
                    continue
                reqs = requests_from_rows(raw, indices, rate)
                secondary.append(
                    {
                        "trace": name,
                        "rate": rate,
                        "resolve": resolve,
                        "seed": 42,
                        "metrics": {
                            p: metrics(
                                replay(
                                    reqs, p, caps.get(p, 0), resolve=resolve, trace=name
                                )
                            )
                            for p in POLICIES
                        },
                    }
                )
    for seed in [7, 123]:
        secondary.append(
            {
                "trace": "toolagent",
                "rate": 100,
                "resolve": 500,
                "seed": seed,
                "metrics": {
                    p: metrics(replay(requests, p, caps.get(p, 0), seed=seed))
                    for p in POLICIES
                },
            }
        )
    save(ROOT / "results/secondary.json", secondary)
    summary = {
        "scope": "CPU delayed-prefix visibility model on real anonymous trace metadata; not GPU/system performance",
        "primary_scenario": {
            "trace": "toolagent",
            "rate": 100,
            "resolve_ms_per_1000": 500,
            "seed": 42,
            "deadline_ms": 5000,
        },
        "selected_caps_ms": caps,
        "primary": summaries,
        "control_savings_tokens": control_savings,
        "extension_savings_tokens": extension_savings,
        "retained_savings_ratio": retained,
        "success_conditions": conditions,
        "primary_success": all(conditions.values()),
        "conditional_bootstrap": [
            paired_intervals(primary, width) for width in [2, 5, 10]
        ],
        "selection_sha256": expected,
        "source_manifest_sha256": selection["source_manifest_sha256"],
    }
    save(ROOT / "results/summary.json", summary)
    differing = [
        i
        for i, (a, b) in enumerate(zip(primary["forecast"], primary["deadline"]))
        if a["work"] != b["work"] or a["miss"] != b["miss"]
    ]
    hashed = lambda i: hashlib.sha256(
        f"display:{primary['immediate'][i]['index']}".encode()
    ).hexdigest()
    display = set(sorted(range(len(requests)), key=hashed)[:120])
    for category in ["fix", "regression", "other"]:
        matches = [
            i
            for i in differing
            if (
                (primary["forecast"][i]["miss"] and not primary["deadline"][i]["miss"])
                if category == "fix"
                else (
                    (
                        not primary["forecast"][i]["miss"]
                        and primary["deadline"][i]["miss"]
                    )
                    if category == "regression"
                    else primary["forecast"][i]["miss"]
                    == primary["deadline"][i]["miss"]
                )
            )
        ]
        display.update(sorted(matches, key=hashed)[:24])
    cases = [
        {
            "index": requests[i].index,
            "blocks": len(requests[i].keys),
            "policies": {p: primary[p][i] for p in POLICIES},
        }
        for i in sorted(display, key=lambda i: requests[i].index)
    ]
    save(
        ROOT / "results/display-cases.json",
        {
            "selection": "120 hash-selected requests plus up to24 hash-selected fixes/regressions/other work changes each",
            "cases": cases,
        },
    )
    print(
        "Primary test and secondary scenarios saved",
        summary["primary_success"],
        summaries,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["development", "test"], required=True)
    args = parser.parse_args()
    started = time.perf_counter()
    traces = inputs()
    if args.stage == "development":
        development(traces)
    else:
        test(traces)
    print(
        f"CPU analysis wall time: {time.perf_counter() - started:.3f}s; not model/GPU latency"
    )
