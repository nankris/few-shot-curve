"""Render the saved summary; no scoring or statistical choices here."""
import os
import json,sys
from pathlib import Path
sys.path.insert(0, os.environ.get('TABLE_TOOLS', ''))  # optional table2png helper directory
from table2png import render_table
ROOT=Path(__file__).resolve().parent; out=ROOT/'results'; s=json.loads((out/'summary.json').read_text())
header=['Presentation','Accuracy (95% CI)','Change from zero (95% CI), points']; rows=[]
for arm,name in [('zero','No examples'),('chat','Four examples: chat turns'),('inline','Four examples: one message')]:
    a=s['accuracy'][arm];lo,hi=a['ci95_pp'];acc=f"{a['estimate_pp']:.1f}% [{lo:.1f}, {hi:.1f}]"; change='Reference'
    if arm!='zero':
        a=s['contrasts'][arm+'_minus_zero'];lo,hi=a['ci95_pp'];change=f"{a['estimate_pp']:+.1f} [{lo:+.1f}, {hi:+.1f}]"
    rows.append([name,acc,change])
render_table(header,rows,str(out/'results.png'),title='Same examples, different presentation',subtitle=f"{s['n_items']} articles • six matched example sets • CPU bfloat16",footnote='95% paired bootstrap intervals resample articles within class and example sets.',width=1100)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(9,4.7),layout='constrained')
chat=s['accuracy']['chat']['draw_accuracy_pp'];inline=s['accuracy']['inline']['draw_accuracy_pp'];zero=s['accuracy']['zero']['estimate_pp']
for d,(a,b) in enumerate(zip(chat,inline)):
    ax.plot([0,1],[a,b],marker='o',lw=1.7,alpha=.85,label=f'Set {d+1}')
ax.axhline(zero,color='#222222',ls='--',lw=1.4,label=f'No examples: {zero:.1f}%')
ax.set(xticks=[0,1],xticklabels=['Chat turns','One message'],ylabel='Accuracy (%)',title='Each line keeps example content and order fixed',xlim=(-.15,1.55))
ax.legend(loc='center right',frameon=False);ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.18)
fig.savefig(out/'matched_sets.png',dpi=170)
