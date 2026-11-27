# Findings

## The deadline extension missed its target

All 16,526 held-out Tool-Agent requests remain in the denominator. The primary model uses 100 arrivals/second, 500ms nominal resolution per 1,000 uncached tokens, hidden request-specific 0.5/1/2 multipliers and a 5,000ms logical prefill deadline. Development selected an 800ms maximum cap for all three tunable policies.

| Policy | Computed tokens | Deadline misses | Miss rate | p95 logical latency |
|---|---:|---:|---:|---:|
| Immediate | 67,790,705 | 1,951 | 11.8056% | 11,762ms |
| Wait-complete | 59,210,609 | 1,920 | 11.6181% | 11,474ms |
| Fixed timeout | 67,125,105 | 1,941 | 11.7451% | 11,760.5ms |
| Forecast/fixed timeout | 67,385,713 | 1,946 | 11.7754% | 11,753.6875ms |
| Deadline-aware | 67,432,305 | 1,945 | 11.7693% | 11,753.6875ms |

The primary comparison is deadline-aware versus forecast/fixed timeout, which exposes the same nominal producer forecast. The extension produces one fewer late request, a 0.00605 percentage-point reduction against a required one point. It saves 358,400 computed tokens versus Immediate, compared with the control's 404,992: only 88.50% retained, below 95%. Its p95 matches the control and passes the third condition. The combined primary claim fails.

The extension waits on 155 requests rather than 202, and times out on 97 rather than 133. Mean waiting drops from 7.795ms to 5.797ms. Those small changes do not satisfy the frozen practical target. The uncapped component saves much more work in this model, but its mean added wait is 273.5ms. It is not the full Strata scheduler or a deployment recommendation.

## Uncertainty and sensitivity

The primary two-second block resampling interval for extension-minus-control miss rate is −0.02445 to +0.01228 percentage points and includes zero. Mean per-request work difference is +2.819 tokens, with interval −0.06094 to +6.36436. The p95 latency difference interval is −62.56 to +56.47ms. Five- and ten-second block sensitivities are retained alongside the two-second result. They resample saved outcomes without resimulating interference; dependencies extend across blocks, so they are descriptive context rather than independent-production or significance evidence.

Twenty-six additional rate/resolve/trace settings and two seed checks are saved. They are secondary; no favorable setting replaces the failed Tool-Agent primary. Conversation and Synthetic use full traces with the original development choices unchanged. Their arrival schedules are rescaled real metadata, not measurements of a new production system.

## What was validated

Eleven tests include hand-computed reuse/timeout cases, full-prefix identity, partial blocks, equal-time event order, hidden-completion policy inputs and requests that finish after their deadline. A separate list-based oracle checks complete event outcomes on 90 randomized policy/cap replays, plus the exact fixtures.

A separate validator, without importing the production simulator or metric functions, checks 238,434 saved development/primary records. It reconstructs prefix availability from producer completions, verifies work/wait/hidden-jitter arithmetic and producer activity/forecasts, recounts every metric, reselects development caps and checks the combined primary claim. Source, protocol, implementation and development-selection hashes verify. It does not independently recount secondary metrics or bootstrap intervals.

The CPU analysis took 2.607s for development and 25.280s for test, secondary runs, intervals and serialization on this machine. These wall times are not simulated prefill latency or GPU throughput.

## Boundaries that change interpretation

The unlimited cache and unlimited overlapping compute jobs deliberately isolate delayed visibility. There is no finite worker queue, cache eviction, GPU batch, decode stage, PCIe traffic, energy measurement or calibrated hardware cost model. Only complete 512-token blocks are reusable; final partial blocks always incur work. Request text and tokens are absent from the source. Nominal forecasts may be wrong because the simulated jitter is hidden, not because a measured GPU predictor was trained.

The original paper already implements transient prefix deferral and describes fairness/SLO-aware scheduling as future work. This application tests one narrow deadline heuristic under explicit assumptions. A useful next study would add a calibrated finite-resource service model, validate it against real serving measurements, and use fresh traffic for policy selection. That experiment has not been performed.
