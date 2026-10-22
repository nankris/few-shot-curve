"""Train-dev sanity-gate figure; no test results."""
import os
os.environ['OMP_NUM_THREADS']='3'; os.environ['OPENBLAS_NUM_THREADS']='3'
from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
g=json.loads((ROOT/'results/sanity_gate.json').read_text())['stats']
fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
vals=np.array([g[c]['accuracy']*100 for c in ['B0','D0']]); cis=np.array([g[c]['accuracy_ci95'] for c in ['B0','D0']])*100
axes[0].bar(['B0: original layout','D0: corrected layout'],vals,color=['#b46b55','#367f91'],yerr=np.stack([vals-cis[:,0],cis[:,1]-vals]),capsize=5)
axes[0].set(ylabel='Accuracy (%)',ylim=(0,105),title='80 train-dev articles; exact 95% CIs')
for i,v in enumerate(vals): axes[0].text(i,v+3,f'{v:.1f}%',ha='center')
x=np.arange(4)
for j,c in enumerate(['B0','D0']): axes[1].bar(x+(j-.5)*.36,np.array(g[c]['class_shares'])*100,width=.36,label=c,color=['#b46b55','#367f91'][j])
axes[1].set(xticks=x,xticklabels=['World','Sports','Business','Sci/Tech'],ylabel='Prediction share (%)',ylim=(0,105),title='B0 degeneracy reproduced; D0 gate passes')
axes[1].legend(); fig.suptitle('125b build validation only — no test items scored')
out=ROOT/'results/figures'; out.mkdir(exist_ok=True); fig.savefig(out/'sanity_gate.png',dpi=160); plt.close(fig)
print(out/'sanity_gate.png')
