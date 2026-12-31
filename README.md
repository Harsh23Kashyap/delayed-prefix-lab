# Delayed Prefix Lab

[Original study website](https://harsh23kashyap.github.io/delayed-prefix-lab/) · [Interactive review](https://harsh23kashyap.github.io/delayed-prefix-lab/upgraded/)

A CPU trace study of waiting for an in-flight shared prefix, motivated by [Strata](https://www.usenix.org/conference/osdi26/presentation/xie-zhiqiang). The deadline-aware extension **failed its frozen primary rule**: one fewer logical deadline miss, but only 88.50% of the control's computed-token savings retained against a required 95%. The p95 condition passed. All results are saved simulation outputs over real anonymized Mooncake trace metadata.

The study models delayed cache visibility and independently implements a deferral component. Strata already has shared-prefix deferral and starvation protection. This does not reproduce its GPU I/O, complete scheduler or production performance.

## Reproduce


For the commands below, first use the isolated research checkout described in the [reproduction guide](presentation/REPRODUCING.md). This branch also contains maintained website and publishing changes.

```sh
uv sync --frozen
uv run python scripts/acquire.py
uv run pytest -q
uv run python scripts/validate.py
python3 website/build.py
python3 -m http.server 8815 --directory website/dist
```

Saved results and freeze hashes are versioned. To rerun the experiment, run `uv run python scripts/study.py --stage development`, verify/save the development selection, then run `uv run python scripts/study.py --stage test`. The stage boundary prevents selecting caps on held-out outcomes. A fresh run must preserve the protocol/code hashes and all negative results.

- [Protocol](PROTOCOL.md), [findings](FINDINGS.md), [source reading coverage](SOURCE_COVERAGE.md)
- [Numerical summary](results/summary.json), [all secondary scenarios](results/secondary.json), [independent validation](results/validation.json)
- The five compressed primary logs retain every request, including late requests and timeouts. Development logs retain all 22 candidate runs.

There is no model, paid API, raw request text or real action execution. Numerical timing is produced by an explicit model; CPU analysis wall time is reported separately. Own implementation: MIT. Mooncake source: Apache-2.0 with attribution. Fonts: OFL. No faculty/institution endorsement is implied.
