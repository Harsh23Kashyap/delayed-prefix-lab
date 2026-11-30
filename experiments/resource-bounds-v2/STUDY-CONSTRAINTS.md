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

## User requirement: professor-first presentation

Put the concrete finding, why it matters, strongest evidence, main limitation, and one useful action in the opening. Check desktop and phone first screens. Place methods, secondary results, and reproduction detail in ordered disclosures. Preserve access to original negative results. Follow handoffs/site-upgrade-2026-11-30/PROFESSOR_FIRST_PRESENTATION.md.

## Upstream offline clock includes host overhead

At pinned SGLang f300e5fa79be99c6f27d4af03a86eedb23b075f0, simulator scheduler.py lines 441–645 add measured wall-clock CPU overhead to the global clock even in OFFLINE mode; predicted inference latency and visible L2 load are separate additions. Timing is therefore not purely deterministic from the predictor table. Do not label these latencies physical GPU measurements or promise identical timing replays. Before comparative scoring, freeze the treatment of host overhead, repeat/order policy, and separate structural token/cache outcomes from latency outcomes. Preserve unmodified upstream behavior as a control if instrumenting or changing the clock. ReqDispatcher also uses time.time_ns as a tie salt; simultaneous-arrival ordering must be recorded or controlled explicitly. Full scheduler hook (645 lines), UnifiedRadixCache hook (34 lines), and replay predictor (189 lines) read during feasibility work. No comparative study executed.
