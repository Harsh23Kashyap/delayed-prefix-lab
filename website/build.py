"""Build an allowlisted static app from the frozen numerical outputs."""

import gzip
import hashlib
import html
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "website"
DIST = WEB / "dist"
METHODS = ["immediate", "complete", "fixed", "forecast", "deadline"]
NAMES = [
    "Immediate",
    "Wait-complete",
    "Fixed timeout",
    "Forecast + fixed",
    "Deadline-aware",
]


def text(x, y, value, attrs=""):
    return f'<text x="{x}" y="{y}" {attrs}>{html.escape(str(value))}</text>'


def svg(body, viewbox, label, filename=None):
    if filename:
        figures = ROOT / "figures"
        figures.mkdir(exist_ok=True)
        standalone = body
        for name, color in {
            "ink": "#f1f2ea",
            "muted": "#bfc7b7",
            "accent": "#b9cc92",
            "wait": "#8f9b84",
            "raised": "#333d30",
            "line": "#849375",
        }.items():
            standalone = standalone.replace("var(--" + name + ")", color)
        (figures / filename).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}"><title>{html.escape(label)}</title><style>text{{font:16px sans-serif;fill:#f1f2ea}}.quiet{{fill:#bfc7b7;font-size:14px}}</style><rect width="100%" height="100%" fill="#20251f"/>{standalone}</svg>'
        )
    return f'<svg viewBox="{viewbox}" role="img" aria-label="{html.escape(label)}">{body}</svg>'


def table(headers, rows, caption):
    head = "".join(f'<th scope="col">{html.escape(h)}</th>' for h in headers)
    body = []
    for row in rows:
        cells = []
        for j, value in enumerate(row):
            tag = "th" if j == 0 else "td"
            scope = ' scope="row"' if j == 0 else ""
            cells.append(f"<{tag}{scope}>{html.escape(str(value))}</{tag}>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return (
        "<table><caption>"
        + html.escape(caption)
        + "</caption><thead><tr>"
        + head
        + "</tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table>"
    )


