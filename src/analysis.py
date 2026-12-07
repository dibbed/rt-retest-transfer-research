"""Reaction-time scoring-rule selection and held-out retest agreement."""
import argparse
import hashlib
import json
import math
import urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import trim_mean

TASKS=("stroop","simon","ant_flanker")
BASE="https://redivis.com/api/v1/tables/datapages.item_response_warehouse_3%3Av17_0.enkavi_2019_"
DIGESTS={
 "stroop":"b1dffa473850aa7373923c93149de691f55ad9be54425c724a7d3234bc00dd5d",
 "simon":"a7230a58934fa9a1932920bb1b2021db6dace1a29875dc8d66ec9e5225d442b0",
 "ant_flanker":"ddfb4e811a884524095fc5b2a577eced4e1e0aa21deb766d941349207be0911c",
}
RULES=("mean_200_2000","mean_200_1500","mean_150_2500","median_200_2000",
       "trim10_200_2000","mad35_200_2000","mean_250_1200")
BASELINE=RULES[0]
SEED="rt-transfer-v01-391"
CONDITIONS=("congruent","incongruent")

def fetch(task,path):
    url=BASE+task+"/rows?format=csv"
    if not path.exists():
        with urllib.request.urlopen(url,timeout=60) as h: path.write_bytes(h.read())
    if hashlib.sha256(path.read_bytes()).hexdigest()!=DIGESTS[task]:
        raise ValueError(f"{task}: pinned source digest differs; do not silently substitute")

def score_trials(values,rule):
    low,high=[int(x)/1000 for x in rule.rsplit("_",2)[1:]]
    x=values[(values>=low)&(values<=high)]
    if rule.startswith("mad"):
        if len(x):
            m=np.median(x); s=np.median(abs(x-m))*1.4826
            if s>0: x=x[abs(x-m)<=3.5*s]
    if len(x)<15: return float('nan'),int(len(x))
    if rule.startswith("median"): y=np.median(x)
    elif rule.startswith("trim"): y=trim_mean(x,.1)
    else: y=np.mean(x)
    return float(y),int(len(x))

def preprocess(d):
    keys={"id","wave","resp","rt","itemcov_condition"}
    if not keys<=set(d.columns): raise ValueError("Unexpected trial schema")
    if set(d["wave"].unique())!={1,2}: raise ValueError("Unexpected wave coding")
    if not set(d["resp"].unique())<={0,1}: raise ValueError("Unexpected response coding")
    if not set(d.itemcov_condition.unique())<=set((*CONDITIONS,"neutral")) or not set(CONDITIONS)<=set(d.itemcov_condition.unique()):
        raise ValueError("Unexpected conditions")
    if d.id.isna().any(): raise ValueError("Missing subject identifier")
    pairs=set(d.loc[d.wave==1,"id"])&set(d.loc[d.wave==2,"id"])
    keep=d[(d.resp==1)&np.isfinite(d.rt)&d.itemcov_condition.isin(CONDITIONS)&d.id.isin(pairs)]
    scores={}; counts={}; reason={"correct_target_finite":int(len(keep)),"raw_trials":len(d),
          "raw_participants":int(d.id.nunique()),"paired":len(pairs),"missing_rt":int(d.rt.isna().sum()),
          "exact_duplicate_rows":int(d.duplicated().sum()),"by_wave":{int(k):int(v) for k,v in d.groupby('wave').id.nunique().items()}}
    for (pid,w,c),g in keep.groupby(["id","wave","itemcov_condition"],sort=True):
        x=g.rt.to_numpy(float)
        for rule in RULES:
            scores[pid,w,c,rule],counts[pid,w,c,rule]=score_trials(x,rule)
    out={}
    for pid in sorted(pairs):
        row={r:tuple(scores.get((pid,w,"incongruent",r),np.nan)-scores.get((pid,w,"congruent",r),np.nan) for w in (1,2)) for r in RULES}
        if all(np.isfinite(v).all() for v in row.values()): out[pid]=row
    reason["common_rule_eligible"]=len(out)
    reason["eligible_trials_by_rule"]={r:sum(n for (pid,w,c,k),n in counts.items() if k==r and pid in out) for r in RULES}
    return out,reason,pairs

