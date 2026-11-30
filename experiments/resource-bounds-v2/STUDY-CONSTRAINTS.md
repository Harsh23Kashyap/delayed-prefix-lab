# Resource-bound upgrade: decision constraints

Unregistered, unrun. Choose the final protocol after the upstream CPU smoke test succeeds or its failure is concretely diagnosed. Original negative results remain fixed.

## Strong reference before new heuristics
Use the maintained SGLang scheduler/cache simulator if feasible. A finite-capacity FCFS/control must rematch available prefixes at actual admission, not commit to arrival-time cache misses. Report admission/queue delay separately from explicit producer/prefetch waiting. Otherwise the comparison can credit a waiting heuristic for reuse that ordinary queueing already provides.

## Prediction and workload boundaries
Maintained smoke fixtures use dummy Qwen3 configuration, not model weights. Their replay latency table is authored, not calibrated hardware measurement. A predicted platform name never establishes that the named hardware was measured here. No TTFT, throughput, bandwidth or energy improvement may be presented as a measured serving gain without measurements.

The original Mooncake traces have already been fully parsed and used in prior studies. Any new replay is a prospective comparison under a changed model over known workload metadata, not untouched traffic or independent confirmation. If hashes are converted to dummy token sequences, verify exact complete-prefix equivalence, token-length preservation, partial-tail handling and model vocabulary/context bounds; disclose reconstructed inputs. Prefer a declared diagnostic integration to pretending those inputs are original language prompts.

## Required evidence
Freeze input selection, predictor, service/cache limits, policies, thresholds, endpoints, costs and output paths before scored comparisons. Preserve all requests, late completions, unsupported inputs, first failures and negative endpoints. Strong controls get equal information and limits. Independently check request counts, event/order boundaries, cache tier accounting, input/output lengths and all displayed metrics. Separate immutable receipts for each benchmark call, since the maintained runner overwrites current profile files between calls.

## Useful application
A visitor should be able to select a request sequence and resource configuration, decide whether waiting is justified, inspect the actual request/cache timeline, and export an evidence packet with model/predictor limitations. Saved upstream execution is labelled replay; authored editing must stay separate and cannot pretend to execute the upstream scheduler in the browser. Opening: one concrete decision, actual strongest finding and main limitation, then the action; detailed methods and original negative experiment below disclosures.
