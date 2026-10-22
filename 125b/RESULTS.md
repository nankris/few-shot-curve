# 125b results: did few-shot examples fix the model, or the prompt?

**Verdict under the frozen rule (README.md, registered 22 Oct 2026 08:04:07 IST): INCONCLUSIVE.**
H1 (biased-layout gain LB >= +15 pp): **NOT MET** (LB +6.3). H2 (debiased gain UB < +5 pp): **MET**, but only because the debiased gain is *negative*, -11.0 pp (UB -7.3). DISPROVEN needs the debiased LB >= +5: **not met**. The rule gives INCONCLUSIVE and I report it as such. The pre-registration did not anticipate a large negative few-shot effect on the corrected prompt; that is a surprise, not a reinterpretation.

Run: 8,400/8,400 rows, no duplicates (`scripts/validate.py` PASS, 22 Oct 2026 09:37 IST). Strengthened rerun of 125 v1; original 125 results untouched.

## Question
In 125 v1, zero-shot scored 25.0% (all "World") and 4-shot 42.4%. Was that gain mostly demonstrations repairing a biased prompt layout? Pre-registered: yes if the biased layout's 4-shot gain is large (LB >= +15 pp) and the corrected layout's gain is small (UB < +5 pp).

## Setup
Qwen3-0.6B (local, revision c1899de2...), CPU fp32, 3 threads, logits only (no generation), 0 CU. **n = 600** fresh AG News test items (150/class, seed 1255; zero overlap with 126 pools and 125 test). Six 4-shot demo draws (one item per class, shuffled, seeds 12550-12555), the same draws for both layouts. Layout B = exact 125 v1 prompt (options first, bare letter). Layout D = article first, demos as chat turns, assistant prefill "The answer is". 14 conditions per item. 128-token article cap. Bootstrap: 10,000 replicates, seed 12599; two-way = resample items and draws; item-only = items, draws fixed.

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

Descriptive reading (not part of the rule): few-shot did not help the corrected prompt at all (it cost about 11 pp), and the biased prompt's gain was smaller and far less stable than the +17 pp seen in v1. 4-shot on the biased layout (37.2%) stays 37 pp below the corrected zero-shot prompt (85.5%). The honest takeaway is "the original +17 pp curve was a property of one demo draw on a broken prompt", not "few-shot is debiasing" (not proven).
Post-hoc, exploratory observation: in 5 of 6 B4 draws the dominant predicted class equals the label of the *first* demonstration (draw 0 is the exception). Not pre-registered; six draws; do not treat as a finding.

## Independent check
`scripts/spotcheck.py` recomputes accuracy, draw means/SDs, gains, class shares and both bootstrap CIs from `results/predictions.jsonl` with separate code and a different seed. Matches: B0 25.0, D0 85.5, gains +12.167 / -10.972, D4-B4 +37.361, draw SDs 7.158 / 1.481; own two-way CIs B [6.05, 17.75], D [-14.69, -7.28]; item-only B [9.86, 14.44], D [-14.44, -7.56] (differences of up to 0.25 pp are bootstrap Monte-Carlo noise). Log: `_agent_logs/writeup-spotcheck.log`.

## Figures
- `results/figures/accuracy_by_condition.png`: accuracy with CIs, B0/B4 per draw + mean, D0/D4 per draw + mean
- `results/figures/gain_per_layout.png`: gain per layout with two-way and item-only CI vs the +15 and +5 bars
- `results/figures/class_shares.png`: stacked predicted-class share per condition
- `results/figures/table_main_results.png`, `results/figures/table_hypotheses.png`: tables
- `results/diagrams/diagram_pipeline.png`, `results/diagrams/diagram_layouts.png` (+ .excalidraw): setup and the two prompt layouts
- `results/figures/sanity_gate.png`: build-time dev gate (not a test result)

