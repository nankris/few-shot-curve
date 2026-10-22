"""Default is the DEV-ONLY validation stage. Test scoring requires --stage full."""
import os
os.environ['OMP_NUM_THREADS']='3'; os.environ['TOKENIZERS_PARALLELISM']='false'
import argparse, time, copy, platform, resource, fcntl
from common import *
import numpy as np
import torch, transformers
from transformers import AutoTokenizer, AutoModelForCausalLM
ap=argparse.ArgumentParser(); ap.add_argument('--stage',choices=['build','full'],default='build'); args=ap.parse_args()
lock=(ROOT/'results/run.lock').open('a')
try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError: raise SystemExit('Another runner holds results/run.lock')
from verify_model import verify
verified_model=verify()
torch.set_num_threads(3); torch.manual_seed(1255)
data=load(); out=ROOT/'results'; out.mkdir(exist_ok=True)
tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
instructions='Classify the news article. Choose exactly one label: A = World; B = Sports; C = Business; D = Science and Technology. Reply with only the label letter.\n\n'
letters='ABCD'
def user(t): return f'Article: {t}\n\nWhich topic is this article about?\nA. World\nB. Sports\nC. Business\nD. Science/Technology\n\nAnswer with just the letter.'
def prompt(c,t):
    demos=data['draws'][int(c[-1])] if '4_' in c else []
    if c[0]=='B':
        content=instructions+''.join('Article: '+x['text']+'\nLabel: '+letters[x['label']]+'\n\n' for x in demos)+'Article: '+t+'\nLabel:'
        msgs=[dict(role='user',content=content)]
    else:
        msgs=[]
        for x in demos: msgs.extend([dict(role='user',content=user(x['text'])),dict(role='assistant',content='The answer is '+letters[x['label']])])
        msgs.append(dict(role='user',content=user(t)))
    return tok.apply_chat_template(msgs,tokenize=False,add_generation_prompt=True,enable_thinking=False)+('The answer is' if c[0]=='D' else '')
def ids(c,t): return tok.encode(prompt(c,t),add_special_tokens=False)
lids={l:[tok.encode((' ' if l=='D' else '')+v,add_special_tokens=False) for v in letters] for l in 'BD'}
assert all(len(v)==1 for a in lids.values() for v in a)
lids={l:[v[0] for v in a] for l,a in lids.items()}
# Conservative prefix ends before variable article bytes. LCP with empty and probe article avoids token-boundary assumptions.
prefixes={}
for c in CONDITIONS:
    if '4_' not in c: continue
    seqs=[ids(c,t) for t in ['', 'Zebra', ' apple']]; n=0
    for vals in zip(*seqs):
        if len(set(vals))!=1: break
        n+=1
    prefixes[c]=seqs[0][:n]
contract=dict(inputs_sha256=sha(ROOT/'data/inputs.json'),revision=REV,prompt_sha256=hashlib.sha256(''.join(prompt(c,'EXAMPLE') for c in CONDITIONS).encode()).hexdigest(),dtype='float32',threads=3)
mp=out/'metadata.json'
if mp.exists():
    prior=json.loads(mp.read_text()); assert prior['contract']==contract,'Resume contract changed'
    assert prior['torch']==torch.__version__ and prior['transformers']==transformers.__version__,'Software changed since validation'
else:
    dump(mp,dict(contract=contract,created_ist=now(),model_path=str(MODEL),torch=torch.__version__,transformers=transformers.__version__,numpy=np.__version__,platform=platform.platform(),label_token_ids=lids,prompt_examples={c:prompt(c,data['dev'][0]['text']) for c in ['B0','B4_0','D0','D4_0']},prefix_lengths={c:len(v) for c,v in prefixes.items()},cu=0))
