"""Validate full coverage and compute frozen paired stratified bootstrap."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent; out=ROOT/'results'
data=json.loads((ROOT.parent/'prompt-layout-rerun/data/inputs.json').read_text())
selection=json.loads((out/'selection.json').read_text()); items=selection['indices']; n=len(items)
rows=[json.loads(l) for l in (out/'predictions.jsonl').read_text().splitlines()]
conditions=['zero']+[f'{a}_{d}' for d in range(6) for a in ['chat','inline']]
lookup={(r['item'],r['condition']):r for r in rows}
assert len(rows)==len(lookup)==n*13
assert set(lookup)=={(i,c) for i in items for c in conditions}
for r in rows:
    assert r['truth']==data['test'][r['item']]['label']
    assert r['dataset_index']==data['test'][r['item']]['dataset_index']
    assert np.isfinite(r['label_logits']).all()
    assert r['prediction']==np.argmax(r['label_logits'])
y=np.array([data['test'][i]['label'] for i in items]); zero=np.array([lookup[i,'zero']['prediction']==t for i,t in zip(items,y)])
arrays={'zero':np.repeat(zero[:,None],6,axis=1)}
for arm in ['chat','inline']: arrays[arm]=np.array([[lookup[i,f'{arm}_{d}']['prediction']==t for d in range(6)] for i,t in zip(items,y)])
contrasts={'inline_minus_chat':arrays['inline'].astype(float)-arrays['chat'], 'chat_minus_zero':arrays['chat'].astype(float)-arrays['zero'],'inline_minus_zero':arrays['inline'].astype(float)-arrays['zero']}
rng=np.random.default_rng(20261024); boot={k:[] for k in [*arrays,*contrasts]}
for _ in range(10000):
    ii=np.concatenate([rng.choice(np.flatnonzero(y==c),sum(y==c),replace=True) for c in range(4)]); dd=rng.integers(0,6,6)
    for k,a in {**arrays,**contrasts}.items(): boot[k].append(float(a[ii][:,dd].mean()*100))
def stats(k,a): return dict(estimate_pp=float(a.mean()*100),ci95_pp=np.percentile(boot[k],[2.5,97.5]).tolist(),draw_accuracy_pp=(a.mean(axis=0)*100).tolist())
summary=dict(n_items=n,n_draws=6,n_predictions=len(rows),bootstrap_replicates=10000,bootstrap_seed=20261024,accuracy={k:stats(k,a) for k,a in arrays.items()},contrasts={k:stats(k,a) for k,a in contrasts.items()})
ci=summary['contrasts']['inline_minus_chat']['ci95_pp']; summary['primary_verdict']='supported' if ci[0]>5 else 'rejected_magnitude' if ci[1]<5 else 'inconclusive'
for k in ['chat_minus_zero','inline_minus_zero']:
    ci=summary['contrasts'][k]['ci95_pp']; summary['contrasts'][k]['direction']='harm' if ci[1]<0 else 'benefit' if ci[0]>0 else 'unresolved'
summary['class_shares']={arm:np.bincount([lookup[i,'zero' if arm=='zero' else f'{arm}_{d}']['prediction'] for i in items for d in (range(1) if arm=='zero' else range(6))],minlength=4).tolist() for arm in arrays}
# Descriptive numeric-precision check on the exact same subset and old conditions.
old={(r['item'],r['condition']):r for r in map(json.loads,(ROOT.parent/'prompt-layout-rerun/results/predictions.jsonl').read_text().splitlines())}
summary['precision_context']={}
for arm in ['zero','chat']:
    pairs=[(lookup[i,'zero' if arm=='zero' else f'chat_{d}'],old[i,'D0' if arm=='zero' else f'D4_{d}']) for i in items for d in (range(1) if arm=='zero' else range(6))]
    summary['precision_context'][arm]=dict(n=len(pairs),prediction_disagreements=sum(a['prediction']!=b['prediction'] for a,b in pairs),old_fp32_accuracy_pp=100*np.mean([b['prediction']==b['truth'] for a,b in pairs]))
compute=[json.loads(l) for l in (out/'compute.jsonl').read_text().splitlines()]
summary['compute']=dict(recorded_invocation_wall_seconds=sum(r['seconds'] for r in compute),recorded_peak_rss_mb=max(r['max_rss_mb'] for r in compute),test_forward_seconds=sum(r['seconds'] for r in rows),median_row_wall_seconds=float(np.median([r['seconds'] for r in rows])),max_row_wall_seconds=max(r['seconds'] for r in rows),rows_over_60_seconds=sum(r['seconds']>60 for r in rows),rows_with_compute_footer=sum(r['rows_added'] for r in compute if not r['pilot']),test_rows=len(rows),timing_note='Interrupted invocation has no footer; forward times cover all rows, invocation wall time and peak RSS are incomplete.',cu=0)
(out/'summary.json').write_text(json.dumps(summary,indent=2))
lines=['| Presentation | Accuracy (95% CI) | Change from zero (95% CI), points |','|---|---:|---:|']
for arm,name in [('zero','No examples'),('chat','Four examples: chat turns'),('inline','Four examples: one message')]:
    a=summary['accuracy'][arm]; lo,hi=a['ci95_pp']; acc=f"{a['estimate_pp']:.1f}% [{lo:.1f}, {hi:.1f}]"
    change='Reference'
    if arm!='zero':
        a=summary['contrasts'][arm+'_minus_zero'];lo,hi=a['ci95_pp'];change=f"{a['estimate_pp']:+.1f} [{lo:+.1f}, {hi:+.1f}]"
    lines.append(f'| {name} | {acc} | {change} |')
(out/'results.md').write_text('\n'.join(lines)+'\n')
print(json.dumps(summary,indent=2))
