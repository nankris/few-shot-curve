# Results: did few-shot examples fix the model, or the prompt?

**Verdict under the frozen rule (README.md, registered 22 Oct 2026 08:04:07 IST): INCONCLUSIVE.**
H1 (biased-layout gain LB >= +15 pp): **NOT MET** (LB +6.3). H2 (debiased gain UB < +5 pp): **MET**, but only because the debiased gain is *negative*, -11.0 pp (UB -7.3). DISPROVEN needs the debiased LB >= +5: **not met**. The rule gives INCONCLUSIVE and I report it as such. The pre-registration did not anticipate a large negative few-shot effect on the corrected prompt; that is a surprise, not a reinterpretation.

Run: 8,400/8,400 rows, no duplicates (`scripts/validate.py` PASS, 22 Oct 2026 09:37 IST). This is a fresh re-test of [the original run](../); the original results are untouched. The record written at the end of the validation stage (before any test item was scored) is in [VALIDATION_STAGE.md](VALIDATION_STAGE.md).

## Question
In the original run, zero-shot scored 25.0% (all "World") and 4-shot 42.4%. Was that gain mostly demonstrations repairing a biased prompt layout? Pre-registered: yes if the biased layout's 4-shot gain is large (LB >= +15 pp) and the corrected layout's gain is small (UB < +5 pp).

## Setup
Qwen3-0.6B (local copy, revision c1899de2...), CPU fp32, 3 threads, logits only (no generation), 0 CU. **n = 600** fresh AG News test items (150/class, seed 1255; zero overlap with the pools of my [eval-noise-two-points study](https://github.com/nankris/eval-noise-two-points) and with the original run's test items). Six 4-shot demo draws (one item per class, shuffled, seeds 12550-12555), the same draws for both layouts. Layout B = the original run's exact prompt (options first, bare letter). Layout D = article first, demos as chat turns, assistant prefill "The answer is". 14 conditions per item. 128-token article cap. Bootstrap: 10,000 replicates, seed 12599; two-way = resample items and draws; item-only = items, draws fixed.

## Final numbers (percent; 95% CI)
| Quantity | Estimate | Two-way 95% CI | Item-only 95% CI |
|---|---:|---|---|
| B0 accuracy | 25.0 | item CI [21.7, 28.5] | |
| B4 mean accuracy (draws: 40.8, 37.3, 41.2, 33.2, 25.2, 45.3) | 37.2 | [31.2, 42.7] | |
| D0 accuracy | 85.5 | item CI [82.7, 88.2] | |
| D4 mean accuracy (draws: 74.2, 77.3, 73.0, 74.2, 73.8, 74.7) | 74.5 | [71.1, 77.9] | |
| **B gain (B4 - B0), pp** | **+12.17** | **[+6.28, +17.83]** | [+9.89, +14.42] |
| **D gain (D4 - D0), pp** | **-10.97** | **[-14.69, -7.31]** | [-14.47, -7.53] |
| D4 - B4, pp | +37.36 | [+31.36, +43.69] | [+34.36, +40.31] |

Draw SD: B 7.16 pp, D 1.48 pp (six draws). Macro-F1: B0 10.0, B4 draws 10.3-37.1, D0 85.4, D4 draws 71.7-77.1. All per-condition CIs, macro-F1 CIs and class shares: `results/RESULTS_TABLES.md`, `results/summary.json`.

Predicted-class shares (World / Sports / Business / Sci-Tech, %): B0 100/0/0/0. B4 collapses onto one or two classes, and which ones depends on the draw (draw 4: 100% World; draw 3: 86% Business; draw 1: 79% Business; draw 2: 65% Sports). D0 20/26/24/30 (near balanced). D4 over-predicts Business (32-43%) and under-predicts Sci-Tech (9-17%).

## Verdict per pre-registered rule
| Component | Rule | Result |
|---|---|---|
| H1 | B gain two-way LB >= +15 | LB +6.28: **not met** (point estimate +12.2 is also below 15) |
| H2 | D gain two-way UB < +5 | UB -7.31: **met** (gain negative) |
| DISPROVEN? | D gain LB >= +5 | LB -14.69: no |
| **Joint** | | **INCONCLUSIVE** |

Descriptive reading (not part of the rule): few-shot did not help the corrected prompt at all (it cost about 11 pp), and the biased prompt's gain was smaller and far less stable than the +17 pp seen in the original run. 4-shot on the biased layout (37.2%) stays 37 pp below the corrected zero-shot prompt (85.5%). The honest takeaway is "the original +17 pp curve was a property of one demo draw on a broken prompt", not "few-shot is debiasing" (not proven).
Post-hoc, exploratory observation: in 5 of 6 B4 draws the dominant predicted class equals the label of the *first* demonstration (draw 0 is the exception). Not pre-registered; six draws; do not treat as a finding.

## Independent check
`scripts/spotcheck.py` recomputes accuracy, draw means/SDs, gains, class shares and both bootstrap CIs from `results/predictions.jsonl` with separate code and a different seed. Matches: B0 25.0, D0 85.5, gains +12.167 / -10.972, D4-B4 +37.361, draw SDs 7.158 / 1.481; own two-way CIs B [6.05, 17.75], D [-14.69, -7.28]; item-only B [9.86, 14.44], D [-14.44, -7.56] (differences of up to 0.25 pp are bootstrap Monte-Carlo noise).

## Figures
- `results/figures/accuracy_by_condition.png`: accuracy with CIs, B0/B4 per draw + mean, D0/D4 per draw + mean
- `results/figures/gain_per_layout.png`: gain per layout with two-way and item-only CI vs the +15 and +5 bars
- `results/figures/class_shares.png`: stacked predicted-class share per condition
- `results/figures/table_main_results.png`, `results/figures/table_hypotheses.png`: tables
- `results/diagrams/diagram_pipeline.png`, `results/diagrams/diagram_layouts.png` (+ .excalidraw): setup and the two prompt layouts
- `results/figures/sanity_gate.png`: validation-stage dev gate (not a test result)

## Limitations
One model (Qwen3-0.6B), one dataset (AG News, probably in pretraining data; near-duplicates possible), 4-shot only (no k=8 or other k), six demo draws (draw-to-draw SD for B is 7 pp so its mean is poorly pinned; the CI is wide), letter-label output format, fp32 on CPU, a single shared item set. Demo order within a draw is a confound (each draw also fixes an order) and was not varied separately. The corrected layout D was tuned for 0-shot on train-dev items; its few-shot chat-turn form was frozen before the test and not tuned. This is a fresh-item confirmation on the same model/dataset, not a cross-domain replication. The decision rule did not anticipate a negative D gain.

## Compute
CPU, 0 CU. The supervisor started 08:20 IST and waited for MemAvailable >= 4,500 MB until about 08:31 IST (another process on the shared machine, a llama-server, held RAM; MemAvailable fell to 491 MB). Model load 08:31:28; scoring 08:31:28 to 09:37:10 IST = 65.7 min for 8,400 rows (about 2.1-2.2 rows/s with prefix cache), 0 restarts, exit 0 (`results/supervisor.log`, `results/progress.log`). Validate + analyze: 12.6 s + 4.4 s.

## Reproduction
```bash
cd prompt-layout-rerun
python scripts/prepare.py          # refuses to overwrite frozen data
nohup bash scripts/run_supervised.sh > results/supervisor.log 2>&1 &
python scripts/validate.py          # 8,400/8,400, no duplicates
python scripts/analyze.py           # results/summary.json, RESULTS_TABLES.md
python scripts/spotcheck.py         # independent recompute
python scripts/make_figures.py
python scripts/make_diagrams.py
```

