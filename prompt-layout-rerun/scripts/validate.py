import argparse
from common import *
import numpy as np
ap=argparse.ArgumentParser(); ap.add_argument('--predictions',type=Path,default=ROOT/'results/predictions.jsonl'); ap.add_argument('--dev',action='store_true'); ap.add_argument('--allow-partial',action='store_true'); args=ap.parse_args()
d=load(); assert len(d['test'])==600 and len(d['dev'])==80 and len(d['draws'])==6
for group,n in [(d['test'],150),(d['dev'],20)]+[(x,1) for x in d['draws']]:
    assert [sum(x['label']==c for x in group) for c in range(4)]==[n]*4
    assert len({x['dataset_index'] for x in group})==len(group)
def resolve_source(p):
    p=Path(p)
    if p.is_absolute(): return p
    if p.parts[0]=='..' and len(p.parts)>1 and p.parts[1]=='eval-noise-two-points': return OTHER.joinpath(*p.parts[2:])
    return ROOT.parent/p
for p,h in d['sources'].items(): assert sha(resolve_source(p))==h, 'Exclusion source changed'
pools=[json.loads((OTHER/p).read_text()) for p in ['results/pool.json','results/fresh-disjoint-sets/pool.json']]
used={x['dataset_index'] for p in pools for x in p}; assert not used&{x['dataset_index'] for x in d['test']}
old=[norm(x['text']) for x in json.loads((ROOT.parent/'results/inputs.json').read_text())['test']]
assert not any(norm(x['raw_text']).startswith(t) or t.startswith(norm(x['raw_text'])) or norm(x['text'])==t for x in d['test'] for t in old)
assert not {x['dataset_index'] for x in d['dev']}&{x['dataset_index'] for draw in d['draws'] for x in draw}
assert not {norm(x['raw_text']) for x in d['dev']}&{norm(x['raw_text']) for draw in d['draws'] for x in draw}
for a,b in [(d['test'],d['dev']),(d['test'],[x for draw in d['draws'] for x in draw]),(d['dev'],[x for draw in d['draws'] for x in draw])]:
    for field in ['text','raw_text']:
        assert not {norm(x[field]) for x in a}&{norm(x[field]) for x in b}
from transformers import AutoTokenizer
tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
for x in d['test']+d['dev']+[x for draw in d['draws'] for x in draw]:
    assert x['text']==tok.decode(tok.encode(x['raw_text'],add_special_tokens=False)[:128])
rows=readrows(args.predictions); seen=set(); source=d['dev'] if args.dev else d['test']; split='dev' if args.dev else 'test'
for r in rows:
    key=r['item'],r['condition']; assert key not in seen; seen.add(key)
    assert 0<=r['item']<len(source) and r['condition'] in CONDITIONS
    assert r['split']==split and r['truth']==source[r['item']]['label']
    assert len(r['label_logits'])==4 and np.isfinite(r['label_logits']).all()
    assert int(np.argmax(r['label_logits']))==r['prediction']
    if not args.dev:
        assert r['dataset_index']==source[r['item']]['dataset_index']
        assert r['inputs_sha256']==sha(ROOT/'data/inputs.json')
expected={(i,c) for i in range(len(source)) for c in CONDITIONS}
if not args.allow_partial: assert seen==expected,f'Missing {len(expected-seen)} rows'
print(json.dumps(dict(status='COMPLETE' if seen==expected else 'PARTIAL',rows=len(rows),expected=len(expected),missing=len(expected-seen),data_overlap_checks='PASS',balanced_inputs='PASS',argmax='PASS')))
