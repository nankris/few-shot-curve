"""Analyze all frozen conditions without selecting favorable prompts."""
import json,pathlib,csv,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=pathlib.Path(__file__).resolve().parents[1]; O=R/'results'
rows=[json.loads(x) for x in (O/'predictions.jsonl').read_text().splitlines()]
assert len(rows)==3900,len(rows)
assert len({(r['k'],r['draw'],r['item']) for r in rows})==3900
mats={k:np.zeros((1 if k==0 else 3,300)) for k in [0,1,2,4,8]}
for r in rows: mats[r['k']][max(r['draw'],0),r['item']]=r['correct']
rng=np.random.default_rng(12599); idx=rng.integers(0,300,(10000,300))
boot={k:a.mean(0)[idx].mean(1)*100 for k,a in mats.items()}
def ci(a): return np.percentile(a,[2.5,97.5]).tolist()
summary=[]
for k,a in mats.items():
    acc=a.mean(1)*100
    summary.append(dict(k=k,accuracy_pct=float(acc.mean()),ci95_pct=ci(boot[k]),draw_accuracies_pct=acc.tolist(),draw_sample_variance_pp2=float(np.var(acc,ddof=1)) if k else None,draw_sample_sd_pp=float(np.std(acc,ddof=1)) if k else None,draw_range_pp=float(np.ptp(acc)) if k else None))
rise=boot[4]-boot[0]; flat=boot[8]-boot[4]; rc=ci(rise); fc=ci(flat); sd=summary[3]['draw_sample_sd_pp']
proven=rc[0]>=15 and fc[0]>=-5 and fc[1]<=5 and sd>=3
disproven=rc[1]<15 or fc[1]<-5 or fc[0]>5 or sd<3
verdict='PROVEN' if proven else 'DISPROVEN' if disproven else 'INCONCLUSIVE'
res=dict(verdict=verdict,conditions=summary,rise_pp=float((mats[4].mean()-mats[0].mean())*100),rise_ci95_pp=rc,flattening_pp=float((mats[8].mean()-mats[4].mean())*100),flattening_ci95_pp=fc,inputs_sha256=hashlib.sha256((O/'inputs.json').read_bytes()).hexdigest(),bootstrap_replicates=10000)
(O/'summary.json').write_text(json.dumps(res,indent=2))
label_counts={f'k{k}_draw{d}':[sum(r['prediction']==c for r in rows if r['k']==k and r['draw']==d) for c in range(4)] for k in mats for d in ([-1] if k==0 else range(3))}
(O/'label_counts.json').write_text(json.dumps(label_counts,indent=2))
with (O/'predictions.csv').open('w') as f:
    keys=[k for k in rows[0] if k!='label_logprobs']+['logp_A','logp_B','logp_C','logp_D']
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
    for r in rows:
        z=dict(r); lp=z.pop('label_logprobs');z.update(dict(zip(keys[-4:],lp)));w.writerow(z)
