# Delayed Prefix Lab: frozen CPU trace study

Frozen before replay outcomes, 28 November 2026.

## Research question and source boundary

Strata already defers requests that share an in-flight prefix and already includes starvation protection. This study does not claim either as a new mechanism. It implements an independently written delayed-prefix component model, motivated by sections 4.3.1 and 5.3.4, then tests whether a request deadline can limit deferral without losing most of its work savings. The paper explicitly identifies SLO-aware scheduling as future work.

This is a trace-driven CPU simulation. It does not reproduce GPU-assisted I/O, PCIe, batch formation, decode overlap, capacity eviction, scheduler throughput, production TTFT, or the complete Strata/SGLang implementation. A logical completion time is a model outcome, not a hardware measurement. Current SGLang main is newer than the paper's v0.4.5; focused source reading informs the mechanism but is not code parity.

## Inputs and split

Pin the Apache-2.0 Mooncake FAST'25 release at `6fa7713ca08891c261babb20f000675a86277730`. Preserve the three exact trace hashes in `sources/mooncake-manifest.json`. Parse every row and validate chronological timestamps, positive input lengths, nonnegative outputs and exactly ceil(input_length/512) block hashes. The released data are anonymized metadata, without request text.

Primary workload: all 23,608 Tool-Agent requests. The first floor(0.30*N) rows are development and the remaining rows are test. Windows begin with empty caches and no active work. No test outcomes select policy parameters. Conversation and Synthetic are secondary whole-trace checks with the primary development selections unchanged. They must not replace the primary result.

Within each window, preserve timestamp spacing and order, scaling its span so (N-1)/span equals the chosen mean arrival rate. Primary: 100 requests/second and 500 ms per 1,000 uncached tokens. Secondary rates: 1, 10 and 100; secondary resolve constants: 100, 500 and 1,000 ms per 1,000 tokens. The native timestamp spacing may be shown separately. Output lengths are retained as metadata and are not modeled.

## Explicit model

The cache is unlimited. Only complete 512-token blocks are reusable; a final partial block is always computed. Prefix keys include the complete preceding hash sequence, so a lone reused block ID cannot establish a prefix match. Blocks become available together when a request's remaining prefill completes. Independent jobs can overlap without a worker limit. This isolates delayed visibility; it omits resource contention and must not imply a throughput gain.

For request i, nominal compute duration is uncached_tokens * resolve_ms_per_1000 / 1000. A deterministic SHA256 draw of trace name, original row index and seed selects multiplier 0.5, 1 or 2 with equal probability. The actual multiplier is hidden from policy decisions. Seed 42 is primary; 7 and 123 are secondary stability checks. Every policy receives the same request-specific multiplier. The model distribution is an explicit scenario assumption, not measured GPU noise.

At arrival, policies may inspect ready prefix length, active producer prefixes, each producer's start time and nominal predicted completion, and the request's fixed deadline. They cannot inspect a future arrival, producer's actual completion or hidden multiplier. A prediction already in the past is clamped to the current time, retaining the forecasting error rather than using the hidden completion. Select the producer with the longest additional matching prefix; break ties by nominal finish then producer ID. A request waits at most once. A completion releases waiters; a timeout dispatches the waiter using whatever prefix is then ready. Completion events precede timeout/arrival events at equal timestamps; arrivals retain original row order.

No request is canceled or dropped at its deadline: even a late producer/waiter completes and contributes a deadline miss. A fixed 5,000 ms per-request logical prefill deadline is measured from arrival. It is a modeled deadline, not an externally measured service contract.

## Policies and fair controls

1. Immediate: dispatch using only ready blocks.
2. Wait-complete: wait for the selected active producer without a cap, then dispatch. This is a paper-inspired deferral component, not the complete Strata scheduler.
3. Fixed timeout: wait for an active producer up to a common cap, regardless of the forecast.
4. Forecast plus fixed timeout: wait only if the producer's nominal forecast lies within the cap. This supplies the same forecast information as the extension and is the primary control.
5. Deadline-aware timeout: shorten that same cap to the remaining deadline minus nominal computation of the unmatched suffix. The prospective reusable length is the selected producer’s matching complete-prefix length, including any currently ready blocks. Suffix tokens equal input_length minus that length; the final partial block is included in suffix work. In milliseconds, effective_cap = max(0, min(selected_cap, deadline - now - suffix_tokens * resolve_ms_per_1000 / 1000)), and forecast_wait = max(0, producer_nominal_finish - now). Wait only if the producer's forecast fits within that shortened cap. If there is no positive time or additional reusable full block, dispatch immediately.

Caps are [0,25,50,100,200,400,800] ms. Each tunable policy selects its development cap independently: among caps whose deadline miss rate is at most Immediate +2 percentage points, minimize computed tokens; break ties by p95 logical latency, then smaller cap. Cap zero reproduces Immediate and is always feasible. Selection is saved and hashed before primary test replay. All methods use the same cache, event ordering, deadline, jitter and trace; the primary comparison isolates deadline adaptation from access to a forecast.

## Frozen primary success rule

Compare deadline-aware with development-selected forecast/fixed timeout on untouched Tool-Agent test rows at the primary scenario and seed. All conditions must pass:

- At least 1 percentage point fewer logical deadline misses.
- At least 95% of the primary control's computed-token savings over Immediate retained. If that control saves no tokens, this condition is undefined and the combined claim fails.
- p95 logical prefill latency at most 1.05 times the control.

Report counts, totals, savings, mean/p50/p95/p99 latency, waits/timeouts and both methods' parameters even if the rule fails. Do not tune after test, discard difficult requests or promote a favorable secondary scenario to primary.

## Uncertainty, validation and application

Use 1,000 paired bootstrap draws of contiguous two-second arrival blocks for primary differences, seed 2718. These intervals describe saved simulated outcomes conditional on this event replay; they do not resimulate interference after reordered arrivals or imply production uncertainty. Preserve undefined draws. Report prespecified five- and ten-second block-width sensitivities alongside the primary two-second interval, without selecting the most favorable width.

Before scoring, test exact toy traces with hand-computed cache/work/timeout outcomes, hidden-completion access, partial block handling and equal-time order. Write an independent small reference replay without importing the production simulator and compare complete event outcomes. A separate validator must recount saved per-request metrics, hashes, splits, selection and the combined success rule.

The application should animate real selected event records, expose waiting versus duplicated work and show both fixes and regressions. Synthetic what-if controls must be labelled separately from frozen results. Charts use every evaluated row, with exact tables and downloadable numerical evidence. Publish own code and derived metadata; exclude raw source clones, papers, local caches, correspondence, resume and private quality harnesses. No live model or paid service is required.
