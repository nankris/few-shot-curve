"""Independent count-based check of reported estimates and selected examples."""
import json,collections,math
from pathlib import Path
root=Path(__file__).resolve().parent; out=root/'results'
s=json.loads((out/'summary.json').read_text()); inputs=json.loads((root.parent/'prompt-layout-rerun/data/inputs.json').read_text())
rows=list(map(json.loads,(out/'predictions.jsonl').read_text().splitlines()))
counts=collections.Counter(); totals=collections.Counter(); classes=collections.Counter(); keys=set()
for r in rows:
    k=(r['item'],r['condition']); assert k not in keys; keys.add(k)
    counts[r['condition']]+=int(r['prediction']==r['truth']); totals[r['condition']]+=1
    assert r['prediction']==max(range(4),key=lambda j:r['label_logits'][j])
    if r['condition']=='zero': classes[r['truth']]+=1
assert len(rows)==s['n_predictions']==s['n_items']*13
assert len(classes)==4 and len(set(classes.values()))==1
acc={'zero':100*counts['zero']/totals['zero']}
for a in ['chat','inline']: acc[a]=sum(100*counts[f'{a}_{d}']/totals[f'{a}_{d}'] for d in range(6))/6
for a,value in acc.items(): assert math.isclose(value,s['accuracy'][a]['estimate_pp'],abs_tol=1e-10)
for key in s['contrasts']:
    a,b=key.split('_minus_'); assert math.isclose(acc[a]-acc[b],s['contrasts'][key]['estimate_pp'],abs_tol=1e-10)
assert all(sorted(x['label'] for x in draw)==[0,1,2,3] for draw in inputs['draws'])
report=dict(passed=True,rows=len(rows),n_items=s['n_items'],class_counts=dict(classes),correct_counts=dict(counts),accuracy_pp=acc,checks=['unique coverage','balanced sample','argmax','independent accuracy and contrasts','balanced demonstrations'])
(out/'validation.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
