# FINAL — 125b-build (22 Oct 2026 IST)

**Status: BUILD + VALIDATE COMPLETE. Full experiment NOT launched; zero test items scored.**

- Pre-registration written before scoring; 600 frozen test items (150/class), six demo draws, 80 train-dev items. All exclusion and dev/demo overlap checks pass. All 300 original 125 articles matched; 2,496 eligible test items before selection.
- **Sanity gate PASS:** D0 **66/80 = 82.5%**, descriptive exact binomial 95% CI **72.4–90.1%**. Predicted shares World/Sports/Business/Sci-Tech: **22.5 / 25.0 / 27.5 / 25.0%**. Maximum share **27.5%**. B0 **20/80 = 25.0%**, CI **16.0–35.9%**; shares **100 / 0 / 0 / 0%**.
- **Cache check PASS:** 120 comparisons (10 dev items × 12 four-shot conditions), maximum absolute label-logit difference **0.0000762939 <=0.001**, identical argmax **120/120**. Cache enabled for later full scoring.
- **Timing:** 70 dev rows in **30.490 s**, **0.43557 s/row**, projected **1.0163 hours** for 8,400 rows with warm caches. Startup/cache preparation and shared-CPU variation excluded; keep the original 3–4 h planning headroom. Peak RSS **3,904.67 MiB / 3.81 GiB**. CPU **0 CU**.
- Synthetic and real-dev analysis/validation passed; duplicate/argmax rejection and zero-gain CI tests passed. Empty test report correctly says PARTIAL, 0/8,400. Completed-build resume check passes without reloading the model. Python compilation and shell syntax checks pass. Supervisor restart/full prediction resumption code is not end-to-end tested because full scoring is not authorized.

Files created under `125b/`: `README.md`, `RESULTS.md`, `.gitignore`; `scripts/{common,prepare,run,analyze,validate,verify_model,test_reporting,plot_gate}.py`, `scripts/run_supervised.sh`; `data/inputs.json`; `results/{metadata,sanity_gate,cache_check,benchmark,model_verification,build_manifest,summary}.json`, `results/dev_benchmark.jsonl`, `results/RESULTS_TABLES.md`, `results/figures/sanity_gate.png`; isolated `results/synthetic_validation/`, `results/dev_analysis/`; issues index and two issue reports; `_agent_logs/` notes and command outputs. No model weights copied, no original user files modified, no git or publishing.

**Exact launch command** (from `125b/`, for the coordinator; NOT executed):

```bash
nohup bash scripts/run_supervised.sh > results/supervisor.log 2>&1 &
```

Remaining: coordinator launches full run; then `/workspace/tig-env/bin/python scripts/validate.py` and `/workspace/tig-env/bin/python scripts/analyze.py`. H1, H2 and joint verdict remain PENDING until all 8,400 real test rows exist. See RESULTS.md for reproduction and limitations.