## Limitations
One model (Qwen3-0.6B), one dataset (AG News, probably in pretraining data; near-duplicates possible), 4-shot only (no k=8 or other k), six demo draws (draw-to-draw SD for B is 7 pp so its mean is poorly pinned; the CI is wide), letter-label output format, fp32 on CPU, a single shared item set. Demo order within a draw is a confound (each draw also fixes an order) and was not varied separately. The corrected layout D was tuned for 0-shot on train-dev items; its few-shot chat-turn form was frozen before the test and not tuned. This is a fresh-item confirmation on the same model/dataset, not a cross-domain replication. The decision rule did not anticipate a negative D gain.

## Compute
CPU, 0 CU. The supervisor started 08:20 IST and waited for MemAvailable >= 4,500 MB until about 08:31 IST (another agent's llama-server held RAM; MemAvailable fell to 491 MB). Model load 08:31:28; scoring 08:31:28 to 09:37:10 IST = 65.7 min for 8,400 rows (about 2.1-2.2 rows/s with prefix cache), 0 restarts, exit 0 (`results/supervisor.log`, `results/progress.log`). Validate + analyze: 12.6 s + 4.4 s.

## Reproduction
```bash
cd 125b
/workspace/tig-env/bin/python scripts/prepare.py          # refuses to overwrite frozen data
nohup bash scripts/run_supervised.sh > results/supervisor.log 2>&1 &
/workspace/tig-env/bin/python scripts/validate.py          # 8,400/8,400, no duplicates
/workspace/tig-env/bin/python scripts/analyze.py           # results/summary.json, RESULTS_TABLES.md
/workspace/tig-env/bin/python scripts/spotcheck.py         # independent recompute
/workspace/tig-env/bin/python scripts/make_figures.py
/workspace/tig-env/bin/python scripts/make_diagrams.py
```

---
# Build-validation record (kept from the build session, 22 Oct 2026 08:15 IST; not a test result)
(The earlier "build validated; test not run; verdicts PENDING" status text is superseded by the above. Original file: `RESULTS.build.orig.md`.)

## Setup and frozen sample
Qwen/Qwen3-0.6B, revision `c1899de289a04d12100db370d81485cdf75e47ca`, original local 126 weights, CPU float32, 3 threads, nice 10, no generation, 0 CU. Local revision/download checksums verified for all seven model/tokenizer files. Test sample: 600 fresh AG News test items, 150/class, seed 1255; six four-demo train draws (12550–12555); 80 train-dev gate items, 20/class, seed 1256. Articles capped at 128 tokens. Fourteen conditions per test item, 8,400 rows planned.

126 exclusion pools contain 1,000 + 4,000 unique indices. All 300 original 125 texts matched; 2,496 test items remained eligible. Frozen test overlap with exclusions is zero. Dev/demo index overlap and normalized raw/capped text overlap across test, demos and dev are zero. All 600 selected test texts are unique. Inputs, source hashes, fingerprints and sample text hashes: `data/inputs.json`.

## Real train-dev validation (22 Oct 2026 IST)

| Layout | Correct / n | Accuracy | Descriptive exact binomial 95% CI | Predicted shares: World / Sports / Business / Sci-Tech |
|---|---:|---:|---|---|
| B0: original biased prompt | 20 / 80 | 25.0% | 16.0–35.9% | 100 / 0 / 0 / 0% |
| D0: corrected prompt | 66 / 80 | 82.5% | 72.4–90.1% | 22.5 / 25.0 / 27.5 / 25.0% |

**Sanity gate PASS:** D0 >=70% accuracy and max class share 27.5% <=40%. B0's all-World predictions reproduce the intended control phenomenon.

**Cache check PASS:** 10 dev items × all 12 four-shot conditions = 120 comparisons, each comparing full and cached fp32 forwards. Maximum absolute label-logit difference **0.0000762939**, below 0.001; identical argmax in **120/120** comparisons. All four candidate label logits were checked. Cache enabled for the later full run. Evidence: `results/cache_check.json`.

**Timing:** first 5 dev items × 14 conditions = 70 actual rows; **30.490 seconds**, **0.43557 s/row**, **1.0163 projected scoring hours** for 8,400 rows. This is a warm-cache estimate, not a completed-run measurement; it excludes model loading and prefix population. Gate took 72.80 s; cache check took 381.33 s. The shared CPU showed substantial timing variability (last cache-condition interval about 189 s). Retain planning headroom rather than replacing the original 3–4-hour budget with a promise. Peak observed RSS **3,904.67 MiB (3.81 GiB)**, below the 5 GB ceiling. Before loading, memory availability passed the 4,500 MB guard. Evidence: `results/benchmark.json`, `_agent_logs/build-validation.log`.

## Statistical verdict and reporting checks
*(Build-time status, superseded by the final verdict at the top.)* **H1: PENDING. H2: PENDING. Joint verdict: PENDING.** No test gain or confidence interval exists yet. Registered rules are unchanged: H1 biased gain two-way 95% LB >=15 pp; H2 debiased gain two-way 95% UB <5 pp. PROVEN requires both; DISPROVEN requires debiased LB >=5 pp; otherwise INCONCLUSIVE.

The analyzer implements 10,000 two-way item/draw bootstrap replicates (seed 12599), conditional item-only intervals, each draw's accuracy and SD, condition accuracy/macro-F1/class-share intervals, and paired D4−B4. Only complete paired item blocks enter gain estimates; available rows still enter per-condition tables. Partial/dev outputs never receive a final verdict.

`results/summary.json` and `results/RESULTS_TABLES.md` currently correctly report **PARTIAL, 0/8,400 test rows**. Reporting was exercised on a synthetic 70-row fixture and on the actual 70 dev benchmark rows, with outputs isolated under `results/synthetic_validation/` and `results/dev_analysis/`. Known zero-gain intervals and zero draw SD passed; duplicate and argmax-corruption rejection passed. Input/overlap/coverage validation passed in partial mode; full coverage validation remains pending by design. Python compile and shell syntax checks passed. Full resumption and supervisor restart behavior were implemented but not exercised against test scoring.

## Figures
- `results/figures/sanity_gate.png`: train-dev accuracy with descriptive 95% intervals and predicted-class shares; explicitly labelled build validation only.

## Limitations
The gate is diagnostic, not a test of few-shot gain. Eighty dev items and five benchmark articles do not establish final accuracy or robust runtime. Gate binomial intervals treat items as iid and are descriptive despite class-balanced sampling. Bootstrap test intervals follow the registered method; six draws give limited information about demonstration variability. Same model and dataset, public-data contamination, near-duplicates, and the biased arm's close +15 pp bar remain limitations. No cross-domain confirmation is claimed. No full run, paid API, GPU allocation, git operation or publication occurred.

## Reproduction and handoff
From this `125b/` directory:

```bash
# Already completed: refuses to overwrite the frozen data.
/workspace/tig-env/bin/python scripts/prepare.py
# Dev-only validation (already completed; existing outputs are preserved).
nice -n 10 /workspace/tig-env/bin/python scripts/run.py --stage build
# Inspect current test status without scoring.
/workspace/tig-env/bin/python scripts/analyze.py
/workspace/tig-env/bin/python scripts/validate.py --allow-partial
# Exercise actual dev rows, separately from test outputs.
/workspace/tig-env/bin/python scripts/analyze.py --predictions results/dev_benchmark.jsonl --output results/dev_analysis
/workspace/tig-env/bin/python scripts/validate.py --dev --allow-partial --predictions results/dev_benchmark.jsonl
```

**Full-run launch command, supplied for the coordinator; NOT executed:**

```bash
nohup bash scripts/run_supervised.sh > results/supervisor.log 2>&1 &
```

The supervisor waits for MemAvailable >=4,500 MB (60-second checks), uses nice 10 and three threads, resumes fsynced rows and permits at most five restarts. Exit 3 from a failed gate stops it. Once the full run finishes, run `scripts/validate.py` without `--allow-partial`, then `scripts/analyze.py`, using `/workspace/tig-env/bin/python`. Review the final registered verdict before writing any claim about debiasing.
