import pathlib,json,os
r=pathlib.Path('/content/fewshot/results')
p=r/'predictions.jsonl'
lines=p.read_text().splitlines() if p.exists() else []
print('Rows:',len(lines))
if lines: print('Last:',lines[-1])
p=r/'gpu-run.log'
print(p.read_text()[-2500:] if p.exists() else 'No GPU log yet')
