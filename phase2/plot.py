"""Generate aggregate result table and two diagnostics without exposing participants."""
import csv,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).parent
d=json.loads((p/'results/phase2.json').read_text())
s=json.loads((p/'results/simulation.json').read_text())
x={"Enkavi ANT: target-free":d["anchor_and_target_free_enkavi"]["fixed_transfer"]}
x.update({k.replace("_"," ").title():v["main"] for k,v in {**d["external"],**d["secondary"]}.items()})
with (p/'results/summary.csv').open('w',newline='') as h:
    q=csv.writer(h);q.writerow(['cohort_task','eligible_n','reference_absolute','trim_absolute','delta','low95','high95','reference_consistency','trim_consistency'])
    for k,v in x.items():
        if 'delta_ci95' not in v: continue
        q.writerow([k,v['n'],v['reference_icc_a1'],v['locked_icc_a1'],v['delta_icc_a1'],*v['delta_ci95'],v['reference_icc_c1'],v['locked_icc_c1']])
f,ax=plt.subplots(figsize=(7,4.2),layout='constrained')
for j,(k,v) in enumerate(x.items()):
    m=v['delta_icc_a1'];a,b=v['delta_ci95']
    ax.errorbar(m,j,xerr=[[m-a],[b-m]],fmt='o',color='#08756c',capsize=3)
    ax.annotate(f"n={v['n']}",(b,j),xytext=(7,-4),textcoords='offset points',fontsize=8)
aliases={'Enkavi ANT: target-free':'Enkavi ANT (corrected)','Hedge1 Flanker':'Hedge 2018 S1 Flanker','Hedge1 Stroop':'Hedge 2018 S1 Stroop','Hedge2 Flanker':'Hedge 2018 S2 Flanker','Hedge2 Stroop':'Hedge 2018 S2 Stroop','Btsrw Standard Flanker':'Hedge 2019 Flanker','Btsrw Standard Stroop':'Hedge 2019 Stroop'}
ax.axvline(0,color='#333',linestyle='--');ax.set_yticks(range(len(x)),[aliases.get(k,k) for k in x]);ax.invert_yaxis()
ax.set_xlabel('Trimmed minus arithmetic ICC(A,1), paired 95% bootstrap')
ax.margins(x=.18);f.savefig(p/'figures/forest.png',dpi=190)
g,bx=plt.subplots(figsize=(6,3.8),layout='constrained')
for rho,color in [(.5,'#784965'),(.9,'#08756c')]:
    v=[z for z in s['scenarios'] if z['residual_correlation']==rho]
    bx.plot([z['n'] for z in v],[z['median_interval_halfwidth'] for z in v],marker='o',label=f'Error correlation {rho}',color=color)
bx.axhline(.05,linestyle='--',color='#555',label='Planning target .05')
bx.set(xlabel='Paired participants (simulated)',ylabel='Median 95% interval half-width')
bx.legend()
g.savefig(p/'figures/precision.png',dpi=190)
