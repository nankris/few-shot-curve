"""Paired two-way bootstrap. Partial estimates never receive a final verdict."""
import os
os.environ['OPENBLAS_NUM_THREADS']='3'; os.environ['OMP_NUM_THREADS']='3'
import argparse
from common import *
import numpy as np
ap=argparse.ArgumentParser(); ap.add_argument('--predictions',type=Path,default=ROOT/'results/predictions.jsonl'); ap.add_argument('--output',type=Path,default=ROOT/'results'); args=ap.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
rows=readrows(args.predictions); keys=[(r['item'],r['condition']) for r in rows]; assert len(keys)==len(set(keys))
assert all(r['condition'] in CONDITIONS and np.argmax(r['label_logits'])==r['prediction'] for r in rows)
lookup={(r['item'],r['condition']):r for r in rows}; items=sorted({r['item'] for r in rows})
complete=[i for i in items if all((i,c) in lookup for c in CONDITIONS)]
full=len(rows)==8400 and len(complete)==600 and all(r.get('split')=='test' for r in rows)
status='COMPLETE' if full else 'PARTIAL'; rng=np.random.default_rng(12599); reps=10000
def ci(a): return np.percentile(a,[2.5,97.5],axis=0).tolist()
def metrics(cm):
    n=cm.sum(axis=(-1,-2)); diag=np.diagonal(cm,axis1=-2,axis2=-1)
    denom=cm.sum(-1)+cm.sum(-2)
    f=np.divide(2*diag,denom,out=np.zeros_like(diag,dtype=float),where=denom!=0).mean(-1)*100
    return diag.sum(-1)/n*100,f,cm.sum(-2)/n[...,None]*100
def boot(y,p):
    codes=y*4+p; indicators=np.eye(16)[codes]; cms=np.bincount(codes,minlength=16).reshape(4,4)
    a=[]; f=[]; s=[]
    for start in range(0,reps,250):
        w=rng.multinomial(len(y),np.full(len(y),1/len(y)),size=min(250,reps-start))
        aa,ff,ss=metrics((w@indicators).reshape(-1,4,4)); a.extend(aa); f.extend(ff); s.extend(ss)
    aa,ff,ss=metrics(cms)
    return dict(n=len(y),accuracy_pp=float(aa),accuracy_ci95=ci(a),macro_f1_pp=float(ff),macro_f1_ci95=ci(f),class_shares_pp=ss.tolist(),class_share_ci95=ci(s))
conditions={}
for c in CONDITIONS:
    rr=[r for r in rows if r['condition']==c]
    if rr: conditions[c]=boot(np.array([r['truth'] for r in rr]),np.array([r['prediction'] for r in rr]))
summary=dict(status=status,created_ist=now(),rows=len(rows),complete_items=len(complete),bootstrap_reps=reps,bootstrap_seed=12599,conditions=conditions,verdict='PENDING — partial/dev data',figures=[])
if complete:
    truth=np.array([lookup[i,'B0']['truth'] for i in complete]); pred=np.array([[lookup[i,c]['prediction'] for c in CONDITIONS] for i in complete])
    assert all(lookup[i,c]['truth']==lookup[i,'B0']['truth'] for i in complete for c in CONDITIONS)
    correct=(pred==truth[:,None]).astype(float)*100
    rng=np.random.default_rng(12599); draws=rng.integers(0,6,size=(reps,6)); bs=[]
    for start in range(0,reps,250):
        w=rng.multinomial(len(complete),np.full(len(complete),1/len(complete)),size=min(250,reps-start)); bs.append(w@correct/len(complete))
    ba=np.concatenate(bs); sampledB=np.take_along_axis(ba[:,1:7],draws,axis=1).mean(1); sampledD=np.take_along_axis(ba[:,8:14],draws,axis=1).mean(1)
    primary={}
    for L,z,sl,sampled in [('B',0,slice(1,7),sampledB),('D',7,slice(8,14),sampledD)]:
        acc=correct[:,sl].mean(0); gain=float(acc.mean()-correct[:,z].mean())
        primary[L]=dict(gain_pp=gain,two_way_ci95=ci(sampled-ba[:,z]),item_only_ci95=ci(ba[:,sl].mean(1)-ba[:,z]),draw_accuracies_pp=acc.tolist(),draw_sd_pp=float(acc.std(ddof=1)),mean_accuracy_pp=float(acc.mean()),mean_accuracy_two_way_ci95=ci(sampled),baseline_accuracy_pp=float(correct[:,z].mean()))
    h1=primary['B']['two_way_ci95'][0]>=15; h2=primary['D']['two_way_ci95'][1]<5; dis=primary['D']['two_way_ci95'][0]>=5
    summary.update(primary=primary,D4_minus_B4=dict(difference_pp=float(correct[:,8:14].mean()-correct[:,1:7].mean()),two_way_ci95=ci(sampledD-sampledB),item_only_ci95=ci(ba[:,8:14].mean(1)-ba[:,1:7].mean(1))),components=dict(H1=h1,H2=h2,debiased_LB_at_least_5=dis))
    if full: summary['verdict']='PROVEN' if h1 and h2 else ('DISPROVEN' if dis else 'INCONCLUSIVE')
dump(args.output/'summary.json',summary)
lines=[f'# {status}: prompt-layout re-test results',f'\nRows: {len(rows)}/8400; complete paired items: {len(complete)}/600. Seed 12599; 10,000 percentile bootstrap replicates. Accuracy/F1 in percent; class order World, Sports, Business, Science/Technology. Partial estimates are descriptive only.', '\n| Condition | n | Accuracy [95% CI] | Macro-F1 [95% CI] | Shares % (95% CI per class) |','|---|---:|---|---|---|']
for c,s in conditions.items():
    shares='; '.join(f'{s["class_shares_pp"][j]:.2f} [{s["class_share_ci95"][0][j]:.2f}, {s["class_share_ci95"][1][j]:.2f}]' for j in range(4))
    lines.append(f'| {c} | {s["n"]} | {s["accuracy_pp"]:.2f} {s["accuracy_ci95"]} | {s["macro_f1_pp"]:.2f} {s["macro_f1_ci95"]} | {shares} |')
if complete:
    lines+=['\n| Layout | Gain pp | Two-way 95% CI | Item-only 95% CI | Draw SD pp |','|---|---:|---|---|---:|']
    for L,s in primary.items(): lines.append(f'| {L} | {s["gain_pp"]:.2f} | {s["two_way_ci95"]} | {s["item_only_ci95"]} | {s["draw_sd_pp"]:.2f} |')
    lines += ['\nD4−B4: '+json.dumps(summary['D4_minus_B4']), '\nComponents: '+json.dumps(summary['components'])]
lines += ['\nVerdict: '+summary['verdict'],'\nNo figures generated. CIs condition on this sampled dataset; two-way intervals additionally resample the six demonstration draws.']
(args.output/'RESULTS_TABLES.md').write_text('\n'.join(lines)+'\n'); print(status,len(rows),'rows;',summary['verdict'])
