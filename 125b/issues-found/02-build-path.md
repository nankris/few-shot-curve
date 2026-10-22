# Initial local model path resolution
Symptom: prepare.py failed before freezing inputs or scoring.
Evidence: _agent_logs/prepare.log reports nonexistent local path under repos/125-few-shot-curve/126-eval-noise-two-points; prepare-fixed.log records successful freeze.
Root cause: common.py resolved one parent too shallow in nested 125b directory.
Fix/status: corrected to ROOT.parents[2], verified exact requested absolute path and pinned local model download checksums. No model weights copied; no dataset/prompt/statistical change.
