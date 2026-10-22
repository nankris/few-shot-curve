import pathlib,subprocess
root=pathlib.Path('/content/fewshot');r=root/'results'
a=r/'failed-cache-attempt';a.mkdir(exist_ok=True)
for name in ['predictions.jsonl','metadata.json','cache_checks.jsonl','gpu-run.log']:
 p=r/name
 if p.exists(): p.rename(a/name)
f=(r/'gpu-run.log').open('w')
p=subprocess.Popen(['python',str(root/'scripts/run.py'),'--device','cuda'],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
(r/'pid.txt').write_text(str(p.pid))
print('Full-prompt scoring PID',p.pid)
