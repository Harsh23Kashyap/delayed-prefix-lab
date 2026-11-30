"""Verify input encoding against all pinned metadata, without model execution."""

import argparse
import hashlib
import json
from pathlib import Path

from trace_adapter import encode_block, encode_request


def verify(root):
    manifest = json.loads((root / "sources/mooncake-manifest.json").read_text())
    report = {"scope": "Complete metadata adapter validation; no serving run or policy comparison",
              "context_limit": 40960, "fixture_output_length": 1,
              "page_size": 512, "traces": []}
    directory = Path(__file__).resolve().parent
    report["source_sha256"] = {
        name: hashlib.sha256((directory / name).read_bytes()).hexdigest()
        for name in ["trace_adapter.py", "verify_trace_adapter.py"]
    }
    for item in manifest["files"]:
        if not item["path"].endswith(".jsonl"):
            continue
        raw = (root / item["local"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == item["sha256"]
        rows = [json.loads(line) for line in raw.splitlines()]
        ids = {identifier for row in rows for identifier in row["hash_ids"]}
        codes = set()
        # Decode independently using the declared vocabulary and radix. Check
        # actual full pages, not merely the encoder's claimed identifiers.
        for identifier in ids:
            page = encode_block(identifier)
            assert len(page) == 512
            assert all(isinstance(t, int) and 1024 <= t < 151936 for t in page)
            pair = tuple(page[:2])
            assert all(tuple(page[k:k + 2]) == pair for k in range(0, 512, 2))
            decoded = (pair[0] - 1024) * (151936 - 1024) + pair[1] - 1024
            assert decoded == identifier
            assert pair not in codes
            codes.add(pair)
        accepted = excluded = verified_pages = 0
        for index, row in enumerate(rows):
            result = encode_request(row, index, context_limit=40960)
            if row["input_length"] + 1 > 40960:
                assert result["status"] == "excluded_context"
                assert "token_ids" not in result
                excluded += 1
                continue
            assert result["status"] == "encoded"
            tokens = result["token_ids"]
            assert len(tokens) == row["input_length"]
            decoded = []
            for k in range(len(tokens) // 512):
                a, b = tokens[k * 512:k * 512 + 2]
                decoded.append((a - 1024) * (151936 - 1024) + b - 1024)
            assert decoded == row["hash_ids"][:len(tokens) // 512]
            # Tail marker is disjoint from all full-block code tokens. A tail
            # contributes no complete page; no claim about short-prefix identity.
            tail = tokens[(len(tokens) // 512) * 512:]
            assert not tail or tail[0] == 1
            assert all(0 <= t < 151936 for t in tail)
            verified_pages += len(decoded)
            accepted += 1
        report["traces"].append({"path": item["path"], "sha256": item["sha256"],
                                 "rows": len(rows), "distinct_identifiers_checked": len(ids),
                                 "encoded_requests_checked": accepted,
                                 "context_exclusions_checked": excluded,
                                 "full_pages_decoded": verified_pages})
    report["status"] = "pass"
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    root = Path(__file__).resolve().parents[2]
    result = verify(root)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
