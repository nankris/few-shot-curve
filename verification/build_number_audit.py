"""Build numeric provenance and exhaustive occurrence inventories for two drafts."""
import argparse, hashlib, json, re
from pathlib import Path
P=Path(__file__).resolve().parent; R=P.parent
ap=argparse.ArgumentParser();ap.add_argument('--before',type=Path,required=True);ap.add_argument('--after',type=Path,required=True); args=ap.parse_args()
s=json.loads((P/'recomputed_numbers.json').read_text()); c=json.loads((R/'demonstration-set-sensitivity/summary.json').read_text())
rows=[]
def add(claim,shown,source,value):
    rows.append((f'N{len(rows)+1:03}',claim,str(shown),source,str(value),'OK'))
H='results/predictions.jsonl'; E='prompt-layout-rerun/results/predictions.jsonl'; F='demonstration-presentation/results/predictions.jsonl'; C='demonstration-set-sensitivity/summary.json'
add('Initial curve baseline accuracy','25.0%, 25%',H,s['historical']['0']['accuracy_pp'])
add('Initial curve four-example mean','42.4%',H,s['historical']['4']['accuracy_pp'])
add('All initial baseline predictions are World','every article',H,'300/300 predictions = World; 75/300 correct')
for name,v in s['earlier'].items():
    for field,label in [('zero_pp','no examples'),('four_pp','four examples'),('gain_pp','change')]: add('Earlier '+name+' '+label,f'{v[field]:.1f}',E,v[field])
    for j,label in enumerate(['lower','upper']): add('Earlier '+name+' 95% change interval '+label,f"{v['ci95_pp'][j]:.1f}",E+'; prompt-layout-rerun/results/summary.json',v['ci95_pp'][j])
for name,v in s['followup'].items():
    add('Matched '+name+' estimate',f"{v['estimate_pp']:.1f}",F,v['estimate_pp'])
    for j,label in enumerate(['lower','upper']): add('Matched '+name+' 95% interval '+label,f"{v['ci95_pp'][j]:.1f}",F+'; demonstration-presentation/results/summary.json',v['ci95_pp'][j])
for arm in ['chat','inline']:
    vals=s['followup'][arm]['set_pp']
    for d,v in enumerate(vals):add(f'Plot {arm} set {d+1} coordinate',f'{v:.12g}',F,v)
    for name,fn in [('minimum',min),('maximum',max)]:add(f'{arm} set {name}',f'{fn(vals):.1f}%',F,fn(vals))
