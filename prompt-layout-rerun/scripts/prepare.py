import os
os.environ['TOKENIZERS_PARALLELISM']='false'
from common import *
import numpy as np
from datasets import load_dataset
from transformers import AutoTokenizer
out=ROOT/'data/inputs.json'
if out.exists(): raise SystemExit('Refusing to overwrite frozen inputs')
tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
ds=load_dataset('fancyzhx/ag_news')
sources=[OTHER/'results/pool.json',OTHER/'results/fresh-disjoint-sets/pool.json',ROOT.parent/'results/inputs.json']
pools=[json.loads(p.read_text()) for p in sources]
excluded=set(x['dataset_index'] for pool in pools[:2] for x in pool)
old=[norm(x['text']) for x in pools[2]['test']]
def cap(t): return tok.decode(tok.encode(t,add_special_tokens=False)[:128])
def oldmatch(t):
    n=norm(t); c=norm(cap(t))
    return any(n==o or c==o or n.startswith(o) or o.startswith(n) for o in old)
allowed=[]; text_excluded=[]
for i,x in enumerate(ds['test']):
    if oldmatch(x['text']): text_excluded.append(i)
    elif i not in excluded: allowed.append(i)
def select(split,candidates,seed,n):
    rng=np.random.default_rng(seed); chosen=[]
    for label in range(4):
        group=[i for i in candidates if split[i]['label']==label]
        chosen.extend(rng.choice(group,n,replace=False).tolist())
    rng.shuffle(chosen)
    return [dict(dataset_index=i,label=split[i]['label'],text=cap(split[i]['text']),raw_text=split[i]['text'],text_sha256=hashlib.sha256(norm(split[i]['text']).encode()).hexdigest()) for i in chosen]
test=select(ds['test'],allowed,1255,150)
train=ds['train']; candidates=list(range(len(train)))
# Materialize labels once: selection over Arrow scalar reads would be needlessly slow.
train=list(train); test_split=list(ds['test'])
draws=[select(train,candidates,s,1) for s in range(12550,12556)]
demo_idx={x['dataset_index'] for d in draws for x in d}; demo_text={norm(x['raw_text']) for d in draws for x in d}
dev=select(train,[i for i,x in enumerate(train) if i not in demo_idx and norm(x['text']) not in demo_text],1256,20)
assert not ({x['dataset_index'] for x in test}&excluded)
assert not any(oldmatch(x['raw_text']) for x in test)
assert not ({x['dataset_index'] for x in dev}&demo_idx)
data=dict(created_ist=now(),model='Qwen/Qwen3-0.6B',revision=REV,model_path=str(MODEL),dataset='fancyzhx/ag_news',fingerprints={k:v._fingerprint for k,v in ds.items()},sources={str(p):sha(p) for p in sources},test=test,draws=draws,dev=dev,exclusions=dict(pool_v1=len(pools[0]),pool_v3a=len(pools[1]),union_indices=len(excluded),old_text_matches=len(text_excluded),eligible=len(allowed),test_overlap=0,dev_demo_overlap=0))
with out.open('x') as f: json.dump(data,f,indent=2)
print(json.dumps(data['exclusions'],indent=2)); print('Frozen',out,sha(out))
