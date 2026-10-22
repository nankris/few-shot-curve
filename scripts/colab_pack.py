import pathlib,tarfile,json
r=pathlib.Path('/content/fewshot/results')
p=r/'predictions.jsonl'
lines=p.read_text().splitlines() if p.exists() else []
print('Rows',len(lines))
assert len(lines)==3900, 'Run not complete; do not stop yet'
with tarfile.open('/content/fewshot-results.tar.gz','w:gz') as tf:
    for f in r.iterdir(): tf.add(f,arcname=f.name)
print('Saved /content/fewshot-results.tar.gz')