with (O/'accuracy.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['k','accuracy_pct','ci_lower_pct','ci_upper_pct','draw0_pct','draw1_pct','draw2_pct','variance_pp2','sd_pp','range_pp'])
    for s in summary:w.writerow([s['k'],s['accuracy_pct'],*s['ci95_pct'],*(s['draw_accuracies_pct']+[None]*(3-len(s['draw_accuracies_pct']))),s['draw_sample_variance_pp2'],s['draw_sample_sd_pp'],s['draw_range_pp']])
fig,ax=plt.subplots(figsize=(8,4.8),layout='constrained')
x=np.array([s['k'] for s in summary]); y=np.array([s['accuracy_pct'] for s in summary]); bounds=np.array([s['ci95_pct'] for s in summary])
ax.errorbar(x,y,yerr=np.stack([y-bounds[:,0],bounds[:,1]-y]),fmt='o-',capsize=5,color='#206a8a',label='Mean accuracy; 95% item bootstrap CI')
for j in range(3):ax.scatter(x[1:]+(j-1)*.10,[s['draw_accuracies_pct'][j] for s in summary[1:]],s=30,alpha=.7,label=f'Example draw {j+1}')
ax.axhline(90.9,color='#888',ls='--',lw=1,label='LoRA r16 fine-tune: 90.9% (reference)')
ax.axhline(89,color='#bbb',ls=':',lw=1,label='Linear probe: 89% (reference)')
ax.set(xticks=x,xlabel='Labelled examples in prompt (total)',ylabel='Accuracy (%)',title='Few-shot learning: Qwen3-0.6B on 300 AG News articles')
ax.grid(alpha=.2);ax.legend(fontsize=8,loc='best');fig.savefig(R/'chart.png',dpi=180)
headline=f"Four examples took a 0.6B model from {y[0]:.1f}% to {y[3]:.1f}%."
table='| Examples | Mean accuracy (95% CI) | Draw accuracies | Draw variance (pp²) | SD (pp) |\n|---:|---:|---|---:|---:|\n'
for s in summary:
    variance='—' if s['k']==0 else f"{s['draw_sample_variance_pp2']:.2f}"
    sdtext='—' if s['k']==0 else f"{s['draw_sample_sd_pp']:.2f}"
    table+=f"| {s['k']} | {s['accuracy_pct']:.2f}% ({s['ci95_pct'][0]:.2f}–{s['ci95_pct'][1]:.2f}) | "+', '.join(f'{v:.2f}%' for v in s['draw_accuracies_pct'])+f' | {variance} | {sdtext} |\n'
text=f'''# Few-shot learning measured

**Headline: “{headline}”**

**Verdict: {verdict}** under the fixed joint rule in README.md.

{table}
Four minus zero examples: {y[3]-y[0]:+.2f} pp (paired 95% CI {rc[0]:+.2f} to {rc[1]:+.2f}). Eight minus four: {y[4]-y[3]:+.2f} pp (paired 95% CI {fc[0]:+.2f} to {fc[1]:+.2f}). The k=4 draw SD is {sd:.2f} pp; “large” was preregistered as >=3 pp. The >=15 pp rise component is {'disproven' if rc[1]<15 else 'proven' if rc[0]>=15 else 'inconclusive'}; flattening within ±5 pp is {'proven' if fc[0]>=-5 and fc[1]<=5 else 'disproven' if fc[1]<-5 or fc[0]>5 else 'inconclusive'}; observed large draw variation at k=4 is {'supported' if sd>=3 else 'not supported'}. The joint verdict concerns this exact rule, including its observed k=4 SD cutoff; it does not disprove few-shot learning generally. At k=8 the draw range is {summary[4]['draw_range_pp']:.2f} pp and the SD is {summary[4]['draw_sample_sd_pp']:.2f} pp.

The zero-shot condition predicted World for {label_counts['k0_draw-1'][0]}/300 items. This weak, label-biased baseline makes the gain specific to this fixed prompt and letter-label mapping; it is not a general estimate of Qwen3 news comprehension. We retained the specified prompt rather than tuning it after observing results. Per-condition prediction counts and confusion matrices are saved in results/label_counts.json and results/validation.json.

## What was measured

The same 300 fixed test articles (75 per class) were scored for every condition. The three draws use disjoint-seed, nested training demonstrations, exactly balanced at k=4 and k=8; k=1 and k=2 use class counts differing by at most one. k means total examples, not examples per class. Each article is capped at 128 tokenizer tokens. The model receives a fixed A/B/C/D category mapping and the Qwen chat template with thinking disabled. Each label is one token; final-token log-softmax gives its exact conditional log-likelihood and the highest score wins. There is no generation, tuning, weight update, or selection of the best draw.

CIs use 10,000 paired item bootstraps, averaging the correctness across all three draws per item. They condition on these specific demonstrations. This preregistered bootstrap resamples items without class stratification, so class counts vary across replicates despite the original balanced design. Draw variance is sample variance of three whole-test accuracies, not binomial item variance; only three draws give weak information about variation across all possible prompts. The fixed balanced test design and selected text length limit generalization. AG News may have appeared in pretraining, so this measures prompting behavior rather than proving learning from previously unseen data.

## Comparison with earlier experiments

A LoRA r16 fine-tune from my [LoRA rank sweep](https://github.com/nankris/lora-rank-sweep) reached 90.9%, and a linear probe from my [tiny-model narrow-job study](https://github.com/nankris/tiny-model-narrow-job) reached 89%. Our four-example mean is {y[3]:.2f}%, {y[3]-90.9:+.2f} pp versus LoRA and {y[3]-89:+.2f} pp versus the probe. These numbers are descriptive references: their test samples, model setup and training resources have not been matched or independently verified here. Prompt examples require no parameter updates; LoRA and a linear probe involve training.

## Two-sentence takeaway

In this fixed letter-label prompt, four labelled examples raised accuracy from {y[0]:.1f}% to {y[3]:.1f}% on the same 300 news articles. Eight examples averaged {y[4]:.1f}%, and changing which eight examples were shown moved accuracy between {min(summary[4]['draw_accuracies_pct']):.1f}% and {max(summary[4]['draw_accuracies_pct']):.1f}%.

## Sources and reproducibility

Final scoring used full-prompt bfloat16 forwards on NVIDIA L4, with no prefix cache, and took 145.34 seconds for 3,900 predictions. A failed cached attempt was excluded in full after a numerical agreement check failed; it is retained in results/failed-cache-attempt/. The observed account balance delta across attempts was 0.43 CU (164.50 to 164.07, rounded to 0.01 CU); the Colab session was explicitly stopped and the final usage snapshot showed zero active assignments. See results/compute.json and README.md for execution repairs and cost measurement limits.

Public model: https://huggingface.co/Qwen/Qwen3-0.6B ; public data: https://huggingface.co/datasets/sh0416/ag_news . Frozen test texts, demonstration indices, revision, label scores and predictions are in results/. README.md specifies seeds, decision rule and reproduction commands; results/metadata.json records the execution environment. chart.png shows conditional CIs and all three draw accuracies.
'''
(R/'writeup.md').write_text(text)
print(json.dumps(res,indent=2)); print(headline)
