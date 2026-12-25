"""Leave-one-demonstration-set-out sensitivity, using only saved predictions."""
import csv, hashlib, json, resource, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
start, cpu = time.monotonic(), time.process_time()
source = ROOT / 'demonstration-presentation/results/predictions.jsonl'
rows = [json.loads(line) for line in source.read_text().splitlines()]
lookup = {(r['item'], r['condition']): r for r in rows}
items = json.loads((ROOT/'demonstration-presentation/results/selection.json').read_text())['indices']
assert len(rows) == len(lookup) == len(items)*13 == 3120
truth = np.array([lookup[i, 'zero']['truth'] for i in items])
for r in rows:
    assert r['prediction'] == np.argmax(r['label_logits'])
    assert r['truth'] == lookup[r['item'], 'zero']['truth']
raw=[]
diff=np.empty((len(items),6))
for j,i in enumerate(items):
    for d in range(6):
        a,b=lookup[i,f'inline_{d}'],lookup[i,f'chat_{d}']
        diff[j,d]=int(a['prediction']==a['truth'])-int(b['prediction']==b['truth'])
        raw.append(dict(item=i,dataset_index=a['dataset_index'],truth=a['truth'],set=d+1,
                        inline_prediction=a['prediction'],chat_prediction=b['prediction'],difference=int(diff[j,d])))
with (OUT/'paired_outputs.jsonl').open('x') as f:
    for r in raw: f.write(json.dumps(r)+'\n')
boot=np.empty((6,10000)); panels=[]
for omitted in range(6):
    panel=diff[:,np.arange(6)!=omitted]
    rng=np.random.default_rng(20261026)
    for b in range(10000):
        ii=np.concatenate([rng.choice(np.flatnonzero(truth==c),sum(truth==c),replace=True) for c in range(4)])
        dd=rng.integers(0,5,5)
        boot[omitted,b]=100*panel[ii][:,dd].mean()
    panels.append(dict(omitted_set=omitted+1,n_items=len(items),n_sets=5,estimate_pp=100*float(panel.mean()),ci95_pp=np.percentile(boot[omitted],[2.5,97.5]).tolist()))
np.save(OUT/'bootstrap_replicates.npy',boot)
s=dict(source=str(source.relative_to(ROOT)),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
       plan_sha256=hashlib.sha256((ROOT/'PLAN.md').read_bytes()).hexdigest(),n_predictions=len(rows),n_pairs=len(raw),
       bootstrap_seed=20261026,bootstrap_replicates=10000,panels=panels,
       robust_to_single_set_removal=all(p['estimate_pp']<0 and p['ci95_pp'][1]<0 for p in panels),
       estimate_range_pp=[min(p['estimate_pp'] for p in panels),max(p['estimate_pp'] for p in panels)],
       upper_endpoint_range_pp=[min(p['ci95_pp'][1] for p in panels),max(p['ci95_pp'][1] for p in panels)],
       compute=dict(wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024))
(OUT/'summary.json').write_text(json.dumps(s,indent=2)+'\n')
print(json.dumps(s,indent=2))
