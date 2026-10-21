"""Resumable constrained-label scoring; CPU benchmark and CUDA support."""
import argparse, json, pathlib, time, os, platform
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
import torch, transformers
from transformers import AutoTokenizer, AutoModelForCausalLM, DynamicCache
ROOT=pathlib.Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser(); ap.add_argument('--device',default='cpu'); ap.add_argument('--limit',type=int,default=0); ap.add_argument('--cache',action='store_true'); args=ap.parse_args()
torch.set_num_threads(2); torch.manual_seed(125)
data=json.loads((ROOT/'results/inputs.json').read_text())
tok=AutoTokenizer.from_pretrained(data['model'],revision=data['revision'])
labels=['A','B','C','D']; lids=[tok.encode(x,add_special_tokens=False) for x in labels]
assert all(len(x)==1 for x in lids),lids
lids=[x[0] for x in lids]
print('Loading model',flush=True); t=time.time()
model=AutoModelForCausalLM.from_pretrained(data['model'],revision=data['revision'],dtype=torch.float32 if args.device=='cpu' else torch.bfloat16,attn_implementation='sdpa').to(args.device).eval()
print('Loaded in',time.time()-t,flush=True)
instructions='Classify the news article. Choose exactly one label: A = World; B = Sports; C = Business; D = Science and Technology. Reply with only the label letter.\n\n'
def prompt(k,draw,text):
    demos=''.join('Article: '+x['text']+'\nLabel: '+labels[x['label']]+'\n\n' for x in data['draws'][draw][:k]) if k else ''
    encoded=tok.apply_chat_template([dict(role='user',content=instructions+demos+'Article: '+text+'\nLabel:')],tokenize=True,add_generation_prompt=True,enable_thinking=False)
    return encoded['input_ids'] if hasattr(encoded,'keys') else encoded
path=ROOT/'results/predictions.jsonl'
# Ignore incomplete final line after abrupt termination, preserving every valid row.
rows=[]
if path.exists():
    for line in path.read_text().splitlines():
        try: rows.append(json.loads(line))
        except json.JSONDecodeError: pass
    path.write_text(''.join(json.dumps(r)+'\n' for r in rows))
done={(r['k'],r['draw'],r['item']) for r in rows}
meta=dict(model=data['model'],revision=data['revision'],torch=torch.__version__,transformers=transformers.__version__,device=args.device,dtype=str(model.dtype),threads=torch.get_num_threads(),platform=platform.platform(),label_token_ids=lids,gpu=torch.cuda.get_device_name() if args.device=='cuda' else None,cu_used=0 if args.device=='cpu' else 'see compute.json',prompt_instructions=instructions)
meta['prefix_cache']=args.cache
(ROOT/'results/metadata.json').write_text(json.dumps(meta,indent=2))
count=0; start=time.time()
with torch.inference_mode(),path.open('a',buffering=1) as out:
    for k in [0,1,2,4,8]:
        for draw in ([-1] if not k else range(3)):
            # Shared prefix is exact token LCP across this condition's prompts.
            allids=[prompt(k,draw,x['text']) for x in data['test']]
            prefix=0
            for vals in zip(*allids):
                if len(set(vals))!=1: break
                prefix+=1
            prefix=min(prefix,min(map(len,allids))-1)
            if args.cache:
                prefix_ids=torch.tensor([allids[0][:prefix]],device=args.device)
                base=model(prefix_ids,use_cache=True,logits_to_keep=1).past_key_values
                legacy=[(layer.keys,layer.values) for layer in base.layers]
            else:
                prefix=0
            for i,ids in enumerate(allids):
                if (k,draw,i) in done: continue
                tick=time.time()
                if args.cache:
                    cache=DynamicCache(config=model.config)
                    for l,(key,val) in enumerate(legacy): cache.update(key,val,l)
                    suffix=torch.tensor([ids[prefix:]],device=args.device)
                    logits=model(suffix,past_key_values=cache,use_cache=True,logits_to_keep=1).logits[0,-1].float()
                else:
                    logits=model(torch.tensor([ids],device=args.device),use_cache=False,logits_to_keep=1).logits[0,-1].float()
                logp=torch.log_softmax(logits,dim=-1)[lids].cpu().tolist()
                pred=max(range(4),key=lambda j:logp[j])
                if i==0 and args.cache:
                    full=model(torch.tensor([ids],device=args.device),use_cache=False,logits_to_keep=1).logits[0,-1].float()
                    check=dict(k=k,draw=draw,max_abs_logit_diff=float((full-logits).abs().max()),same_prediction=int(full[lids].argmax())==pred)
                    with (ROOT/'results/cache_checks.jsonl').open('a') as chk: chk.write(json.dumps(check)+'\n')
                    assert check['same_prediction'],check
                row=dict(k=k,draw=draw,item=i,test_index=data['test'][i]['index'],truth=data['test'][i]['label'],prediction=pred,correct=int(pred==data['test'][i]['label']),label_logprobs=logp,prompt_tokens=len(ids),prefix_tokens=prefix,seconds=time.time()-tick,device=args.device)
                out.write(json.dumps(row)+'\n'); count+=1
                if count%10==0: print(f'{count} new rows; k={k} draw={draw} item={i}; {time.time()-start:.1f}s',flush=True)
                if args.limit and count>=args.limit:
                    print('BENCHMARK',count,'rows seconds',time.time()-start,flush=True); raise SystemExit
print('Complete',count,'new rows',time.time()-start,flush=True)
