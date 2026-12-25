# Follow-up plan: demonstration presentation

## 24 October 2026 — frozen before scoring

The existing fresh-item replication is complete. Its negative effect cannot isolate
presentation because the original and revised recipes differ in several ways.
Continue with one controlled CPU experiment, not a repeat of that bundled contrast.

Hypothesis: placing the same four solved examples inside one user message recovers
at least 5 percentage points relative to separate chat turns under the revised
article-first, answer-prefilled recipe.

Design: first 60 items per class in the saved randomized 600-item test pool (240
items), all six existing balanced demonstration sets in their existing order.
Three arms: revised zero-shot, revised chat four-shot, revised inline four-shot.
Inline concatenates each identical demonstration question and `The answer is X`
with two newlines, then the identical final question, in one user message.
Same assistant prefill and space-prefixed label tokens throughout. No tuning.
This is a follow-up on previously evaluated items, not a fresh confirmation.

Primary contrast: inline minus chat, averaged over six sets. Success requires the
95% paired two-way bootstrap lower bound > +5 pp; an upper bound below +5 rejects
that magnitude; otherwise inconclusive. Secondary: each four-shot minus zero-shot;
harm if its 95% upper bound <0, benefit if lower bound >0, otherwise unresolved.
No equivalence claim. Bootstrap 10,000 replicates, seed 20261024; resample items
within each class and demonstration sets independently, paired across arms.

Sample size/power: 240 items and six sets, 3,120 predictions. At paired discordance
0.20, item SE is about 2.9 pp; a draw SD of 3 pp contributes about 1.2 pp.
A 95% half-width near 6 pp means this detects large recoveries, not 2-point
 equivalence. Rough 80% power to clear +5 requires a true effect about +14 pp.
These are design approximations, not measured variance.

CPU: two threads, local Qwen3-0.6B pinned revision
c1899de289a04d12100db370d81485cdf75e47ca. Use bfloat16 to fit the 3 GB memory
budget; rerun every arm at this precision. No comparisons across precision enter
the primary contrast. Full prompt scoring; pilot 2 development items per arm.
Target 60–150 CPU minutes. Chunk by demonstration set to keep each run below
90 minutes; append-only predictions enable resumption. If pilot projects over
three hours, reduce to first 30 items per class before test scoring and document.

Headline changes if inline removes the harm or yields a large recovery: the drop
is presentation-sensitive, not an inherent cost of examples. If both hurt, report
that this specific presentation change did not rescue performance. No GPU work
is required for this bounded question.

## 24 October 2026 — continuation before pilot

The saved plan above has no accompanying scoring outputs. Retain its sample,
contrasts and thresholds. The model location is resolved from the existing input
manifest without copying weights. Save file hashes, software versions, exact
rendered prompt examples, per-row timings and labels. A pilot uses two development
articles across all thirteen conditions; its timing alone determines the permitted
sample reduction. Each full invocation stops after twenty minutes and can resume.

## 24 October 2026 — resume remaining predictions

The timing pilot and 1,609 test predictions are saved. Continue the frozen
240-article design and all six sets without inspecting partial accuracy or
changing thresholds. Retain every existing row. Complete coverage, independent
count validation and the registered bootstrap precede interpretation.

## 24 October 2026 — complete the interrupted presentation ablation

Saved coverage is 1,740 of 3,120 predictions. Resume the same frozen CPU
design, retaining all rows and thresholds. No partial accuracy was inspected.
The interrupted invocation lacks a compute footer; report measured row times
separately from complete-invocation wall times rather than implying full timing.

## 2026-10-26 second pass

Frozen before computing the new sensitivity outputs. The principal remaining
feasible check is whether one demonstration set drives the presentation result.
Use all saved predictions for 240 articles, dropping each of the six demonstration
sets in turn from both presentations. No model scoring or sample selection.
For each remaining five-set panel compute inline minus chat accuracy and a paired
95% percentile interval from 10,000 bootstrap replicates, resampling articles
within each class and sets independently. Use seed 20261026 separately for each
panel. Save the item-by-set correctness differences and all bootstrap replicates.

Decision: call the negative presentation result robust to single-set removal only
if all six point estimates are negative AND all six upper interval endpoints are
below zero. Otherwise describe direction and uncertainty separately and weaken
any robust-harm wording. Report the full range of point estimates and upper
endpoints, without choosing a favorable panel. These overlapping sensitivity
panels are not independent replications or simultaneous confidence intervals.
The existing five-point recovery rule remains unchanged. This check cannot
separate example order from content or explain why examples hurt.

Budget: saved-output analysis only, two threads, below 3 GB, expected under two
CPU minutes. Retain all earlier results. Outputs: demonstration-set-sensitivity/.
