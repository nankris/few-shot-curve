"""Wait at most ten minutes for this experiment, then pack complete outputs."""
import pathlib, tarfile, time

root = pathlib.Path('/content/fewshot')
deadline = time.monotonic() + 600
while True:
    p = root / 'results/predictions.jsonl'
    n = len(p.read_text().splitlines()) if p.exists() else 0
    if n == 3900:
        break
    log = root / 'results/gpu-run.log'
    tail = log.read_text()[-2500:] if log.exists() else ''
    if 'Traceback' in tail or time.monotonic() > deadline:
        raise RuntimeError(f'{n} predictions; {tail}')
    time.sleep(5)
with tarfile.open('/content/fewshot-results.tar.gz', 'w:gz') as tf:
    for f in (root / 'results').iterdir():
        tf.add(f, arcname=f.name)
print('Packed all 3900 predictions and run metadata.')
