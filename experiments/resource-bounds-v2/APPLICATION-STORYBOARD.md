# Queue decision application: implementation contract

Status: prospective application design. No new upstream comparison has run, no scientific claim is available, and nothing in this document is a published interface. Original experiment and website files remain sealed.

## Decision the application should support

Given an **evaluated** workload, cache capacity, arrival condition, and first-token latency target, inspect which saved scheduling policies met that target and what uncached input work they required. Inspect a request that explains a difference and export the exact supporting packet. This should help a reader assess a configuration, rather than merely watch another decorative animation.

Only offer configurations actually collected and independently validated. A configuration outside the saved matrix must say it has not been evaluated. Do not interpolate simulated timing, run a simplified browser queue, or label an authored edited case as an upstream result. The app is a reader for saved evidence, not a live serving deployment or hardware capacity planner.

## Opening and information order

The first screen presents the actual final finding, its main limitation, a compact comparison against the strongest relevant control, and one action: inspect the scheduling evidence. Wording and numbers remain unwritten until results exist. If the experiment is negative, the opening must say so.

On desktop and a 390-pixel phone, the finding, limitation, and primary action must be visible without scrolling at normal text size. Avoid a giant mechanism heading or diagram ahead of the result. Follow the user's queue-wide professor-first presentation requirement. Place the interactive review, original result, and methods in that order; keep methods and secondary diagnostics collapsed initially. Retain a visible link to the original failed combined target.

## Evidence review

1. Select a collected workload, arrival condition, and cache capacity. Show included/excluded request counts and the registered selection rule beside the selectors.
2. Compare the actual saved policies. Show measured simulated first-token latency, uncached-input accounting, failures, and the named reference. Distinguish predicted forward time, host CPU overhead, and other delays where the receipts support that breakdown. A target edited in the browser is a post-run review threshold, not the registered primary endpoint.
3. Select a request with a changed outcome, or any recorded request. Show arrival, queue entry, admission and token-event completion from the saved receipt. Separate recorded timestamps from derived durations. Show cache hits at receipt/admission and their units; do not invent a continuous cache-occupancy history if the runner did not collect it.
4. Read the source/configuration and limitation attached to that comparison. Preserve ties, regressions, incomplete runs, unsupported configurations, and predictor fallback rates. Do not display an optimality or safety badge from a favorable point estimate.
5. Export a JSON or Markdown packet containing configuration, threshold provenance, selected request, actual result IDs, input/output hashes, and limitations. Local annotations must be marked as the reader's notes.

## Runtime and provenance boundaries

Build the new application from separate source and output directories; do not run original scientific builders. Preserve the old application under an original-evidence section or path. Validate all displayed projections against immutable saved outputs. Bind fetched JSON with a size limit, schema and SHA-256; block export while loading or on stale/invalid data. Keep a retry action and a readable failure message.

Before enabling any policy, establish its maintained-runtime compatibility. The stock simulator's forced non-overlap setting conflicts with the optional batching PrefillDelayer assertion; do not silently patch either guard. Existing cache-aware ordering policies are separate controls. Artificial trace token IDs require 512-token cache pages. Context eligibility and actual cache/request fit must both be checked under the final configuration.

## Interaction and presentation requirements

Use the existing project's scientific visual identity as a starting point, with a compact comparison table and a request timeline sized for the evidence. Avoid a repeated card grid. Provide keyboard-operable controls, explicit labels, persistent focus, narrow-screen wrapping, and enlarged-text support. A finite walkthrough, if useful, must pause, replay, respect reduced motion and stop when its disclosure closes; do not animate the default opening indefinitely.

Preserve complete page/source editing and font controls in the new build, with save/cancel behavior and reliable remounting of application state. Local notes need save, remove, undo, corrupt-storage recovery, and no cross-request leakage. Exported static HTML must remove active editing/runtime handlers and distinguish local edits from saved research evidence.

## Evidence needed before publication

Independent study validation and complete first-run preservation precede the final copy and build. Native review must cover the first screen, all configuration and request selectors, unsupported/error/retry states, keyboard navigation, notes/reload/undo, real downloads, editing controls, phone and enlarged text. Record default page lengths. Retain whole-document accessibility findings and explicit untested manual gaps. Publication requires exact-head CI and actual artifact/local/hosted byte equality; save first official mobile and desktop performance reports. No outreach is sent.