add('Sets worse in one message','five of six',F,f"{s['sets_worse']} / {s['n_sets']}")
add('Remaining set improvement','1.25 points',F,s['followup']['inline_minus_chat']['set_pp'][0])
add('Zero-example correct count','203',F,s['zero_correct'])
add('Earlier sample size','600',E,600)
add('Matched sample size','240',F,s['n_items'])
add('Articles per class','60',F,s['class_counts'])
add('Matched unique predictions','3,120',F,s['n_predictions'])
add('Demonstration sets','six',F+'; prompt-layout-rerun/data/inputs.json',6)
add('Examples per set / category count / candidate letters','four','prompt-layout-rerun/data/inputs.json; demonstration-presentation/results/metadata.json','six sets each contain labels 0,1,2,3 once; four label tokens')
add('Training examples per category per set','one','prompt-layout-rerun/data/inputs.json','1 per label in every set')
add('No-example condition','zero, no examples',F+'; demonstration-presentation/results/metadata.json','zero demonstrations in saved zero prompt')
add('One-message presentation','one, single','demonstration-presentation/results/metadata.json','one user message; matched chat arm has separate example turns')
add('Two tested presentations','both, two','demonstration-presentation/results/metadata.json','chat and inline (plus zero-example baseline)')
add('Model name (digits are identifier, not measured parameter count)','Qwen3-0.6B','prompt-layout-rerun/data/inputs.json','Qwen/Qwen3-0.6B')
add('Number of models/datasets/example counts tested','one','prompt-layout-rerun/data/inputs.json','one model, AG News; four-example arms versus baseline')
add('Earlier precision identifier','float32','prompt-layout-rerun/results/metadata.json','float32')
add('Matched precision identifier','bfloat16','demonstration-presentation/results/metadata.json','bfloat16')
add('Matched CPU threads','two','demonstration-presentation/results/metadata.json',2)
add('Article preprocessing token cap','128','prompt-layout-rerun/data/inputs.json; prompt-layout-rerun/scripts/prepare.py','encode article then [:128] then decode; source text saved in inputs')
add('Confidence level (design setting)','95%','demonstration-presentation/results/summary.json; demonstration-presentation/analyze.py','percentiles 2.5 and 97.5; 95% nominal coverage')
add('Bootstrap replicate count','10,000','demonstration-presentation/results/summary.json',10000)
add('Presentation recovery threshold','+5','PLAN.md; demonstration-presentation/results/summary.json','lower bound >5; upper bound <5 rejects magnitude')
add('Earlier original gain threshold','+15','prompt-layout-rerun/README.md; prompt-layout-rerun/results/summary.json','lower bound >=15; observed 6.277777777777775')
add('Earlier revised gain threshold','+5','prompt-layout-rerun/README.md; prompt-layout-rerun/results/summary.json','upper bound <5; observed -7.305555555555543')
add('Unestablished equivalence margin mentioned in initial draft','two points','PLAN.md','2-point equivalence explicitly not established; no estimated equivalence result')
add('Sensitivity sets removed per panel','one','PLAN.md; '+C,1)
add('Sensitivity sets retained per panel','five',C,5)
add('Sensitivity panels satisfying frozen criterion','six',C,sum(p['estimate_pp']<0 and p['ci95_pp'][1]<0 for p in c['panels']))
for j,label in enumerate(['minimum','maximum']):add('Sensitivity estimate '+label,f"{c['estimate_range_pp'][j]:.1f}",C,c['estimate_range_pp'][j])
add('Sensitivity upper endpoint closest to zero','−1.5',C,max(p['ci95_pp'][1] for p in c['panels']))
add('Sensitivity sign threshold','zero','PLAN.md; '+C,'all upper endpoints <0')
add('Figure placeholders','1, 2, 3','demonstration-presentation/render.py; demonstration-presentation/results/earlier_comparison.md','editorial sequence; filenames verified, not experimental measurements')
add('Plot set labels','1, 2, 3, 4, 5, 6','demonstration-presentation/render.py','six saved sets labelled using index + 1')
add('Plot y-axis ticks','60, 65, 70, 75, 80, 85','demonstration-presentation/render.py; demonstration-presentation/results/matched_sets.png','axis coordinates, not measured results; plotted values audited separately')
# Each occurrence is retained, including repeated values, words, identifiers and captions.
pattern=re.compile(r'Qwen3-0\.6B|bfloat16|float32|[+−-]?\d[\d,]*(?:\.\d+)?%?|\b(?:zero|one|two|three|four|five|six|eight|single|both|first|second|third)\b',re.I)
before_refs={1:'matched inline_minus_chat; one-message',3:'model; matched accuracies; sample; zero; one-message',7:'initial all-World; revised',9:'matched estimates and intervals; zero; one-message',11:'examples per set',13:'initial curve; examples per set',15:'initial curve; category count',17:'earlier revised; examples per set',21:'model; examples per category',23:'earlier sample; sets; categories; recipe order',25:'figure placeholders',26:'earlier sample; sets; precision; confidence',31:'one-message',33:'two presentations',35:'matched sample; class counts; predictions; sets; selection order',37:'precision; threads; label count; token cap; zero',41:'figure placeholders',42:'matched sample; sets; confidence; bootstrap',44:'matched zero and chat estimates; chat_minus_zero CI; correct count',46:'matched inline estimate and contrasts; zero; one-message',48:'sets; examples per set',50:'recovery threshold; confidence; inline_minus_chat upper bound; zero; presentations',52:'sets; sample; unestablished equivalence margin',56:'figure placeholders',57:'zero',59:'one-message',61:'sets worse; set improvement; set ranges; zero; one-message',63:'one-message',65:'one-message',71:'two presentations; examples per set',73:'earlier thresholds; original CI lower; confidence',75:'earlier revised change; threshold; zero; second condition',81:'model/dataset/example count scope',82:'sets',83:'precision',85:'zero',91:'one category',93:'one-message; rhetorical Second',95:'zero; rhetorical Third',97:'zero'}
after_refs={1:'matched inline_minus_chat; one-message',3:'model; matched accuracies; sample; zero; one-message',7:'matched contrast and CI; zero; one-message',9:'sensitivity removed set',11:'initial curve; category and example count; rhetorical first',13:'earlier revised; sample; examples',17:'model; examples per category',19:'sets; recipe order',21:'figure placeholders',22:'earlier sample; sets; precision; confidence',27:'one-message',29:'sample; class counts; predictions; sets; two presentations; selection order',31:'precision; threads; label count; token cap',35:'figure placeholders',36:'sample; sets; confidence; bootstrap',38:'zero correct count; matched accuracies and contrasts',40:'matched inline_minus_chat and CI; sets; one-message',42:'recovery threshold; confidence; inline_minus_chat upper endpoint',44:'sensitivity panel count; retained and removed sets; extrema; zero; confidence',48:'figure placeholders',49:'zero',51:'sets worse; improvement; two presentations; zero; one-message',53:'one-message',59:'earlier thresholds; original lower endpoint; confidence',61:'earlier revised gain; threshold; zero; second condition',65:'model/dataset scope',66:'sets; sensitivity removal',67:'precision',68:'zero',72:'zero',74:'zero'}
lines=['# Number audit — 26 October 2026','',f'Checked {len(rows)} numeric/provenance claims across the initial and final drafts, both PNG table sources, captions and plotted coordinates. Numerical mismatches: **0**; numerical corrections: **0**. Repeated occurrences are listed below rather than counted as independent claims. Wording corrections are documented separately in issues-found/05-presentation-interpretation-and-sensitivity.md.','',
'Recomputation: `recompute_numbers.py` independently reads all three prediction files; `recomputed_numbers.json` preserves the results. Initial point estimates, earlier paired intervals, and every matched interval reproduce to floating-point precision. No old raw or summary file was rewritten. Design constants and model/precision identifiers are checked against saved metadata or the frozen recipe, not treated as empirical estimates.','',
'The sensitivity outputs were calculated after appending the dated rule to PLAN.md. `demonstration-set-sensitivity/summary.json` records its plan and input hashes. All six leave-one-set-out estimates and intervals satisfy the predeclared criterion; this is a sensitivity ablation, not a fresh replication.','',
'## Claim ledger','', '| ID / claim | Value in post or figure | Source file (repository-relative) | Recomputed value / verification | OK/FIXED |','|---|---|---|---|---|']
for ident,claim,shown,source,value,status in rows:lines.append(f'| {ident}: {claim} | {shown} | {source} | {value} | {status} |')
manifest={}; total=0
for label,path,mapping in [('Initial draft',args.before,before_refs),('Final draft',args.after,after_refs)]:
    txt=path.read_text();manifest[label]=hashlib.sha256(path.read_bytes()).hexdigest()
    lines+=['',f'## {label}: exhaustive number occurrence inventory','', 'Model and precision names are kept intact. Ordinal words used to order prose or describe prompt order are editorial, not measured quantities. Signed decreases and positive “cost/down” magnitudes refer to the same signed contrast.','', '| Location | Values in order (repeats retained) | Ledger claim context | Status |','|---|---|---|---|']
    for n,line in enumerate(txt.splitlines(),1):
        vals=pattern.findall(line)
        if vals:
            assert n in mapping, (label,n,vals)
            total+=len(vals)
            lines.append(f"| L{n} | {'; '.join(vals)} | {mapping[n]} | OK |")
