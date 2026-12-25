"""Independently reconstruct published estimates and paired percentile intervals."""
import collections, json, time, resource
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent
out=Path(__file__).resolve().parent
start=time.monotonic(); cpu=time.process_time()
def read(p): return [json.loads(l) for l in (R/p).read_text().splitlines()]
h=read('results/predictions.jsonl')
hist={str(k):dict(n=len([r for r in h if r['k']==k]),accuracy_pp=100*np.mean([r['prediction']==r['truth'] for r in h if r['k']==k])) for k in [0,4]}
hist['all_world']=all(r['prediction']==0 for r in h if r['k']==0)
e=read('prompt-layout-rerun/results/predictions.jsonl'); lookup={(r['item'],r['condition']):r for r in e}
cs=['B0']+[f'B4_{d}' for d in range(6)]+['D0']+[f'D4_{d}' for d in range(6)]
items=sorted({r['item'] for r in e}); assert len(items)==600 and len(lookup)==len(e)==8400
correct=np.array([[lookup[i,c]['prediction']==lookup[i,c]['truth'] for c in cs] for i in items],float)*100
rng=np.random.default_rng(12599); draws=rng.integers(0,6,size=(10000,6)); bs=[]
for k in range(0,10000,250):
    w=rng.multinomial(600,np.full(600,1/600),size=250); bs.append(w@correct/600)
ba=np.concatenate(bs); early={}
for name,z,sl in [('original',0,slice(1,7)),('revised',7,slice(8,14))]:
    samples=np.take_along_axis(ba[:,sl],draws,axis=1).mean(1)-ba[:,z]
    early[name]=dict(zero_pp=correct[:,z].mean(),four_pp=correct[:,sl].mean(),gain_pp=correct[:,sl].mean()-correct[:,z].mean(),ci95_pp=np.percentile(samples,[2.5,97.5]).tolist())
rows=read('demonstration-presentation/results/predictions.jsonl'); lookup={(r['item'],r['condition']):r for r in rows}
items=json.loads((R/'demonstration-presentation/results/selection.json').read_text())['indices']
y=np.array([lookup[i,'zero']['truth'] for i in items]); n=len(items)
assert len(rows)==len(lookup)==3120
assert all(r['prediction']==np.argmax(r['label_logits']) for r in rows)
a={arm:np.array([[lookup[i,'zero' if arm=='zero' else f'{arm}_{d}']['prediction']==t for d in range(6)] for i,t in zip(items,y)],float) for arm in ['zero','chat','inline']}
a.update({f'{x}_minus_{y}':a[x]-a[y] for x,y in [('inline','chat'),('chat','zero'),('inline','zero')]})
rng=np.random.default_rng(20261024); boot={k:[] for k in a}
for b in range(10000):
    ii=np.concatenate([rng.choice(np.flatnonzero(y==c),sum(y==c),replace=True) for c in range(4)])
    dd=rng.integers(0,6,6)
    for k,v in a.items(): boot[k].append(100*v[ii][:,dd].mean())
follow={k:dict(estimate_pp=100*v.mean(),ci95_pp=np.percentile(boot[k],[2.5,97.5]).tolist(),set_pp=(100*v.mean(0)).tolist()) for k,v in a.items()}
saved=json.loads((R/'demonstration-presentation/results/summary.json').read_text())
for k,v in follow.items():
    s=saved['accuracy' if k in ['zero','chat','inline'] else 'contrasts'][k]
    assert np.allclose(v['ci95_pp'],s['ci95_pp']) and np.isclose(v['estimate_pp'],s['estimate_pp'])
summary=dict(historical=hist,earlier=early,followup=follow,n_items=n,n_sets=6,n_predictions=len(rows),class_counts=np.bincount(y).tolist(),zero_correct=int(a['zero'][:,0].sum()),sets_worse=int(sum(a['inline_minus_chat'].mean(0)<0)),compute=dict(wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024))
(out/'recomputed_numbers.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
