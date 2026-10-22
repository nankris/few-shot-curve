# Preregistration: is the few-shot gain just debiasing?
Registered 2026-10-22 08:04:07 IST, before any item scoring. Results: [RESULTS.md](RESULTS.md) (verdict INCONCLUSIVE).

This is a fresh re-test of [the original run](../) with the prompt-layout bug fixed. The design was frozen before any test item was scored; during the validation stage only training items were scored.

## Frozen design
Qwen/Qwen3-0.6B revision c1899de289a04d12100db370d81485cdf75e47ca, loaded from a local copy of Qwen/Qwen3-0.6B at this pinned revision (the scripts read it from `FEWSHOT_MODEL_DIR`; the path used is recorded in the inputs). CPU float32, 3 torch threads, nice -n 10; final-position label logits only, no generation. No copied weights. CPU 0 CU, estimated 3–4 hours, target <=4 GB RSS (hard ceiling 5 GB).

600 fresh fancyzhx/ag_news test items, 150/class, NumPy seed 1255. Exclude every item used in my [eval-noise-two-points study](https://github.com/nankris/eval-noise-two-points) (both its 1,000-item and 4,000-item pools) by dataset_index; exclude the original run's 300 test items (`../results/inputs.json`) by normalized text. Normalization: HTML unescape, Unicode NFKC, casefold, alphanumeric words with whitespace collapsed. Because the original run stores truncated text, compare both full and tokenizer-capped normalized texts and conservative normalized prefix matches. Freeze source hashes, dataset fingerprints, indices and zero-overlap counts. Cap article text at 128 tokenizer tokens for tests, demos and dev.

Six train demonstration draws, seeds 12550..12555, one item per class, shuffled within each draw; same draws for both layouts. Dev: 80 train items, 20/class, seed 1256, disjoint from demonstrations by index and normalized text. Draws may overlap each other.

B is exactly the original run's layout: user message starts `Classify the news article. Choose exactly one label: A = World; B = Sports; C = Business; D = Science and Technology. Reply with only the label letter.\n\n`, followed by demos `Article: ...\nLabel: X\n\n`, then `Article: <test>\nLabel:`. Chat template enable_thinking=False, generation prompt; score bare A/B/C/D.

D uses earlier chat turns for demonstrations (frozen choice): user `Article: <text>\n\nWhich topic is this article about?\nA. World\nB. Sports\nC. Business\nD. Science/Technology\n\nAnswer with just the letter.`, assistant `The answer is X`. Final user uses identical format, chat template enable_thinking=False and generation prompt, append assistant prefill `The answer is`; score space-prefixed ' A'/' B'/' C'/' D'.

k={0,4}; B0, six B4 draws, D0, six D4 draws: 14 conditions/item, 8,400 prompts. Full run loops items outermost. Randomly shuffled balanced sample order is frozen.

Before ANY test scoring: train-only sanity gate D0 accuracy >=70% AND maximum predicted class share <=40%, 80 items. Record B0 shares; degeneracy is expected, not a failure. Failure exits 3 and stops all further scoring. No test-based tuning.

Cache permitted only if fp32 comparison on first 10 dev items x all 12 four-shot conditions gives max absolute LABEL-logit difference <=1e-3 and identical argmax for every comparison. Otherwise use full prompts. Prefix is token-level common prefix of the fixed demo template ending before article content; cache copies are independent. Benchmark first 5 dev items x all 14 conditions after gate/check.

## Statistics and fixed decision
Primary gain_L = mean over six draws of acc(L4) minus acc(L0), percentage points. Two-way percentile bootstrap: independently resample 600 items and six draws with replacement, 10,000 replicates, seed 12599, 95% CI. Also item-only bootstrap conditional on draws; each draw's accuracy and sample SD. Use the same sampled items/draws across layouts for paired contrasts.

H1: biased gain 95% lower bound >=+15 pp. H2: debiased gain 95% upper bound <+5 pp. PROVEN ("the few-shot gain is mostly debiasing") if both hold; DISPROVEN if debiased gain 95% lower bound >=+5 pp (real in-context learning on a fixed prompt); otherwise INCONCLUSIVE. Report each component. Secondary/descriptive: accuracy, macro-F1 and class shares per condition with item bootstrap 95% CIs, and D4-B4 with two-way CI. Partial-data outputs are descriptive only, no final verdict.

Power rationale: debiased paired discordance ~8% -> item SE ~1.15 pp at n=600; draw SD ~3 pp/sqrt(6) ~1.2; combined SE ~1.7, UB ~estimate+3.3 pp. True gain 0..+1 yields UB <=~4.3<5, approximate power ~0.8–0.9 (heuristic, not a simulation). Biased prior gain +17 pp is close to its +15 pp lower-bound bar; H1 may be underpowered. Same dataset/model is a fresh-item confirmation, not cross-domain replication. Public data may have training contamination and near duplicates.

## Reproduce
Run `python scripts/prepare.py` (refuses to overwrite), then `nice -n 10 python scripts/run.py --stage build` for the dev-only gate, cache validation and timing. The full run is `nohup bash scripts/run_supervised.sh > results/supervisor.log 2>&1 &`. Analyze with `python scripts/analyze.py`; validate with `python scripts/validate.py`. The validation stage did not launch the full run.

## Validation stage (before test scoring; 22 Oct 2026, 08:15 IST; not a test result)
D0 train-dev 66/80 (82.5%, exact descriptive 95% CI 72.4–90.1%), max class share 27.5%; gate PASS. B0 predicted World on 80/80. Cache equivalence PASS on 120 dev comparisons, maximum label-logit difference 7.6294e-05, identical argmax throughout. Dev benchmark: 70 rows / 30.49 s = 0.43557 s/row; warm-cache projection 1.0163 hours, with shared-CPU and startup caveats. Peak RSS 3904.67 MiB. No test scores and no full run at this stage. See [VALIDATION_STAGE.md](VALIDATION_STAGE.md) for evidence, limitations and the exact commands for the full run. Hypotheses remain pending.