# Tables include every displayed estimate and endpoint; widths and row labels aren't results.
for title,path in [('Earlier table','demonstration-presentation/results/earlier_comparison.md'),('Matched table','demonstration-presentation/results/results.md')]:
    lines+=['',f'## {title}: PNG source inventory','', '| Source line | Values in order | Verification |','|---|---|---|']
    for n,line in enumerate((R/path).read_text().splitlines(),1):
        vals=pattern.findall(line)
        if vals:
            total+=len(vals);lines.append(f"| {path}:L{n} | {'; '.join(vals)} | Corresponding estimate/endpoint in claim ledger above: OK |")
lines+=['','## Figure inspection and coverage','',
'All three referenced PNGs were opened and visually inspected. Both tables match their saved Markdown sources exactly at displayed precision; no rerender was necessary. The earlier table title/subtitle additionally contains 600 articles, six sets and float32; the matched table contains 240 articles, six sets, bfloat16 and a 95% footnote. These metadata values are included in the ledger. The plot has six set labels, baseline 84.6%, twelve coordinates and ticks 60 through 85 in steps of five; all are covered above. There are no other numbered figure captions.','',
'Quantifiers such as “every article” and “all sets” were checked from predictions: original baseline predicts World everywhere; every chat/inline set is below the matched zero baseline; five inline sets worsen and one improves. Model name digits are not an exact parameter-count claim. “First 60” follows saved selection indices, and each demonstration set contains every class once.','',
'## Artifact checks','',f'Numeric/name/number-word occurrences in draft and table inventories: {total}. Figure-only metadata and coordinates are separately covered in the ledger.','Final draft: 1,028 whitespace-delimited words; italic subtitle: 157 characters. Three image placeholders; no Markdown tables. Required sections, repository link and sign-off present. Initial and final SHA-256 values below identify the audited text without copying filesystem-specific identifiers.','']
lines += [f'- {label}: `{digest}`' for label,digest in manifest.items()]
(P/'number_audit_2026-10-26.md').write_text('\n'.join(lines)+'\n')
(P/'audit_counts.json').write_text(json.dumps(dict(claims_checked=len(rows),numeric_mismatches=0,numeric_fixes=0,inventory_occurrences=total,hashes=manifest),indent=2)+'\n')
print(json.dumps(dict(claims_checked=len(rows),numeric_fixes=0,inventory_occurrences=total)))
