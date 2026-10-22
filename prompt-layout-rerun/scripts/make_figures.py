"""Final-run figures from results/summary.json (no recomputation of stats)."""
import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
S=json.load(open('results/summary.json')); C=S['conditions']; P=S['primary']
BC,DC,GR='#C8553D','#2E7D9A','#555555'
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
names=['B0']+[f'B4_{i}' for i in range(6)]+['B4 mean']+['D0']+[f'D4_{i}' for i in range(6)]+['D4 mean']
labels=['B0\n(0-shot)']+[f'draw\n{i}' for i in range(6)]+['B4\nmean']+['D0\n(0-shot)']+[f'draw\n{i}' for i in range(6)]+['D4\nmean']
acc=[];lo=[];hi=[];col=[]
for n in names:
    if n.endswith('mean'):
        L=n[0]; acc.append(P[L]['mean_accuracy_pp']); lo.append(P[L]['mean_accuracy_two_way_ci95'][0]); hi.append(P[L]['mean_accuracy_two_way_ci95'][1])
    else:
        c=C[n]; acc.append(c['accuracy_pp']); lo.append(c['accuracy_ci95'][0]); hi.append(c['accuracy_ci95'][1])
    col.append(BC if n[0]=='B' else DC)
acc=np.array(acc);lo=np.array(lo);hi=np.array(hi)
x=np.array([0,1.5,2.5,3.5,4.5,5.5,6.5,7.7,9.2,10.2,11.2,12.2,13.2,14.2,15.2,16.4])
fig,ax=plt.subplots(figsize=(13,5.2),layout='constrained')
ax.bar(x,acc,width=.8,color=col,alpha=[1 if ('mean' in n or n[1]=='0' and len(n)==2) else .55 for n in names] and None)
for xi,a,l,h,n in zip(x,acc,lo,hi,names):
    ax.errorbar(xi,a,yerr=[[a-l],[h-a]],color='black',capsize=3,lw=1)
    ax.text(xi,h+1.5,f'{a:.1f}',ha='center',fontsize=9)
ax.axhline(25,color=GR,ls=':',lw=1,label='chance (25%)'); ax.legend(loc='upper center',bbox_to_anchor=(.5,-.14),frameon=False)
ax.set_xticks(x); ax.set_xticklabels(labels,fontsize=9); ax.set_ylim(0,100); ax.set_ylabel('Accuracy (%)')
ax.set_title('Accuracy by condition, 600 test items. Bars: per-draw item-bootstrap 95% CI; "mean" bars: two-way 95% CI',fontsize=11,loc='left')
ax.text(4,95,'B: original layout (options first, bare letter)',color=BC,ha='center',fontsize=11,fontweight='bold')
ax.text(12,95,'D: corrected layout (article first, prefill)',color=DC,ha='center',fontsize=11,fontweight='bold')
fig.savefig('results/figures/accuracy_by_condition.png',dpi=160); plt.close(fig)

fig,ax=plt.subplots(figsize=(8,4.4),layout='constrained')
for i,(L,colr,nm) in enumerate([('B',BC,'B (original layout)'),('D',DC,'D (corrected layout)')]):
    g=P[L]['gain_pp'];tw=P[L]['two_way_ci95'];io=P[L]['item_only_ci95']
    ax.errorbar(g,i,xerr=[[g-tw[0]],[tw[1]-g]],fmt='o',color=colr,capsize=6,lw=2,ms=9)
    ax.errorbar(g,i,xerr=[[g-io[0]],[io[1]-g]],fmt='none',color='black',capsize=3,lw=1)
    ax.text(g,i+.2,f'{g:+.1f} pp  [{tw[0]:+.1f}, {tw[1]:+.1f}]',ha='center',fontsize=10)
ax.axvline(15,color=BC,ls='--'); ax.text(15.3,1.45,'H1 bar:\nLB ≥ +15',fontsize=9,color=BC,va='top')
ax.axvline(5,color=DC,ls='--'); ax.text(4.7,1.45,'H2 bar:\nUB < +5',fontsize=9,color=DC,va='top',ha='right')
ax.axvline(0,color=GR,lw=1)
ax.set_yticks([0,1]); ax.set_yticklabels(['B','D']); ax.set_ylim(-.6,1.6); ax.set_xlim(-18,22)
ax.set_xlabel('4-shot gain over 0-shot (percentage points)')
ax.set_title('Gain per layout. Colour: two-way 95% CI; black: item-only CI',fontsize=11,loc='left')
fig.savefig('results/figures/gain_per_layout.png',dpi=160); plt.close(fig)

cls=['World','Sports','Business','Sci/Tech']; cc=['#4C78A8','#E0A030','#8C6BB1','#59A14F']
fig,ax=plt.subplots(figsize=(13,4.8),layout='constrained')
keep=['B0']+[f'B4_{i}' for i in range(6)]+['D0']+[f'D4_{i}' for i in range(6)]
xs=np.array([0,1.4,2.4,3.4,4.4,5.4,6.4,7.8,9.2,10.2,11.2,12.2,13.2,14.2]); bottom=np.zeros(len(keep))
for k in range(4):
    v=np.array([C[n]['class_shares_pp'][k] for n in keep])
    ax.bar(xs,v,bottom=bottom,width=.8,color=cc[k],label=cls[k],edgecolor='white',lw=1)
    for xi,b,vi in zip(xs,bottom,v):
        if vi>=7: ax.text(xi,b+vi/2,f'{vi:.0f}',ha='center',va='center',color='white',fontsize=8)
    bottom+=v
ax.set_xticks(xs); ax.set_xticklabels(['B0']+[f'B4\ndraw {i}' for i in range(6)]+['D0']+[f'D4\ndraw {i}' for i in range(6)],fontsize=9)
ax.set_ylabel('Share of predictions (%)'); ax.set_ylim(0,100)
ax.legend(ncol=4,loc='upper center',bbox_to_anchor=(.5,-.18),frameon=False)
ax.set_title('Predicted-class share (truth is 25% each)',loc='left',fontsize=11)
fig.savefig('results/figures/class_shares.png',dpi=160); plt.close(fig)
