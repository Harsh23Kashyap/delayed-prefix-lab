# UI review

Audited 28 November 2026 against UI-SPEC.md, the current UI audit, standalone Unslop by Damir Sokolovsky (CC BY 4.0), Clean Slop/Humanizer and UI Skills 0.2.4 accessibility/motion guidance. Local native IAB screenshots are ignored under website/qa/screenshots. The public project contains numerical evidence, not private screenshots.

| Pillar | Score | Evidence |
|---|---:|---|
| Copywriting |3/4| Mechanism, failed primary result and simulated-time units are explicit. Method detail is expandable; labels still require systems knowledge. |
| Visuals |4/4| Olive control-room direction, original finite prefix illustration, actual five-policy timeline and four distinct result views. No decorative card grid or fabricated data. |
| Color |3/4| Named contrast pairs pass; selected plot text was restored to full opacity.238 SVG contrast nodes remain scoped manual checks. |
| Typography |3/4| Big Shoulders/Public Sans with tabular figures; phone line-break whitespace and oversized utility glyphs corrected. Rich editor controls retain their inherited typography. |
| Spacing |3/4|8/16/24/32/48/64 scale, nonshrinking case rows, distinct selection/detail groups. Horizontal scientific plots require scrolling on phones. |
| Experience |4/4| All control families, empty recovery, real regression, actual-event stepping, export readback, keyboard modal focus and390px/200% expansion tested. |

Overall 20/24. The score is an editorial assessment; automatic accessibility results are recorded separately.

## Fixes applied

- Replaced a nested complementary landmark with a named request-selection region.
- Kept every exact data table inside a named, keyboard-focusable horizontal region. With all nine disclosures open at 200%, document width remains 390px in a 390px viewport.
- Added semantic space around the mobile headline break and explicit 14px utility SVG dimensions; global chart SVG sizing no longer enlarges tool icons.
- Named 25 formatting controls from their visible tooltips. Source styling uses ui-page-styles; applying a temporary outline changes the app and Cancel restores it. Back stays reachable at 200%.
- Replaced arbitrary third-of-timeline stepping with the next actual saved wait/completion event. Wait cap is disabled when the illustration policy does not use it.
- Preserved readable unselected chart labels rather than dimming all text. Actual body/chart/control token pairs pass their declared thresholds in results/contrast.json.
- Playback announcements occur at state/event boundaries. The visual frame clock is aria-hidden, preventing repeated live-region updates during animation. Zero-work requests no longer receive an artificial minimum-width compute bar.
- Finite animations use transform/opacity or one isolated SVG cursor, stop on completion and pause when hidden/offscreen. No continuous layout measurement or scroll polling. Native OS reduced-motion settings were not changed for the test.

## Observed QA

Native CUA checked 1440px desktop, 768px tablet, 390px phone and 200% text. All five policies, four queues, search/zero/reset, the three-item changed-miss queue and actual regression15704, Play/Next event/Restart, three illustration policies and range endpoints, three secondary traces, nine disclosures, both themes and motion toggle were exercised. A real request export downloaded and its JSON matched request 7089, deadline policy and 15,235 computed tokens. Modal Tab moved to its textarea while the native dialog remained open; Cancel restored application search. Console warnings/errors were empty.

Whole-document axe 4.10.3 found zero violations/42 passes in each theme, with 238 contrast nodes marked incomplete; source dialog zero/20 with no incomplete rules. No nodes were excluded. The initial local QA harness inserted its probe into a string literal as well as the actual closing body; that invalid fixture was corrected before the reported scans. Its stray-markup findings are not product findings. The real nested-landmark finding was fixed.

No native spoken VoiceOver session, full inherited formatting-command matrix or print export was performed. Token contrast checks do not certify every SVG pixel. Official performance evidence will be appended after deployment and kept tied to its measured implementation.

## Craft and writing pass

Unslop direction: a methodical industrial control room; rich content is the shared-prefix route and real timing instrument, while navigation stays quiet. The signature is two offset blocks connected by one route. Spacing, color, icon names, concise copy, type, layout, table/detail states, visuals and finite motion were reviewed in that order. Own code uses normal formatting, without artificial typos or irregular whitespace.

Clean Slop found no decorative comments, empty TODOs or marketing prose in the new core. Website/source prose preserves the failed result and scope. Subjective writing score 43/50: directness 9, rhythm 8, trust 9, authenticity 8, density 9. The remaining technical nouns are necessary to describe the experiment.


## Hosted delivery and official performance

The measured application is 822dc9b30217209c7d41dea866910d954541e080. CI/Pages run 46080071604 passed. Hosted HTML bytes matched the local build; native 390px smoke verified the three-case changed-miss queue and regression 15704, with 29,213 computed tokens and 7,303.25ms logical latency. Full checks remain the scoped local browser record above.

Official PageSpeed, 28 November 04:33 IST, Lighthouse 13.6.0: mobile 98 performance/100 accessibility/100 best practices/100 SEO; desktop 100 in all four. Mobile FCP/LCP 991ms, TBT 0, CLS 0, SI 4070ms; desktop 280ms/280ms,0,0,399ms. Report: https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-delayed-prefix-lab/cv4k71vhml7cbb3wpikxaq . No field data. A 103KiB static-host cache-lifetime advisory remains. Later delivery prose/quality records are not a new measured application.
