"""Small synthetic reporting regression checks; never invokes a model."""
import subprocess, sys, tempfile
from common import *
root=ROOT/'results/synthetic_validation'; s=json.loads((root/'summary.json').read_text())
assert s['status']=='PARTIAL' and s['verdict'].startswith('PENDING')
assert s['primary']['D']['gain_pp']==0 and s['primary']['D']['two_way_ci95']==[0,0]
assert s['primary']['B']['draw_sd_pp']==0
assert all(s['conditions'][c]['accuracy_pp']==100 for c in CONDITIONS if c!='B0')
rows=readrows(root/'predictions.jsonl')
# Duplicate and inconsistent argmax must be rejected, not silently analyzed.
for kind in ['duplicate','argmax']:
    bad=rows+[rows[0]] if kind=='duplicate' else [dict(rows[0],prediction=(rows[0]['prediction']+1)%4)]+rows[1:]
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'bad.jsonl'; p.write_text(''.join(json.dumps(r)+'\n' for r in bad))
        result=subprocess.run([sys.executable,str(ROOT/'scripts/validate.py'),'--dev','--allow-partial','--predictions',str(p)],capture_output=True,text=True)
        assert result.returncode!=0 and 'AssertionError' in result.stderr,(kind,result.stderr)
print('PASS: known zero-gain CI, partial verdict, draw SD, duplicate rejection, argmax rejection')
