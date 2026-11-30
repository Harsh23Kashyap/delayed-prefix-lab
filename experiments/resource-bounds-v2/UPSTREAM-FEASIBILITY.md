# Maintained simulator feasibility

Status: setup in progress; no benchmark, research registration or scored comparison.

Pinned current SGLang source: f300e5fa79be99c6f27d4af03a86eedb23b075f0. Source and simulator come from the same monorepo checkout. The original project’s pinned source and all59 original tracked files remain unchanged.

Read the maintained in-process runner, serving runner and cache-hit-ratio test files completely; read current Python package manifests (CUDA, CPU and other-platform variants), simulator README/pyproject, advanced-feature guide and CPU compatibility workflow. The current simulator README exactly matches the older local copy. Selected-file acquisition is not a full monorepo read. A requested test/conftest.py path returned404; this is retained as an acquisition miss, not an execution failure.

The maintained in-process test uses dummy model configuration, skip-tokenizer mode, a finite4096-token device cache, hierarchical cache, authored replay times and real SGLang request/scheduler lifecycle. Its cache test exercises cold/device/host/storage reuse. Passing those fixtures would establish integration feasibility only, not hardware calibration or new policy effectiveness.

Python3.12 isolated environment created under workspace work/. AISimulate0.13.0 registry metadata declares Apache-2.0 and Python>=3.11,<3.14. Torch2.14.1/SDK/pytest resolution succeeds on this macOS arm64 host. Their first installation is live; logs retained outside the public repo. Do not install into a shared environment or use GPU/MPS inference. Run with SGLANG_USE_CPU_ENGINE=1, CUDA_VISIBLE_DEVICES empty, JAX_PLATFORMS=cpu and bounded CPU threads. No model weights needed for these upstream dummy fixtures.

The default SGLang package has substantial GPU dependencies; the upstream other-platform manifest provides runtime_base/srt_empty, with Torch installed separately. A compatible runtime import and actual maintained smoke test are still required. Do not claim runtime success from dependency resolution. Do not substitute a handwritten queue simply because installing the stronger reference takes work.

The sparse monorepo checkout completed at the exact pinned revision; the168-line benchmark/simulator/bench_runner.py was read fully. The runner installs simulator hooks before SGLang imports and configures logical-time outputs. It clears metric files between benchmark calls, so an upgrade harness must copy each call’s receipts to a new immutable directory before another call. An upstream test pass alone must not be used to claim fresh traffic evaluation or calibrated serving performance.

Read the19-line simulator engine entry point,78-line hook bootstrap and dummy Qwen3 config fully. Upstream hooks replace simulation model/cache paths and install before runtime imports; they are part of the reference implementation, not additional locally invented mocks. The dummy fixture config has40960 maximum positions and151936 vocabulary entries, which any future reconstructed input must respect. Source checkout is150MB; isolated environment remains unpopulated while installer downloads dependencies.

## Maintained controls inspected before comparison

At exact pin f300e5fa79be99c6f27d4af03a86eedb23b075f0, read schedule_policy.py lines100–155,190–415,509–715 and scheduler.py4900–5015 (selected functions only, not the complete large modules). The admission loop calls req.init_next_round_input(tree_cache) before PrefillAdder admission. Current cache-aware policies include LPM, DFS-weight, HRRN, shortest-prefill-first and UniBoost. The prefix-matching helper also deprioritizes queued requests sharing a sufficiently long prefix; default thresholds are32tokens. Therefore the fair reference cannot stop at a handwritten or cache-oblivious FCFS control. Relevant existing cache-aware policies and their configured thresholds must be considered before any novel-policy comparison. No measured effectiveness follows from these source calls alone.

Read all495lines of prefill_delayer.py. Its queue/slot-triggered prefill batching delay is distinct from waiting for a particular producer’s prefix. It uses wall-clock safety timeouts as well as forward-pass bounds. Do not conflate these mechanisms, claim they are absent, or treat logical-time evaluation of their wall-clock conditions as straightforward. The offline simulator’s replacement of event_loop_overlap with event_loop_normal also needs compatibility verification before this existing batching delayer is used as a control.

Runtime-base dry-run46807 ended successfully:126dependencies resolve on this host. Its log preserves a300s environment-lock timeout warning while the first installer held the lock; resolution subsequently completed without an environment mutation. This is resolution evidence only. Initial SDK installer29052 remains active with continuing download completions.