if args.stage=='build' and (out/'benchmark.json').exists():
    g=json.loads((out/'sanity_gate.json').read_text()); c=json.loads((out/'cache_check.json').read_text())
    assert g['contract']==contract and c['contract']==contract and g['passed']
    rr=readrows(out/'dev_benchmark.jsonl')
    assert len(rr)==70 and {(r['item'],r['condition']) for r in rr}=={(i,c) for i in range(5) for c in CONDITIONS}
    assert all(r['split']=='dev' and r['truth']==data['dev'][r['item']]['label'] and r['prediction']==int(np.argmax(r['label_logits'])) for r in rr)
    print('Build already complete; existing dev outputs preserved. No model loaded, no test scoring.',flush=True)
    raise SystemExit(0)
avail=int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))/1024
if avail<4500: raise SystemExit('MemAvailable <4500 MB immediately before load')
print(now(),'Loading local fp32 model',flush=True)
model=AutoModelForCausalLM.from_pretrained(MODEL,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa').eval()
cache={}
@torch.inference_mode()
def score(c,t,cached=False):
    seq=ids(c,t)
    if cached and c in prefixes:
        prefix=prefixes[c]; assert seq[:len(prefix)]==prefix
        if c not in cache: cache[c]=model(torch.tensor([prefix]),use_cache=True,logits_to_keep=1).past_key_values
        result=model(torch.tensor([seq[len(prefix):]]),past_key_values=copy.deepcopy(cache[c]),use_cache=True,logits_to_keep=1)
    else: result=model(torch.tensor([seq]),use_cache=False,logits_to_keep=1)
    lg=result.logits[0,-1,lids[c[0]]].float().tolist()
    return lg,int(np.argmax(lg)),len(seq)
def append(f,row): f.write(json.dumps(row)+'\n'); f.flush(); os.fsync(f.fileno())
def stats(rows):
    p=np.array([r['prediction'] for r in rows]); y=np.array([r['truth'] for r in rows])
    from scipy.stats import binomtest
    ci=binomtest(int((p==y).sum()),len(y)).proportion_ci()
    return dict(n=len(y),accuracy=float((p==y).mean()),accuracy_ci95=[ci.low,ci.high],class_shares=[float((p==i).mean()) for i in range(4)])
gate_path=out/'sanity_gate.json'
if gate_path.exists():
    gate=json.loads(gate_path.read_text()); assert gate['contract']==contract
else:
    rows=[]; start=time.time()
    for i,x in enumerate(data['dev']):
        for c in ['B0','D0']:
            lg,p,n=score(c,x['text']); rows.append(dict(item=i,condition=c,truth=x['label'],prediction=p,label_logits=lg,split='dev'))
        if (i+1)%10==0: print(now(),f'gate {i+1}/80',flush=True)
    ss={c:stats([r for r in rows if r['condition']==c]) for c in ['B0','D0']}
    gate=dict(contract=contract,created_ist=now(),stats=ss,passed=ss['D0']['accuracy']>=.7 and max(ss['D0']['class_shares'])<=.4,rows=rows,seconds=time.time()-start)
    dump(gate_path,gate)
print('SANITY',json.dumps(gate['stats']),gate['passed'],flush=True)
if not gate['passed']: raise SystemExit(3)
cp=out/'cache_check.json'
if cp.exists():
    check=json.loads(cp.read_text()); assert check['contract']==contract
else:
    checks=[]; start=time.time()
    for c in prefixes:
        for i,x in enumerate(data['dev'][:10]):
            full,p,_=score(c,x['text']); cached,q,_=score(c,x['text'],True)
            checks.append(dict(condition=c,item=i,max_abs_diff=float(np.max(np.abs(np.array(full)-cached))),same_argmax=p==q))
        print(now(),'cache check',c,flush=True)
    check=dict(contract=contract,created_ist=now(),n=len(checks),passed=all(r['max_abs_diff']<=1e-3 and r['same_argmax'] for r in checks),max_abs_diff=max(r['max_abs_diff'] for r in checks),checks=checks,seconds=time.time()-start)
    dump(cp,check)
use_cache=check['passed']; print('CACHE',use_cache,check['max_abs_diff'],flush=True)
if not use_cache: cache.clear()
if args.stage=='build':
    bp=out/'dev_benchmark.jsonl'
    if bp.exists() and bp.read_bytes() and not bp.read_bytes().endswith(b'\n'):
        raw=bp.read_bytes(); (out/('dev-benchmark-torn-'+str(time.time_ns())+'.bak')).write_bytes(raw)
        tail=raw.rsplit(b'\n',1)[-1]
        try: json.loads(tail); raw+=b'\n'
        except json.JSONDecodeError: raw=raw[:len(raw)-len(tail)]
        bp.write_bytes(raw)
    existing=readrows(bp); finished={(r['item'],r['condition']) for r in existing}
    assert len(finished)==len(existing)
    assert all(r['split']=='dev' and 0<=r['item']<5 and r['condition'] in CONDITIONS and r['truth']==data['dev'][r['item']]['label'] and r['prediction']==int(np.argmax(r['label_logits'])) for r in existing)
    start=time.time()
    with bp.open('a') as f:
        for i,x in enumerate(data['dev'][:5]):
            for c in CONDITIONS:
                if (i,c) in finished: continue
                tick=time.time(); lg,p,n=score(c,x['text'],use_cache)
                append(f,dict(item=i,condition=c,truth=x['label'],prediction=p,label_logits=lg,split='dev',seconds=time.time()-tick,prompt_tokens=n))
    elapsed=time.time()-start+sum(r['seconds'] for r in existing)
    report=dict(created_ist=now(),rows=70,seconds=elapsed,seconds_per_row=elapsed/70,projected_full_hours=elapsed/70*8400/3600,cache=use_cache,max_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,includes_cache_warmup=False)
    dump(out/'benchmark.json',report); print(json.dumps(report),flush=True); raise SystemExit(0)
# Explicit full stage only. Recover a torn final row without losing the original bytes.
path=out/'predictions.jsonl'
if path.exists():
    raw=path.read_bytes()
    if raw and not raw.endswith(b'\n'):
        (out/('predictions-torn-'+str(time.time_ns())+'.bak')).write_bytes(raw)
        tail=raw.rsplit(b'\n',1)[-1]
        try: json.loads(tail); raw+=b'\n'
        except json.JSONDecodeError: raw=raw[:len(raw)-len(tail)]
        path.write_bytes(raw)
rows=readrows(path); done={(r['item'],r['condition']) for r in rows}; assert len(done)==len(rows),'Duplicate rows'
assert all(r.get('split')=='test' and r['inputs_sha256']==contract['inputs_sha256'] for r in rows)
for r in rows:
    assert 0<=r['item']<600 and r['condition'] in CONDITIONS
    x=data['test'][r['item']]
    assert r['truth']==x['label'] and r['dataset_index']==x['dataset_index']
    assert len(r['label_logits'])==4 and np.isfinite(r['label_logits']).all()
    assert r['prediction']==int(np.argmax(r['label_logits']))
start=time.time(); count=0
with path.open('a') as f, (out/'progress.log').open('a') as progress:
    for i,x in enumerate(data['test']):
        for c in CONDITIONS:
            if (i,c) in done: continue
            tick=time.time(); lg,p,n=score(c,x['text'],use_cache)
            append(f,dict(item=i,condition=c,truth=x['label'],prediction=p,label_logits=lg,split='test',inputs_sha256=contract['inputs_sha256'],dataset_index=x['dataset_index'],seconds=time.time()-tick,prompt_tokens=n,cached=use_cache and c in prefixes))
            count+=1
            if count%50==0 or len(done)+count==8400:
                rate=count/(time.time()-start); line=f'{now()} {len(done)+count}/8400 rows; {rate:.3f} rows/s; ETA {(8400-len(done)-count)/rate/3600:.2f} h'
                print(line,flush=True); progress.write(line+'\n'); progress.flush()
