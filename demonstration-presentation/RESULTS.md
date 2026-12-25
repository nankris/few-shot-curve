# Same examples, different presentation

The frozen five-point recovery hypothesis is rejected: one-message minus chat
accuracy is **−8.47 points (95% CI −14.31 to −2.92)**. The interval also excludes
zero in the opposite direction. This is not an equivalence finding.

Completed: 240 articles (60 per category), six matched example sets, 3,120 unique
predictions. Zero-example accuracy: 84.58% [80.00, 88.75]. Chat four-example mean:
75.56% [71.18, 79.93]. One-message four-example mean: 67.08% [60.69, 73.26].
Chat minus zero: −9.03 points [−14.10, −3.89]. One-message minus zero:
−17.50 points [−24.72, −10.42]. Intervals are paired stratified two-way
percentile bootstraps with 10,000 replicates; the frozen seed is in the summary.

Five of six matched sets lose accuracy in one message; one gains 1.25 points.
Every example condition remains below zero-shot. Presentation affects the result,
but this comparison does not explain why both presentations hurt, establish a
specific token-level mechanism, or generalize beyond this model and dataset.

## Validation and provenance
`results/predictions.jsonl` saves labels, logits, conditions, test indices,
prompt lengths and elapsed forward times. `results/summary.json` contains the
estimates and intervals. `results/validation.json` independently checks counts,
balanced inputs, coverage, argmax and paired differences. All checks pass.
`results/metadata.json` records the pinned model/software and exact prompts;
`results/selection.json` contains the test subset. Original source hashes are
preserved; completion hashes capture the timing-accounting correction.

The same historical subset scored 85.00% zero-shot and 75.90% in chat using
float32, compared with 84.58% and 75.56% here. Prediction disagreements were
1/240 and 11/1,440, respectively. This is descriptive context, not a precision
ablation: caching and software also differ. All primary contrasts use only the
new matched bfloat16 runs.

## Compute and limitations
CPU only, two threads, zero GPU compute units. Saved test-forward elapsed time
sums to 225.83 minutes; recorded invocation wall time, including the pilot, sums
to 225.07 minutes. These are overlapping accounting views, not additive costs.
An earlier interrupted invocation has no footer, and one later row records
177.54 minutes by itself. Median row time is 0.421 seconds. The logs do not
explain the long elapsed interval; do not call the sum active CPU compute.
Recorded peak RSS is 2,949.95 MiB; telemetry is incomplete for the interrupted
invocation. The same memory-limited wrapper was used for resumed scoring.
See the [timing issue](../issues-found/04-interrupted-compute-accounting.md).

The sample and demonstration sets were previously evaluated. Six sets give
limited evidence about the distribution of possible demonstrations. Order and
content vary together across sets. There is no fresh-data or second-model
replication, no eight-example sweep and no two-point equivalence claim.