def icc(a):
    x=np.asarray(a,dtype=float)
    n,k=x.shape
    if n<3 or k!=2: return float('nan')
    mean=x.mean()
    row=x.mean(axis=1)
    col=x.mean(axis=0)
    sr=k*np.sum((row-mean)**2)/(n-1)
    sc=n*np.sum((col-mean)**2)/(k-1)
    se=np.sum((x-row[:,None]-col[None,:]+mean)**2)/((n-1)*(k-1))
    den=sr+(k-1)*se+(k/n)*(sc-se)
    return float((sr-se)/den) if den>1e-14 else float('nan')

def split(ids,seed):
    rr=sorted(ids,key=lambda x: hashlib.sha256((seed+"\0"+str(x)).encode()).hexdigest())
    cut=math.floor(.60*len(rr))
    return rr[:cut],rr[cut:]

def arr(data,ids,rule):
    return np.array([data[i][rule] for i in ids],float)

def pair_summary(x):
    return dict(icc_a1=icc(x),pearson=float(np.corrcoef(x.T)[0,1]),
                mean_wave1_ms=float(1000*x[:,0].mean()),mean_wave2_ms=float(1000*x[:,1].mean()),
                mean_change_ms=float(1000*np.diff(x,axis=1).mean()))

def contrast(d,ids,rule,bootstrap=False):
    a=arr(d,ids,BASELINE); b=arr(d,ids,rule)
    out={"n":len(ids),"fixed":pair_summary(a),"selected":pair_summary(b),"delta":icc(b)-icc(a)}
    if bootstrap:
        rng=np.random.default_rng(952711)
        vals=[]
        for _ in range(2000):
            j=rng.integers(len(ids),size=len(ids))
            u=icc(b[j])-icc(a[j])
            if np.isfinite(u): vals.append(u)
        out["paired_bootstrap_percentile_95"]=[float(v) for v in np.quantile(vals,[.025,.975])]
        out["finite_bootstrap_replicates"]=len(vals)
    return out

def evaluate(data,ids,seed=SEED,bootstrap=True):
    a,b=split(ids,seed)
    assert a and b and not set(a)&set(b)
    ranking={rule:float(np.mean([icc(arr(data[t],a,rule)) for t in TASKS[:2]])) for rule in RULES}
    if not all(np.isfinite(list(ranking.values()))): raise ValueError("Degenerate development agreement")
    chosen=max(RULES,key=lambda r:ranking[r])
    return {"selected_rule":chosen,"development_n":len(a),"heldout_n":len(b),
      "development_rank":ranking,
      "training":{t:contrast(data[t],a,chosen) for t in TASKS[:2]},
      "heldout":{t:contrast(data[t],b,chosen,bootstrap and t==TASKS[2]) for t in TASKS}}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--data",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    a.data.mkdir(parents=True,exist_ok=True)
    data={}; audit={}; pairs=[]
    for t in TASKS:
        path=a.data/f"{t}.csv"
        fetch(t,path)
        d=pd.read_csv(path,dtype={"id":str})
        data[t],audit[t],pp=preprocess(d)
        pairs.append(pp)
    if not pairs[0]==pairs[1]==pairs[2]: raise ValueError("Paired identifier universes not equivalent")
    ids=set.intersection(*(set(data[t]) for t in TASKS))
    if len(ids)<50: raise ValueError("Too few common participants for planned split")
    main=evaluate(data,ids)
    alt=[evaluate(data,ids,SEED+f"-s{i}",False) for i in range(1,6)]
    result={"input_audit":audit,"raw_same_ids_all_tasks":len(pairs[0]),"common_eligible":len(ids),"main":main,
       "split_sensitivity":[{"selected_rule":r["selected_rule"],"ant_delta":r["heldout"]["ant_flanker"]["delta"]} for r in alt]}
    a.out.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
