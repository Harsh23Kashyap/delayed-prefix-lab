# Source coverage

Reading and acquisition completed 28 November 2026, before outcome scoring.

| Source | Coverage | Use |
|---|---|---|
| Strata OSDI26 PDF | All 1,120 extracted layout-text lines through references EOF; 17 PDF pages including cover, 16 paper pages | Central method/scope |
| Strata Algorithm1 and Figures12–15 | Actual page images inspected separately | Existing deferral, batch fairness and delay-hit simulation boundaries |
| Mooncake FAST25 README | Entire file to EOF, exact pinned hash in manifest | Trace schema, 512-token blocks, workload counts/privacy |
| All three Mooncake traces | Every JSONL record parsed and schema/chronology/hash-count checked | Real anonymous arrivals, lengths and prefix IDs |
| SGLang README and simulator README/examples/pyproject | All acquired text read to EOF | Runtime feasibility and current-version limitations |
| Current SGLang schedule_policy.py | Lines 589–653, _compute_prefix_matches, semantically read; function inventory elsewhere | Existing prefix deferral; not a full source read |
| Current cache_controller.py | Acquired; no full semantic read claimed | Explicit exclusion from complete coverage |

The source paper used SGLang 0.4.5. Current main is pinned at 250497026598d2e40312c5e875cc336d25414e9a and includes additional scheduling features; it is not the paper artifact. The maintained full simulator needs a matching SGLang runtime, model configurations and calibrated predictor data. This bounded component study implements neither that runtime nor its hardware predictions.

Mooncake commit 6fa7713ca08891c261babb20f000675a86277730 contains 23,608 Tool-Agent, 12,031 Conversation and 3,993 Synthetic rows. Each row has exactly timestamp, input_length, output_length, hash_ids. All traces are chronological and every hash count equals ceil(input_length/512). The public release is explicitly anonymized simulation metadata. Raw downloaded copies, source clones and reading PDFs remain local; source URLs, hashes and own derived numerical results are public.
