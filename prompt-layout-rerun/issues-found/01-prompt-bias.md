# Original prompt bias reproduced on train dev
Symptom: B0 predicts World for every dev article.
Evidence: results/sanity_gate.json: 80/80 World, 20/80 correct (25.0%). D0 is 66/80 correct (82.5%), shares 22.5%, 25.0%, 27.5%, 25.0%.
Root cause: original option-first bare-letter response position; the corrected article-first layout and assistant prefill remove the observed degeneracy. This gate alone does not establish the mechanism or few-shot gain.
Fix/status: expected control phenomenon; retain B unmodified. D passes the preregistered sanity gate. The full test comparison had not yet been run at this stage.

## Status update 22 Oct 2026 09:37 IST (full run)
Confirmed on 600 fresh test items: B0 = 25.0% [21.7, 28.5], 100% World; D0 = 85.5% [82.7, 88.2], shares 20/26/24/30. Layout alone moves zero-shot accuracy by 60.5 pp. See [RESULTS.md](../RESULTS.md).