def main():
    DIST.mkdir(exist_ok=True)
    (DIST / "downloads").mkdir(exist_ok=True)
    summary = json.loads((ROOT / "results/summary.json").read_text())
    primary = {
        m: [
            json.loads(line)
            for line in gzip.decompress(
                (ROOT / f"results/primary-{m}.jsonl.gz").read_bytes()
            ).splitlines()
        ]
        for m in METHODS
    }
    by_id = {m: {r["index"]: r for r in rows} for m, rows in primary.items()}
    cases = json.loads((ROOT / "results/display-cases.json").read_text())["cases"]
    for case in cases:
        case["owners"] = {
            m: by_id[m].get(case["policies"][m]["producer"]) for m in METHODS
        }
    data = {
        "summary": summary,
        "secondary": json.loads((ROOT / "results/secondary.json").read_text()),
        "cases": cases,
    }
    script = (
        "window.REPLAY_DATA="
        + json.dumps(data, separators=(",", ":"), allow_nan=False).replace(
            "<", "\\u003c"
        )
        + ";\n"
    )
    (DIST / "data.js").write_text(script)
    content = (
        (WEB / "template.html")
        .read_text()
        .replace("/* STYLES */", (WEB / "style.css").read_text())
        .replace("<!-- EDITOR -->", (WEB / "editor.html").read_text())
    )
    content = content.replace(
        "DATA_VERSION", hashlib.sha256(script.encode()).hexdigest()[:12]
    ).replace(
        "APP_VERSION", hashlib.sha256((WEB / "app.js").read_bytes()).hexdigest()[:12]
    )
    policies = "".join(
        f'<button data-policy="{m}" aria-pressed="{str(m == "deadline").lower()}">{name}</button>'
        for m, name in zip(METHODS, NAMES)
    )
    content = content.replace("<!-- POLICIES -->", policies)
    body = text(0, 28, "Computed tokens", 'class="quiet"') + text(
        600, 28, "Misses", 'class="quiet" text-anchor="end"'
    )
    for i, (m, name) in enumerate(zip(METHODS, NAMES)):
        y = 70 + i * 65
        value = summary["primary"][m]
        fill = "var(--accent)" if m == "deadline" else "var(--wait)"
        body += text(0, y, name) + text(
            600, y, f"{value['deadline_misses']:,}", 'text-anchor="end"'
        )
        body += f'<rect x="0" y="{y + 12}" width="{value["computed_tokens"] / 70000000 * 470}" height="10" rx="3" fill="{fill}"/>'
        body += text(
            485, y + 24, f"{value['computed_tokens'] / 1000000:.2f}M", 'class="quiet"'
        )
    content = content.replace(
        "<!-- ENDPOINT_CHART -->",
        svg(
            body,
            "0 0 630 390",
            "Computed tokens and deadline misses for all five primary policies; exact table follows",
            "primary-work.svg",
        ),
    )
    rows = [
        [
            name,
            f"{summary['primary'][m]['computed_tokens']:,}",
            f"{summary['primary'][m]['deadline_misses']:,}",
            f"{100 * summary['primary'][m]['miss_rate']:.4f}%",
            f"{summary['primary'][m]['p95_latency_ms']:,.2f}ms",
        ]
        for m, name in zip(METHODS, NAMES)
    ]
    content = content.replace(
        "<!-- PRIMARY_TABLE -->",
        table(
            ["Policy", "Work tokens", "Misses", "Miss rate", "p95 logical latency"],
            rows,
            "All primary requests, including late and timed-out requests",
        ),
    )
    wait_rows, wait_body = [], ""
    for i, (m, name) in enumerate(zip(METHODS, NAMES)):
        bins = [0] * 5
        for r in primary[m]:
            w = r["wait"]
            bins[
                0
                if w == 0
                else 1
                if w <= 100
                else 2
                if w <= 400
                else 3
                if w <= 800
                else 4
            ] += 1
        wait_rows.append([name, *bins])
        y = 35 + i * 55
        wait_body += text(0, y, name)
        for j, count in enumerate(bins[1:]):
            x = 165 + j * 108
            wait_body += (
                f'<rect x="{x}" y="{y - 22}" width="92" height="34" rx="4" fill="var(--raised)" stroke="var(--line)"/>'
                + text(x + 46, y + 1, count, 'text-anchor="middle"')
            )
    for j, label in enumerate(["1–100", "101–400", "401–800", ">800ms"]):
        wait_body += text(
            211 + j * 108, 310, label, 'text-anchor="middle" class="quiet"'
        )
    content = content.replace(
        "<!-- WAIT_CHART -->",
        svg(
            wait_body,
            "0 0 640 340",
            "Number of requests in four positive waiting-time bins for each policy",
            "waiting-counts.svg",
        ),
    )
    content = content.replace(
        "<!-- WAIT_TABLE -->",
        table(
            ["Policy", "No wait", "≤100ms", "≤400ms", "≤800ms", ">800ms"],
            wait_rows,
            "Nonoverlapping added-wait bins",
        ),
    )
    intervals, interval_body = [], ""
    x = lambda value: 170 + (value + 0.04) / 0.08 * 400
    interval_body += f'<line x1="{x(0)}" x2="{x(0)}" y1="15" y2="215" stroke="var(--muted)" stroke-dasharray="5 5"/>'
    point = 100 * (
        summary["primary"]["deadline"]["miss_rate"]
        - summary["primary"]["forecast"]["miss_rate"]
    )
    for i, item in enumerate(summary["conditional_bootstrap"]):
        low, high = [100 * v for v in item["intervals"]["miss_rate_delta"]]
        y = 50 + 65 * i
        interval_body += text(0, y + 5, f"{item['block_seconds']}s blocks")
        interval_body += f'<line x1="{x(low)}" x2="{x(high)}" y1="{y}" y2="{y}" stroke="var(--accent)" stroke-width="4"/><circle cx="{x(point)}" cy="{y}" r="6" fill="var(--accent)"/>'
        intervals.append(
            [f"{item['block_seconds']}s", item["blocks"], f"{low:+.5f}", f"{high:+.5f}"]
        )
    for value in [-0.04, 0, 0.04]:
        interval_body += text(
            x(value), 250, f"{value:+.2f}pp", 'text-anchor="middle" class="quiet"'
        )
    content = content.replace(
        "<!-- INTERVAL_CHART -->",
        svg(
            interval_body,
            "0 0 640 280",
            "Miss-rate difference intervals for two, five and ten second blocks, all crossing zero",
            "conditional-intervals.svg",
        ),
    )
    content = content.replace(
        "<!-- INTERVAL_TABLE -->",
        table(
            ["Block width", "Blocks", "95% lower pp", "95% upper pp"],
            intervals,
            "Conditional miss-rate difference intervals",
        ),
    )
    (DIST / "index.html").write_text(content)
    shutil.copy2(WEB / "app.js", DIST / "app.js")
    shutil.copytree(WEB / "fonts", DIST / "fonts", dirs_exist_ok=True)
    (DIST / ".nojekyll").write_text("")
    (DIST / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#20251f"/><path d="M6 7h10v8H6zm10 10h10v8H16zM11 15v6h5" fill="none" stroke="#b9cc92" stroke-width="2"/></svg>'
    )
    for name in ["PROTOCOL.md", "FINDINGS.md", "SOURCE_COVERAGE.md"]:
        shutil.copy2(ROOT / name, DIST / "downloads" / name)
    for name in ["summary.json", "validation.json", "secondary.json"]:
        shutil.copy2(ROOT / "results" / name, DIST / "downloads" / name)
    files = [
        ROOT / name
        for name in [
            "README.md",
            "PROTOCOL.md",
            "FINDINGS.md",
            "SOURCE_COVERAGE.md",
            "LICENSE",
            "DATA_LICENSE.txt",
            "THIRD_PARTY_NOTICES.md",
            "UI-SPEC.md",
            "pyproject.toml",
            "uv.lock",
            "protocol-freeze.sha256",
            "code-before-outcomes.sha256",
        ]
    ]
    for directory, patterns in [
        ("src", ["*.py"]),
        ("scripts", ["*.py"]),
        ("tests", ["*.py"]),
        ("results", ["*.json", "*.gz", "*.sha256"]),
        ("website", ["*.html", "*.css", "*.js", "*.py"]),
    ]:
        for pattern in patterns:
            files.extend((ROOT / directory).glob(pattern))
    files.extend((ROOT / "sources").glob("*manifest.json"))
    files.extend((ROOT / "figures").glob("*.svg"))
    files.extend((WEB / "fonts").rglob("*"))
    with zipfile.ZipFile(
        DIST / "downloads/source.zip", "w", zipfile.ZIP_DEFLATED
    ) as archive:
        for path in sorted(set(files)):
            if not path.is_file():
                continue
            relative = str(path.relative_to(ROOT))
            assert not any(
                part in {"qa", "dist", ".venv", "mooncake", "sglang", "__pycache__"}
                for part in path.relative_to(ROOT).parts
            )
            info = zipfile.ZipInfo(relative, (2026, 11, 28, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())
    print(
        f"Built saved replay with {len(cases)} display cases; source ZIP is explicitly allowlisted"
    )


if __name__ == "__main__":
    main()
