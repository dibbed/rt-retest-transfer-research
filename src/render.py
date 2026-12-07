"""Generate aggregate-only output artifacts from frozen analysis JSON."""
import csv,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=json.loads(Path('results/primary.json').read_text())['main']
e=json.loads(Path('results/external_hedge.json').read_text())
jobs=[(f'{t.replace("ant_flanker","ANT Flanker").title()} ({s})',s,t,p[s][t]) for s,t in
      [('training','stroop'),('training','simon'),('heldout','stroop'),('heldout','simon'),('heldout','ant_flanker')]]
jobs += [(f'{t.title()} (external)','external',t,e[t]['contrast']) for t in ('flanker','stroop')]
f,ax=plt.subplots(figsize=(7,4.4),layout='constrained')
for j,(label,s,t,q) in enumerate(jobs):
    x=[q['fixed']['icc_a1'],q['selected']['icc_a1']]
    ax.plot(x,[j,j],color='#a0afae',zorder=1)
    ax.scatter(x[0],j,color='#735973',marker='o',label='Fixed reference' if not j else None,zorder=3)
    ax.scatter(x[1],j,color='#147973',marker='s',label='Selected rule' if not j else None,zorder=3)
ax.set_yticks(range(len(jobs)),[x[0] for x in jobs])
ax.invert_yaxis();ax.grid(axis='x',alpha=.14);ax.legend(loc='lower left')
ax.set_xlabel('ICC(A,1): absolute test–retest agreement')
f.savefig('figures/retention-icc.png',dpi=180)
with open('tables/aggregate_scores.tsv','w',newline='') as h:
    cols=['split','task','n','reference_icc','selected_icc','delta_icc','lower_ci','upper_ci']
    w=csv.writer(h,delimiter='\t');w.writerow(cols)
    for _,s,t,x in jobs:
        w.writerow([s,t,x['n'],x['fixed']['icc_a1'],x['selected']['icc_a1'],x['delta'],*x.get('paired_bootstrap_percentile_95',['',''])])
