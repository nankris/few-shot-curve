# Validation stage: pipeline validated; test items not yet scored

**Question:** Was the original run's few-shot gain mostly correction of a biased prompt, rather than a gain that persists under the corrected layout?

**Status:** Pipeline and train-dev validation complete. **Zero test items scored at this stage; no final hypothesis verdict.** The original run's results are untouched. This is a separately preregistered re-test, not a replacement interpretation of the old result.

This file is the snapshot written at the end of the validation stage; the final results are in [RESULTS.md](RESULTS.md).

## Setup and frozen sample
Qwen/Qwen3-0.6B, revision `c1899de289a04d12100db370d81485cdf75e47ca`, a local copy of the weights from my [eval-noise-two-points study](https://github.com/nankris/eval-noise-two-points), CPU float32, 3 threads, nice 10, no generation, 0 CU. Local revision/download checksums verified for all seven model/tokenizer files. Test sample: 600 fresh AG News test items, 150/class, seed 1255; six four-demo train draws (12550–12555); 80 train-dev gate items, 20/class, seed 1256. Articles capped at 128 tokens. Fourteen conditions per test item, 8,400 rows planned.

The exclusion pools from the eval-noise-two-points study contain 1,000 + 4,000 unique indices. All 300 of the original run's texts matched; 2,496 test items remained eligible. Frozen test overlap with exclusions is zero. Dev/demo index overlap and normalized raw/capped text overlap across test, demos and dev are zero. All 600 selected test texts are unique. Inputs, source hashes, fingerprints and sample text hashes: `data/inputs.json`.

## Real train-dev validation (22 Oct 2026 IST)

| Layout | Correct / n | Accuracy | Descriptive exact binomial 95% CI | Predicted shares: World / Sports / Business / Sci-Tech |
|---|---:|---:|---|---|
| B0: original biased prompt | 20 / 80 | 25.0% | 16.0–35.9% | 100 / 0 / 0 / 0% |
| D0: corrected prompt | 66 / 80 | 82.5% | 72.4–90.1% | 22.5 / 25.0 / 27.5 / 25.0% |

**Sanity gate PASS:** D0 >=70% accuracy and max class share 27.5% <=40%. B0's all-World predictions reproduce the intended control phenomenon.

**Cache check PASS:** 10 dev items × all 12 four-shot conditions = 120 comparisons, each comparing full and cached fp32 forwards. Maximum absolute label-logit difference **0.0000762939**, below 0.001; identical argmax in **120/120** comparisons. All four candidate label logits were checked. Cache enabled for the later full run. Evidence: `results/cache_check.json`.

**Timing:** first 5 dev items × 14 conditions = 70 actual rows; **30.490 seconds**, **0.43557 s/row**, **1.0163 projected scoring hours** for 8,400 rows. This is a warm-cache estimate, not a completed-run measurement; it excludes model loading and prefix population. Gate took 72.80 s; cache check took 381.33 s. The shared CPU showed substantial timing variability (last cache-condition interval about 189 s). Retain planning headroom rather than replacing the original 3–4-hour budget with a promise. Peak observed RSS **3,904.67 MiB (3.81 GiB)**, below the 5 GB ceiling. Before loading, memory availability passed the 4,500 MB guard. Evidence: `results/benchmark.json`.

## Statistical verdict and reporting checks
**H1: PENDING. H2: PENDING. Joint verdict: PENDING.** No test gain or confidence interval exists yet. Registered rules are unchanged: H1 biased gain two-way 95% LB >=15 pp; H2 debiased gain two-way 95% UB <5 pp. PROVEN requires both; DISPROVEN requires debiased LB >=5 pp; otherwise INCONCLUSIVE.

The analyzer implements 10,000 two-way item/draw bootstrap replicates (seed 12599), conditional item-only intervals, each draw's accuracy and SD, condition accuracy/macro-F1/class-share intervals, and paired D4−B4. Only complete paired item blocks enter gain estimates; available rows still enter per-condition tables. Partial/dev outputs never receive a final verdict.

`results/summary.json` and `results/RESULTS_TABLES.md` currently correctly report **PARTIAL, 0/8,400 test rows**. Reporting was exercised on a synthetic 70-row fixture and on the actual 70 dev benchmark rows, with outputs isolated under `results/synthetic_validation/` and `results/dev_analysis/`. Known zero-gain intervals and zero draw SD passed; duplicate and argmax-corruption rejection passed. Input/overlap/coverage validation passed in partial mode; full coverage validation remains pending by design. Python compile and shell syntax checks passed. Full resumption and supervisor restart behavior were implemented but not exercised against test scoring at this stage.

## Figures
- `results/figures/sanity_gate.png`: train-dev accuracy with descriptive 95% intervals and predicted-class shares; explicitly labelled validation stage only.

## Limitations
The gate is diagnostic, not a test of few-shot gain. Eighty dev items and five benchmark articles do not establish final accuracy or robust runtime. Gate binomial intervals treat items as iid and are descriptive despite class-balanced sampling. Bootstrap test intervals follow the registered method; six draws give limited information about demonstration variability. Same model and dataset, public-data contamination, near-duplicates, and the biased arm's close +15 pp bar remain limitations. No cross-domain confirmation is claimed. No full run, paid API or GPU allocation occurred at this stage.

## Reproduction
From this `prompt-layout-rerun/` directory:

```bash
# Already completed: refuses to overwrite the frozen data.
python scripts/prepare.py
# Dev-only validation (already completed; existing outputs are preserved).
nice -n 10 python scripts/run.py --stage build
# Inspect current test status without scoring.
python scripts/analyze.py
python scripts/validate.py --allow-partial
# Exercise actual dev rows, separately from test outputs.
python scripts/analyze.py --predictions results/dev_benchmark.jsonl --output results/dev_analysis
python scripts/validate.py --dev --allow-partial --predictions results/dev_benchmark.jsonl
```

**Full-run launch command (not executed at this stage):**

```bash
nohup bash scripts/run_supervised.sh > results/supervisor.log 2>&1 &
```

The supervisor waits for MemAvailable >=4,500 MB (60-second checks), uses nice 10 and three threads, resumes fsynced rows and permits at most five restarts. Exit 3 from a failed gate stops it. Once the full run finishes, run `scripts/validate.py` without `--allow-partial`, then `scripts/analyze.py`, using the same Python environment. Read the final registered verdict before drawing any conclusion about debiasing.
