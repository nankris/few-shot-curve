"""Freeze public data, seeds, tokenizer, model revision before scoring."""
import json, random, pathlib
from datasets import load_dataset
from transformers import AutoTokenizer
from huggingface_hub import model_info
ROOT=pathlib.Path(__file__).resolve().parents[1]
p=ROOT/'results'/'inputs.json'
if p.exists():
    print('Frozen inputs already exist'); raise SystemExit
model='Qwen/Qwen3-0.6B'
rev=model_info(model).sha
tok=AutoTokenizer.from_pretrained(model,revision=rev)
ds=load_dataset('sh0416/ag_news')
print('Dataset columns',ds['test'].column_names,flush=True)
def item(split,i):
    r=ds[split][i]
    return dict(index=i,label=int(r['label'])-1,text=tok.decode(tok.encode(r['title']+' '+r['description'],add_special_tokens=False)[:128],skip_special_tokens=True))
rng=random.Random(125)
indices=[]
for c in range(4):
    pool=[i for i,y in enumerate(ds['test']['label']) if y==c+1]
    indices+=rng.sample(pool,75)
rng.shuffle(indices)
trainpools=[[i for i,y in enumerate(ds['train']['label']) if y==c+1] for c in range(4)]
draws=[]
for seed in [1250,1251,1252]:
    rng=random.Random(seed); order=list(range(4)); rng.shuffle(order)
    chosen={c:rng.sample(trainpools[c],2) for c in range(4)}
    draws.append([item('train',chosen[c][j]) for j in range(2) for c in order])
obj=dict(model=model,revision=rev,dataset='sh0416/ag_news',dataset_fingerprints={s:ds[s]._fingerprint for s in ds},test=[item('test',i) for i in indices],draws=draws,seeds=[1250,1251,1252],max_article_tokens=128)
p.write_text(json.dumps(obj,indent=2))
print('Saved',p,'revision',rev,flush=True)
