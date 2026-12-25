# Bundled prompt changes and a one-sided rule

## What
The earlier original/revised comparison changed article placement, wording,
answer prefill, scored label tokens and demonstration presentation together.
It cannot identify a single causal prompt feature. Its upper-bound-only rule also
allowed a large negative effect to pass a condition intended to describe little gain.

## Evidence
`prompt-layout-rerun/scripts/run.py` constructs inline examples for the original
recipe and separate chat turns for the revised recipe. The revised gain is
−10.97 points, with 95% interval [−14.69, −7.31], in its saved summary.
The rule asks only whether the upper bound is below +5; it is not an equivalence test.

## Impact
Calling the earlier difference “layout alone” or interpreting the negative effect
as near zero overstates what was tested. The original mechanism verdict remains
inconclusive. The earlier gain is not a clean measure of learning from examples.

## Fix/status
The new `demonstration-presentation/` comparison holds the revised question,
prefill, label tokens, example content and order fixed, and varies presentation.
Its frozen rule distinguishes a meaningful recovery from uncertainty. It does
not identify a token-level mechanism or settle general few-shot behaviour.


## Completed follow-up
`demonstration-presentation/results/summary.json` reports one-message minus chat
−8.47 points [−14.31, −2.92], rejecting the frozen recovery hypothesis. Both
formats remain below zero-shot. This resolves the specified presentation rescue
question, but not the mechanism behind the remaining harm.
