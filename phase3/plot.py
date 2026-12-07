"""Generate presentation plots from aggregate JSON and synthetic summaries."""
import csv,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).parent
d=json.loads((p/'results/paired.json').read_text())
names={"hedge1":"Hedge 2018 S1","hedge2":"Hedge 2018 S2","btsrw_standard":"Hedge 2019, 4-week","enkavi_holdout":"Enkavi holdout"}
order=list(names)
f,a=plt.subplots(figsize=(7.4,3.8),layout='constrained')
for j,key in enumerate(order):
    r=d[key];x=r['interaction'];lo,hi=r['ci95']
    a.errorbar(x,j,xerr=[[x-lo],[hi-x]],fmt='o',color='#08756c',capsize=4)
    a.annotate(f"n={r['n']}",(hi,j),xytext=(8,-4),fontsize=8,textcoords='offset points')
a.axvline(0,color='#444',ls='--'); a.set_yticks(range(4),list(names.values()));a.invert_yaxis();a.margins(x=.18)
a.set_xlabel('Flanker ΔICC minus Stroop ΔICC (paired 95% interval)')
a.set_title('Direct task contrast, same participants')
f.savefig(p/'figures/interaction.png',dpi=180)
m,ax=plt.subplots(1,2,figsize=(8,4.7),layout='constrained',sharey=True)
lab=[]
for v,key in enumerate(order):
    for j,t in enumerate(('flanker','stroop')):
        q=d[key][t];y=2*v+j;lab.append(f"{names[key]}: {t}")
        for w,metric in enumerate(('residual_ms2','between_subject_ms2')):
            b=q['mean_components'][metric];s=q['trim_components'][metric]
            val=100*(s/b-1) if b else 0
            ax[w].barh(y,val,color='#08756c' if t=='flanker' else '#ad6c4a')
for w,a in enumerate(ax):
    a.axvline(0,color='#333');a.set_xlabel('Change under trimming (%)')
    a.set_title(('Residual score variance','Between-person component')[w])
ax[0].set_yticks(range(8),lab);ax[0].invert_yaxis()
m.savefig(p/'figures/variance.png',dpi=180)
base=p/'simulation/rt_synthetic_mechanisms'
s1=list(csv.DictReader((base/'results.csv').open()))
s2=list(csv.DictReader((base/'extension/results.csv').open()))
vals=[next(s for s in s1 if s['scenario']=='grid_n60_t50'),*s2]
labels=['Core: 6% synthetic artifacts','Extension: near-normal, clean','Extension: near-normal, rare spikes','Extension: strong skew, clean']
f,a=plt.subplots(figsize=(7.2,3.7),layout='constrained')
for j,v in enumerate(vals):
    x,lo,hi=[float(v[k]) for k in ('delta','synthetic_quantile_low','synthetic_quantile_high')]
    a.errorbar(x,j,xerr=[[x-lo],[hi-x]],fmt='s',color='#645285',capsize=4)
a.set_yticks(range(4),labels);a.invert_yaxis();a.axvline(0,color='#333',ls='--')
a.set_xlabel('Trimmed minus arithmetic ICC; middle 95% of synthetic datasets')
a.set_title('Simulation only: assumptions can change the answer')
f.savefig(p/'figures/simulation.png',dpi=180)
with (p/'results/task_contrast.csv').open('w',newline='') as h:
    q=csv.writer(h);q.writerow(['cohort','n','flanker_delta','stroop_delta','interaction','low95','high95'])
    for k in order:
        e=d[k];q.writerow([k,e['n'],e['flanker_delta'],e['stroop_delta'],e['interaction'],*e['ci95']])
