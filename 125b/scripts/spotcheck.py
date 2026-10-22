"""Independent recomputation of key 125b numbers from results/predictions.jsonl (no analyze.py code reused)."""
import json, collections
import numpy as np
R=[json.loads(l) for l in open('results/predictions.jsonl')]
assert len(R)==8400 and len({(r['item'],r['condition']) for r in R})==8400
acc=collections.defaultdict(list); pred=collections.defaultdict(list); truth={}
for r in R:
    acc[r['condition']].append(r['prediction']==r['truth']); pred[r['condition']].append(r['prediction']); truth[r['item']]=r['truth']
A={c:100*np.mean(v) for c,v in acc.items()}
for c in ['B0','D0']: print(c,round(A[c],3))
for L,z in [('B','B0'),('D','D0')]:
    d=[A[f'{L}4_{i}'] for i in range(6)]
    print(L,'draws',[round(x,2) for x in d],'mean',round(np.mean(d),3),'sd',round(np.std(d,ddof=1),3),'gain',round(np.mean(d)-A[z],3))
    print(' class shares draw-avg', [round(100*np.mean([np.mean(np.array(pred[f"{L}4_{i}"])==k) for i in range(6)]),1) for k in range(4)])
print('D4-B4',round(np.mean([A[f'D4_{i}'] for i in range(6)])-np.mean([A[f'B4_{i}'] for i in range(6)]),3))
# item-only bootstrap, own implementation (different seed, per-replicate resampling)
rng=np.random.default_rng(7)
C={c:np.array(acc[c],float) for c in acc}  # ordered by file order; align by item
byitem={c:np.zeros(600) for c in acc}
for r in R: byitem[r['condition']][r['item']]=float(r['prediction']==r['truth'])
for L,z in [('B','B0'),('D','D0')]:
    g=np.mean([byitem[f'{L}4_{i}'] for i in range(6)],axis=0)-byitem[z]
    bs=[g[rng.integers(0,600,600)].mean()*100 for _ in range(10000)]
    print(L,'item-only gain CI',np.percentile(bs,[2.5,97.5]).round(2))
    # two-way
    G=np.stack([byitem[f'{L}4_{i}']-byitem[z] for i in range(6)])  # 6x600
    tw=[]
    for _ in range(10000):
        it=rng.integers(0,600,600); dr=rng.integers(0,6,6); tw.append(G[dr][:,it].mean()*100)
    print(L,'two-way gain CI (own impl, diff seed)',np.percentile(tw,[2.5,97.5]).round(2))
