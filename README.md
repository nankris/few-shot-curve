# Few-shot (in-context) learning

Few-shot learning means showing a model a few labelled examples in its prompt without changing its weights.

## Preregistered hypothesis and decision rule
Hypothesis: four examples improve accuracy over zero examples by at least 15 percentage points (pp); the curve then flattens; example selection causes large variation.
Before any model scoring, define rise = mean accuracy(k=4) minus accuracy(k=0), flattening = mean accuracy(k=8) minus mean accuracy(k=4), and large variation = sample standard deviation across the three k=4 draw accuracies >=3 pp.
Use 10,000 paired item bootstrap replicates, fixed seed 12599, holding example draws fixed. PROVEN if the 95% rise CI lies entirely at or above 15 pp, the 95% flattening CI lies entirely within [-5,+5] pp, and draw SD >=3 pp. DISPROVEN if the rise CI upper bound is below 15 pp, the flattening CI lies wholly outside [-5,+5] pp, or observed draw SD <3 pp. Otherwise INCONCLUSIVE. Report component outcomes too; three draws cannot establish a population variance reliably.

## Fixed setup
- Model: Qwen/Qwen3-0.6B, unmodified weights, eval mode, CPU initially; no training, no paid APIs.
- Public data: sh0416/ag_news on Hugging Face (AG News); 300 test items, exactly 75 per class, sampled with seed 125. Training split supplies demonstrations only. This dataset uses labels 1–4 (converted to 0–3) and separate title/description fields (joined with one space).
- k = 0, 1, 2, 4, 8 total examples. Three independent seeded example draws (1250,1251,1252) for k>0; each draw uses a nested sequence of eight examples, two per class. A seeded class permutation repeated twice gives class counts differing by at most one at small k, exact balance at k=4/8.
- Identical 300 test items and prompt instructions in every condition. Demonstrations precede the test article. Article text capped at 128 tokenizer tokens for both demonstrations and test items, fixed before scoring.
- Qwen chat template with thinking disabled. Score conditional log-likelihood of each of four answer labels A/B/C/D (World/Sports/Business/Sci-Tech), choosing the maximum. Verify labels are single tokens; use a single forward pass per prompt and only final-position logits. No free-text generation.
- Mean across draws is the main k>0 estimate. Report each draw, sample variance (pp squared), SD and range. Accuracy 95% CIs use paired item bootstrap (averaging draw correctness for each item); these condition on these three prompts and do not represent uncertainty over all possible example sets. k=0 uses one prompt.
- Cache shared demonstration prefix via KV cache if supported; this changes runtime, not predictions. Save one JSONL record per item/condition for resumption.
- Compare descriptively with a LoRA r16 fine-tune (90.9%) from my [LoRA rank sweep](https://github.com/nankris/lora-rank-sweep) and a linear probe (89%) from my [tiny-model narrow-job study](https://github.com/nankris/tiny-model-narrow-job); these are not controlled comparisons and are not re-run or independently verified.

## Compute and reproduction
Wall-time target <60 minutes; 2 CPU threads; <=7 GB RAM. Colab fallback only if CPU is too slow: a Colab session named `fewshot`, L4, <=2 CU, always stop at end. CPU uses 0 CU. Final compute and exact package/model revisions will be recorded in results/metadata.json.

Run scripts/prepare.py, scripts/run.py, then scripts/analyze.py in a Python environment with the pinned packages in `results/analysis_environment.json`. Scripts are resumable; do not change frozen inputs after results exist.

## Resume and implementation notes
The existing preregistration and frozen inputs were retained on resume. The first CPU attempt exited 137 while loading float32 weights, before predictions; `results/cpu-attempt.json` records this without claiming a confirmed OOM. An earlier L4 attempt also scored zero items because Transformers 5.19 returns a mapping from `apply_chat_template`; the scoring script now extracts its `input_ids`. The expired allocation was replaced using the same session name. These are execution repairs, with no change to prompts, test selection, hypotheses or decision thresholds. Saved logs include failed attempts.

Validation: run `scripts/validate.py` after collecting all 3,900 rows. It checks unique item/condition coverage, truth labels, score argmax, exact text overlap, balanced inputs, and cached versus full-prompt predictions for the first item of each of 13 conditions. `scripts/colab_bootstrap.py`, `colab_start.py`, `colab_monitor.py` and `colab_collect.py` operate only on the `fewshot` Colab runtime folder in the `fewshot` session; upload the frozen inputs and scoring script before starting. Always download outputs and stop the `fewshot` session after the run.

A numerical validation subsequently found a cached/full-prompt prediction mismatch in bfloat16 at k=2, draw 1 (maximum logit difference 0.75). All 1,500 predictions from that attempt were excluded and archived in `results/failed-cache-attempt/`. Final scoring reruns **all conditions** with full-prompt, no-cache forwards in bfloat16 on L4; `prefix_tokens=0` verifies this for every final row. Prefix caching is optional in the script (`--cache`) and was not used for the reported result. The original statement that caching does not change predictions was an intended equivalence that this validation rejected.

## Final results and compute
**Four examples took a 0.6B model from 25.0% to 42.4%.** The paired gain was +17.44 pp (95% CI +13.44 to +21.56); the joint fixed-rule verdict is **DISPROVEN**, because observed k=4 draw SD 2.91 pp falls below 3 pp. The >=15 pp gain and flattening components are individually inconclusive. At k=8 the draw SD is much larger, 12.86 pp. The baseline predicted World on all 300 items; the result is specific to this fixed letter-label prompt.

Final GPU: **NVIDIA L4**, bfloat16, one dedicated Colab session. Final scoring: **145.34 seconds**, 3,900 predictions. **0.43 CU used (observed account balance delta 164.50 → 164.07, rounded to 0.01 CU)** across allocations, including failed attempts; CPU uses 0 CU. The earlier expired allocation accounts for an observed 0.39 CU and the resumed allocation for 0.04 CU. These are account balance observations, not a separately metered per-process cost. The Colab session was explicitly stopped; final rate 0 CU/hour, zero active assignments. Usage and stop logs are in results/. All work from the initial preregistration commit through this report took about 53 minutes, including the interruption and resumption.

Use a Python environment with the pinned packages in `results/analysis_environment.json`. Reproduce data freezing with `python scripts/prepare.py` (existing frozen inputs are preserved); score with `python scripts/run.py --device cuda` in the prepared L4 environment, or the ML venv on CPU if memory permits. Then run `python scripts/validate.py` and `python scripts/analyze.py`. To rerun scoring with a different device or numeric configuration, archive existing predictions first; resumption assumes the same inputs and configuration. Model revision and GPU package versions are in results/metadata.json; local preparation/analysis package versions are in results/analysis_environment.json. The final result excludes results/failed-cache-attempt/. No training, paid API calls or external publishing occurred.

## Follow-up: the prompt-layout re-test (22 Oct 2026)
A fresh re-test with the prompt-layout bug fixed (biased vs corrected layout, 600 fresh items, 6 demo draws, two-way bootstrap CIs). Verdict INCONCLUSIVE: biased-layout 4-shot gain +12.2 pp [+6.3, +17.8]; corrected-layout 4-shot gain -11.0 pp [-14.7, -7.3]. See [prompt-layout-rerun/](prompt-layout-rerun/).

## Controlled follow-up: demonstration presentation
The [presentation ablation](demonstration-presentation/) holds the revised
question, answer tokens, example articles and example order fixed while comparing
chat turns with one-message demonstrations. It reruns every arm on the same
240 articles at the same numerical precision. Its [frozen plan](PLAN.md) and raw
outputs are preserved; this is a controlled subset follow-up, not a fresh-data
replication. The earlier recipe comparison cannot by itself identify debiasing
or an isolated layout mechanism.
