import json, hashlib, re, html, unicodedata
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
OTHER=ROOT.parents[2]/'126-eval-noise-two-points'/'126-eval-noise-two-points'
MODEL=OTHER/'model'
REV='c1899de289a04d12100db370d81485cdf75e47ca'
CONDITIONS=['B0']+[f'B4_{i}' for i in range(6)]+['D0']+[f'D4_{i}' for i in range(6)]
def now(): return datetime.now(ZoneInfo('Asia/Kolkata')).isoformat()
def norm(t): return ' '.join(re.findall(r'\w+',unicodedata.normalize('NFKC',html.unescape(t)).casefold()))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v):
    p=Path(p); tmp=p.with_suffix(p.suffix+'.tmp'); tmp.write_text(json.dumps(v,indent=2)); tmp.replace(p)
def load(): return json.loads((ROOT/'data/inputs.json').read_text())
def readrows(path):
    if not Path(path).exists(): return []
    rows=[]
    lines=Path(path).read_text().splitlines(keepends=True)
    for i,line in enumerate(lines):
        if not line.strip(): continue
        try: rows.append(json.loads(line))
        except json.JSONDecodeError:
            if i==len(lines)-1 and not line.endswith('\n'): break
            raise
    return rows
