# Local model path problem during the validation stage
Symptom: prepare.py failed before freezing inputs or scoring.
Evidence: the first prepare.py run reported a nonexistent local model directory; the second run froze the inputs successfully.
Root cause: common.py resolved the model directory one parent level too shallow from inside the nested `prompt-layout-rerun/` folder.
Fix/status: corrected the path resolution, then verified the pinned model revision and the download checksums of the local files. The model directory can now be set with `FEWSHOT_MODEL_DIR`. No model weights were copied; no dataset, prompt or statistical change.
