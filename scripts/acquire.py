"""Acquire the three pinned anonymized Mooncake traces."""

import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    manifest = json.loads((ROOT / "sources/mooncake-manifest.json").read_text())
    for item in manifest["files"]:
        path = ROOT / item["local"]
        if not path.exists():
            url = f"https://raw.githubusercontent.com/{manifest['repository']}/{manifest['revision']}/{item['path']}"
            with urllib.request.urlopen(url, timeout=60) as response:
                payload = response.read(item["bytes"] + 1)
            if (
                len(payload) != item["bytes"]
                or hashlib.sha256(payload).hexdigest() != item["sha256"]
            ):
                raise ValueError(f"Pinned source mismatch: {item['path']}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Source hash mismatch: {path.name}")
    print("Pinned traces and source licence verified")


if __name__ == "__main__":
    main()
