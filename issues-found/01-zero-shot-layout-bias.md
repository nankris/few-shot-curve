# Zero-shot prompt-layout bias

## Symptom
Zero-shot predicts “World” on 300/300 items and scores 25.0%; four-shot reaches 42.4% (`results/summary.json`).

## Evidence
The same option-before-article layout was diagnosed in my [eval-noise-two-points study](https://github.com/nankris/eval-noise-two-points) as a Qwen3-0.6B letter-A prior. With the corrected prompt layout from that study, the model scored 84.5% zero-shot on AG News. The registered k=4 draw SD was 2.91 points against a 3-point cutoff based on only three draws.

## Root cause
Demonstrations partially counteract a broken prompt layout. The curve therefore measures debiasing, not clean in-context learning.

## Fix/status
Open. The original headline should not be read as a clean few-shot-learning result. Re-run biased and debiased layouts on fresh data, or present this only as a measurement-failure example.

## Status update 22 Oct: the prompt-layout re-test
Re-tested on 600 fresh AG News items with six 4-shot draws and both layouts (pre-registered, [`prompt-layout-rerun/`](../prompt-layout-rerun/)). Original layout: 0-shot 25.0% (all World), 4-shot mean 37.2%, gain +12.2 pp (two-way 95% CI +6.3 to +17.8), draw SD 7.2 pp; the original run's +17.4 pp did not reproduce. Corrected layout: 0-shot 85.5%, 4-shot mean 74.5%, gain -11.0 pp (CI -14.7 to -7.3). Frozen rule verdict: **INCONCLUSIVE** (H1 not met; H2 met only because the gain is negative). The original layout bias is confirmed: the corrected layout alone is +60.5 pp at zero-shot. See [`prompt-layout-rerun/RESULTS.md`](../prompt-layout-rerun/RESULTS.md).

## Interpretation correction
The earlier root-cause wording is too strong. The observed all-World baseline is
established, but the comparison changed whole prompt recipes; it did not isolate
article placement or prove that demonstration gains are debiasing. The registered
mechanism verdict remains inconclusive. See [the confound record](02-bundled-prompts-and-equivalence.md)
and the matched [presentation experiment](../demonstration-presentation/).
