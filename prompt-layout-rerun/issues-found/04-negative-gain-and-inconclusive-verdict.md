# Few-shot hurt the corrected prompt; rule did not anticipate it
Symptom: D gain is -10.97 pp [-14.69, -7.31] (D0 85.5% to D4 mean 74.5%). H2 (UB < +5) is met trivially; H1 (B gain LB >= +15) fails (LB +6.28, estimate +12.17). Frozen rule gives INCONCLUSIVE.
Evidence: results/summary.json (primary, components, verdict); independent recompute with `scripts/spotcheck.py` (see RESULTS.md). D4 over-predicts Business (32-43%) and under-predicts Sci-Tech (9-17%), results/RESULTS_TABLES.md.
Root cause: unknown. The pre-registration assumed few-shot gain on the corrected layout would be near zero, not strongly negative. Possible factors (untested): demo-induced label prior, chat-turn format for demos, 0.6B model size.
Status: reported as registered. Not reinterpreted into PROVEN. A follow-up would need its own pre-registration (e.g., a registered test of D4 < D0).
