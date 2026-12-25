# Does one example set drive the presentation effect?

The frozen design is in the `2026-10-26 second pass` section of [PLAN.md](../PLAN.md).
This is a saved-output sensitivity ablation, not new inference or fresh data.
Drop each demonstration set in turn, retaining the same 240 articles and five
sets in both presentations. Compute one-message minus chat accuracy with 10,000
paired bootstrap replicates per panel, resampling articles within each class and
sets independently. Seed: 20261026. Require all six estimates and all six upper
95% endpoints below zero to call the result robust to single-set removal.

All six panels pass. Estimates range from −10.4167 to −6.5833 percentage points;
upper interval endpoints range from −5.3333 to −1.5000 points. Thus no single
set is necessary for the negative result under this check. This does not make
six sets representative of all possible demonstrations, disentangle content
from order, or identify why examples hurt. Panels overlap; intervals are
pointwise, not simultaneous. No multiplicity-adjusted inference is claimed.

Files:
- `paired_outputs.jsonl`: all 1,440 article/set pairs, true and predicted labels,
  and signed correctness differences, derived from 2,880 scored rows.
- `bootstrap_replicates.npy`: six panels × 10,000 raw bootstrap estimates.
- `summary.json`: each estimate, interval, frozen decision, source/plan hashes,
  elapsed/process CPU time and peak RSS. All 3,120 source rows validated.
- `analyze.py`: executable analysis; requires Python and NumPy.

Run from the repository root with two-thread environment variables set:
`python demonstration-set-sensitivity/analyze.py`.
The script refuses to overwrite paired outputs. To reproduce while retaining
this run, copy the script into another sibling output folder and run that copy.
Measured analysis: 6.05 elapsed seconds, 6.10 process CPU seconds, 40.02 MiB peak
RSS; no model loaded. The independent numerical audit is in `verification/`.

The analysis choice was informed by the already reported between-set variation.
Only the new deletion-panel calculations followed the frozen rule; this is not
an independently preregistered replication of the original hypothesis.
