"""Matched demonstration presentation experiment; CPU only, resumable."""
import os
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']: os.environ[key]='2'
os.environ['TOKENIZERS_PARALLELISM']='false'
import argparse,json,time,hashlib,resource
from pathlib import Path
import torch,transformers
from transformers import AutoTokenizer,AutoModelForCausalLM
import numpy as np
ROOT=Path(__file__).resolve().parent
src=ROOT.parent/'prompt-layout-rerun/data/inputs.json'
data=json.loads(src.read_text())
ap=argparse.ArgumentParser(); ap.add_argument('--pilot',action='store_true'); args=ap.parse_args()
torch.set_num_threads(2)
MODEL_DIR=os.environ.get('FEWSHOT_MODEL_DIR') or data['model_path']
if not Path(MODEL_DIR).is_absolute(): MODEL_DIR=str((ROOT.parent/MODEL_DIR).resolve())
tok=AutoTokenizer.from_pretrained(MODEL_DIR,local_files_only=True)
letters='ABCD'
def question(t): return f'Article: {t}\n\nWhich topic is this article about?\nA. World\nB. Sports\nC. Business\nD. Science/Technology\n\nAnswer with just the letter.'
def prompt(c,t):
    demos=[] if c=='zero' else data['draws'][int(c.split('_')[1])]
    if c.startswith('inline'):
        content='\n\n'.join([question(x['text'])+'\nThe answer is '+letters[x['label']] for x in demos]+[question(t)])
        msgs=[dict(role='user',content=content)]
    else:
        msgs=[]
        for x in demos: msgs.extend([dict(role='user',content=question(x['text'])),dict(role='assistant',content='The answer is '+letters[x['label']])])
        msgs.append(dict(role='user',content=question(t)))
    return tok.apply_chat_template(msgs,tokenize=False,add_generation_prompt=True,enable_thinking=False)+'The answer is'
conditions=['zero']+[f'{a}_{d}' for d in range(6) for a in ['chat','inline']]
ids=[tok.encode(' '+v,add_special_tokens=False) for v in letters]; assert all(len(x)==1 for x in ids); ids=[x[0] for x in ids]
out=ROOT/'results'
contract=dict(input_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),revision=data['revision'],dtype='bfloat16',threads=2,torch=torch.__version__,transformers=transformers.__version__,label_token_ids=ids,prompts={c:prompt(c,'ARTICLE') for c in conditions})
mp=out/'metadata.json'
if mp.exists(): assert json.loads(mp.read_text())==contract
else: mp.write_text(json.dumps(contract,indent=2))
if args.pilot: items=list(enumerate(data['dev'][:2])); path=out/'pilot.jsonl'
else:
    pilot=[json.loads(l) for l in (out/'pilot.jsonl').read_text().splitlines()]
    per=sum(x['seconds'] for x in pilot)/len(pilot)
    cap=30 if per*3120>10800 else 60
    counts=[0]*4; items=[]
    for i,x in enumerate(data['test']):
        if counts[x['label']]<cap: items.append((i,x)); counts[x['label']]+=1
    path=out/'predictions.jsonl'
    selection=dict(n=len(items),indices=[i for i,x in items],pilot_seconds_per_row=per,projected_seconds=per*len(items)*13)
    sp=out/'selection.json'
    if sp.exists(): assert json.loads(sp.read_text())==selection
    else: sp.write_text(json.dumps(selection,indent=2))
done=set()
if path.exists():
    for l in path.read_text().splitlines():
        r=json.loads(l); key=(r['item'],r['condition']); assert key not in done; done.add(key)
if len(done)==len(items)*13: print('Complete'); raise SystemExit()
start=time.time()
model=AutoModelForCausalLM.from_pretrained(MODEL_DIR,local_files_only=True,dtype=torch.bfloat16,attn_implementation='sdpa').eval()
with path.open('a') as f,torch.inference_mode():
    count=0
    for i,x in items:
        for c in conditions:
            if (i,c) in done: continue
            tick=time.time(); seq=tok.encode(prompt(c,x['text']),add_special_tokens=False)
            logits=model(torch.tensor([seq]),use_cache=False,logits_to_keep=1).logits[0,-1,ids].float().tolist()
            row=dict(item=i,dataset_index=x['dataset_index'],condition=c,truth=x['label'],prediction=int(np.argmax(logits)),label_logits=logits,prompt_tokens=len(seq),seconds=time.time()-tick)
            f.write(json.dumps(row)+'\n'); f.flush(); count+=1
            if count%26==0: print(len(done)+count,'rows',round(time.time()-start,1),'seconds',flush=True)
            if time.time()-start>1200: break
        else: continue
        break
report=dict(rows_added=count,seconds=time.time()-start,max_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,pilot=args.pilot)
with (out/'compute.jsonl').open('a') as f: f.write(json.dumps(report)+'\n')
print(report,flush=True)
