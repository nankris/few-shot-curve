# Does demonstration presentation change the result?

Controlled follow-up to the negative four-example result. Frozen design and power
reasoning: [PLAN.md](../PLAN.md), dated 24 October 2026. Hypothesis: inline examples
recover more than five percentage points compared with separate chat turns.
Success requires the paired two-way 95% bootstrap lower bound above five points;
an upper bound below five rejects that magnitude, otherwise inconclusive.

Use the same revised question, assistant prefill, label tokens, demonstration
articles and order. Change only whether solved questions appear inside one user
message or in separate user/assistant turns. This intervention necessarily changes
chat boundaries and token positions. It does not isolate a particular attention
mechanism. All arms rerun in CPU bfloat16, without prefix caching. Earlier float32
scores are context, not inputs to the primary contrast.

The sample is the first sixty articles per class from the saved randomized test
pool, with six existing demonstration sets. This is a previously evaluated sample.
The development-only timing pilot can reduce it to thirty per class if projected
scoring exceeds three hours. Sampling is fixed before any new test scoring.

Reproduce from the repository root using the environment's Python executable:

```bash
python demonstration-presentation/run.py --pilot
python demonstration-presentation/run.py
python demonstration-presentation/analyze.py
```

Run scoring with two threads and a 3 GB process memory limit. Each scoring call
stops after twenty minutes; repeat until complete. Existing rows are retained.
The local model path is read from the earlier frozen input manifest. Install the
versions recorded in results/metadata.json; use the model revision recorded there.
No new download or training is required.

Raw outputs include development timing, every test label logit, selection indices,
exact prompt examples, software versions and per-invocation compute. Analysis
checks complete unique coverage and score argmax, then resamples items within
class and demonstration sets independently, paired across arms (10,000 replicates,
seed 20261024). See results/summary.json and results/results.png.

The `precision_context` field is descriptive: it compares the same subset with
old float32 predictions, but the old execution also used prefix caching and
older software. It does not isolate numeric precision as a causal factor.
`validate.py` independently recomputes estimates from integer correct counts.
`render.py` uses the shared table renderer and Matplotlib to plot each matched set.


## Compute accounting
An interrupted invocation has saved predictions but no timing footer. The summary
reports all saved test-forward seconds separately from recorded invocation wall
time. Recorded peak RSS is not a complete historical peak measurement. Scoring
resumes under the same two-thread memory-limited wrapper and software contract.

## Scope of this continuation
The earlier review proposed a broader example-count and equivalence study. The
completed fresh-item comparison already found substantial harm, so this follow-up
prioritizes the unresolved presentation confound. It does not implement the
suggested eight-example sweep or establish equivalence within two points.

## Pinned scoring environment

- Model: `Qwen/Qwen3-0.6B`, revision `c1899de289a04d12100db370d81485cdf75e47ca`.
- PyTorch: `2.14.1+cpu`; Transformers: `5.20.2`.
- Label token IDs and exact rendered prompts: `results/metadata.json`.
- Frozen source text and demonstration selection: `../prompt-layout-rerun/data/inputs.json`.

Timing is elapsed time, not process CPU time. One forward recorded over ten
thousand seconds, so the between-forward checkpoint exceeded its intended
invocation limit. See `issues-found/04-interrupted-compute-accounting.md` in the
repository root. All predictions are retained; the summary includes median and
maximum row elapsed times so this anomaly is visible.


## Completed result
One-message examples score 67.1%, chat examples 75.6%, and zero examples 84.6%.
The paired one-message minus chat change is −8.5 points (95% CI −14.3 to −2.9),
rejecting the preregistered recovery of more than five points. All 3,120 rows pass
coverage and independent count checks. See [RESULTS.md](RESULTS.md).
