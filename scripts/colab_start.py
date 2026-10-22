import subprocess,pathlib
root=pathlib.Path('/content/fewshot')
f=(root/'results/gpu-run.log').open('w')
p=subprocess.Popen(['python',str(root/'scripts/run.py'),'--device','cuda'],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
(root/'results/pid.txt').write_text(str(p.pid))
print('Background PID',p.pid)
