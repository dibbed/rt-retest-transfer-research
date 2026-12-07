"""Direct paired task-by-estimator contrast; no trial-level data written."""
from __future__ import annotations
import argparse, csv, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import skew, spearmanr, trim_mean
from phase2.run import iccs, pair_maps, two_rule, BASELINE, LOCKED, SECONDARY_DIGESTS
from src.analysis import fetch, split, SEED

COG_TASKS=("flanker","stroop")
KEYS=(BASELINE,LOCKED,"median","winsor10","huber","mean_log_rt","wave_local_eb")
WINDOW=(.200,2.0)

def clean_number(x):
    return float(x) if np.isfinite(x) else None

def huber(x):
    med=np.median(x); s=np.median(abs(x-med))*1.4826
    if s<=1e-12: return float(med)
    mu=med
    for _ in range(60):
        d=np.abs(x-mu)
        w=np.minimum(1,1.345*s/np.maximum(d,1e-15))
        new=np.dot(w,x)/w.sum()
        if abs(new-mu)<=1e-10: return float(new)
        mu=new
    return float(mu)

def winsor(x):
    z=np.sort(x)
    k=int(.1*len(z))
    return float(np.clip(z,z[k],z[-k-1]).mean())

def loo_eb(y,v):
    """Wave-local estimated Gaussian prior, one person omitted per fitted prior."""
    n=len(y); mu=(y.sum()-y)/(n-1)
    var=(np.sum(y*y)-y*y-(n-1)*mu*mu)/(n-2)
    tau=np.maximum(0,var-(v.sum()-v)/(n-1))
    w=np.divide(tau,tau+v,out=np.zeros_like(tau),where=tau+v>0)
    return mu+w*(y-mu)

def panel(m,keys):
    return np.array([m[i][k] for i in sorted(m) for k in keys]).reshape(len(m),len(keys),2)

def contrast(a, b, boot=10000, seed=711353):
    """a/b: n, two estimators, two waves. Bootstrap persons jointly across tasks."""
    if a.shape!=b.shape or a.ndim!=3 or a.shape[1:]!=(2,2) or len(a)<8:
        raise ValueError("Need aligned person-by-estimator-by-wave arrays")
    n=len(a)
    aa=a.transpose(1,0,2);bb=b.transpose(1,0,2)
    p,q=(iccs(m)[0] for m in (aa,bb))
    ss=np.random.default_rng(seed)
    raw=[]
    for i in range(0,boot,400):
        j=ss.integers(n,size=(min(400,boot-i),n))
        fa=iccs(a[j,1,:])[0]-iccs(a[j,0,:])[0]
        st=iccs(b[j,1,:])[0]-iccs(b[j,0,:])[0]
        raw.extend((fa-st).tolist())
    raw=np.array(raw);raw=raw[np.isfinite(raw)]
    if len(raw)<boot*.95: raise ValueError("Insufficient finite paired resamples")
    return {"n":n,"flanker_ref":float(p[0]),"flanker_trim":float(p[1]),"stroop_ref":float(q[0]),"stroop_trim":float(q[1]),
      "flanker_delta":float(p[1]-p[0]),"stroop_delta":float(q[1]-q[0]),"interaction":float((p[1]-p[0])-(q[1]-q[0])),
      "ci95":np.quantile(raw,[.025,.975]).tolist(),"finite_replicates":len(raw)}

def component_scores(x):
    z=x*1000
    n,k=z.shape
    m=z.mean();rr=z.mean(axis=1);cc=z.mean(axis=0)
    msr=k*np.sum((rr-m)**2)/(n-1);msc=n*np.sum((cc-m)**2)/(k-1)
    mse=np.sum((z-rr[:,None]-cc[None,:]+m)**2)/((n-1)*(k-1))
    return {"between_subject_ms2":float((msr-mse)/k),"wave_component_ms2":float((msc-mse)/n),
        "residual_ms2":float(mse),"subject_mean_square":float(msr),"wave_mean_square":float(msc),
        "mean_wave_shift_ms":float(cc[1]-cc[0]),"wave_difference_sd_ms":float(np.std(np.diff(z,axis=1),ddof=1)),
        "within_wave_person_variances_ms2":z.var(axis=0,ddof=1).tolist()}

def group_diagnostics(groups,ids,cond):
    out=[]
    for i in ids:
        for w in (1,2):
            x=groups[i,w,cond];p50,p95=np.quantile(x,[.5,.95]); sd=np.std(x,ddof=1)
            out.append((len(x),1000*p50,1000*x.mean(),1000*sd,1000*(p95-p50),
                        skew(x,bias=False) if sd>1e-12 else np.nan,1000*(x.mean()-trim_mean(x,.1))))
    a=np.asarray(out)
    return {k:float(np.nanmedian(v)) for k,v in zip(("trial_count","rt_median_ms","rt_mean_ms","rt_sd_ms","upper_spread_95_minus_50_ms","unbiased_skew","mean_minus_trim_ms"),a.T)}

def rivals(groups,ids,paired):
    score={k:np.empty((len(ids),2)) for k in KEYS}
    v=np.empty((len(ids),2))
    for j,i in enumerate(ids):
        for w in (1,2):
            c,t=[groups[i,w,k] for k in ("congruent","incongruent")]
            for k,fun in (("median",np.median),("winsor10",winsor),("huber",huber),("mean_log_rt",lambda a:np.log(a).mean())):
                score[k][j,w-1]=fun(t)-fun(c)
            for k in (BASELINE,LOCKED):
                score[k][j,w-1]=paired[i][k][w-1]
            v[j,w-1]=np.var(t,ddof=1)/len(t)+np.var(c,ddof=1)/len(c)
    for w in (0,1): score['wave_local_eb'][:,w]=loo_eb(score[BASELINE][:,w],v[:,w])
    return {k:{"icc_a1":clean_number(iccs(v)[0]),"icc_c1":clean_number(iccs(v)[1]),
            "same_wave_rank_correlations_vs_mean":[clean_number(spearmanr(v[:,w],score[BASELINE][:,w]).statistic) if np.std(v[:,w])>0 else None for w in (0,1)]}
            for k,v in score.items()}

def equal_trial(a,b,ids):
    pool=[i for i in ids if all(len(x[i,w,c])>=20 for x in (a,b) for w in (1,2) for c in ("congruent","incongruent"))]
    if len(pool)<8:return {"eligible_n":len(pool),"status":"insufficient"}
    r=np.random.default_rng(815787);d=[]
    for _ in range(25):
        arrays=[]
        for x in (a,b):
            out=np.empty((2,len(pool),2))
            for o,i in enumerate(pool):
                for w in (1,2):
                    c,t=[r.choice(x[i,w,k],20,replace=False) for k in ("congruent","incongruent")]
                    out[0,o,w-1]=t.mean()-c.mean()
                    out[1,o,w-1]=trim_mean(t,.1)-trim_mean(c,.1)
            z=iccs(1000*out)[0]; arrays.append(float(z[1]-z[0]))
        d.append(arrays[0]-arrays[1])
    return {"eligible_n":len(pool),"trials_per_cell":20,"repeats":25,"median_interaction":float(np.median(d)),
            "random_thinning_range":[float(min(d)),float(max(d))]}

def run_panel(a,b,used=None):
    ma,mb=pair_maps(a),pair_maps(b)
    roster=(ma[2]&mb[2]) if used is None else set(used)
    sa=two_rule(ma[3],roster);sb=two_rule(mb[3],roster)
    ids=sorted(set(sa)&set(sb))
    sa={k:sa[k] for k in ids};sb={k:sb[k] for k in ids}
    x,y=panel(sa,(BASELINE,LOCKED)),panel(sb,(BASELINE,LOCKED))
    main=contrast(x,y)
    main["raw_common_roster_n"]=len(roster)
    for task,groups,m,s,d in (("flanker",ma[3],x,sa,a),("stroop",mb[3],y,sb,b)):
        raw=d[d.id.isin(ids)&d.itemcov_condition.isin(("congruent","incongruent"))]
        acc=raw.groupby(["id","wave","itemcov_condition"]).resp.mean()
        by_condition={c:float(acc.xs(c,level="itemcov_condition").median()) for c in ("congruent","incongruent")}
        main[task]={"median_cell_accuracy":by_condition,"trial_distribution_cells":{c:group_diagnostics(groups,ids,c) for c in ("congruent","incongruent")},
          "mean_components":component_scores(m[:,0,:]),"trim_components":component_scores(m[:,1,:]),
          "tail_score_icc_a1":clean_number(iccs(1000*(m[:,0,:]-m[:,1,:]))[0]),
          "rivals":rivals(groups,ids,s)}
    main["equal_trial_diagnostic"]=equal_trial(ma[3],mb[3],ids)
    return main

def check_file(p,sha):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=sha: raise ValueError(f"{p.name}: wrong source digest")
    return pd.read_csv(p,dtype={"id":str})

def main():
    q=argparse.ArgumentParser()
    q.add_argument("--data",type=Path,required=True)
    q.add_argument("--out",type=Path,required=True)
    o=q.parse_args()
    base=o.data; out={}
    previous=json.loads((Path(__file__).resolve().parents[1]/"phase2/results/phase2.json").read_text())
    for cohort in ("hedge1","hedge2","btsrw_standard"):
        ds=[]
        for t in COG_TASKS:
            n=f"{cohort}_{t}"
            if cohort=="btsrw_standard": h=SECONDARY_DIGESTS[n]
            else:
                h=json.loads((base/f"{n}.json").read_text())["normalized_sha256"]
                if h!=previous["external"][n]["provenance"]["normalized_sha256"]:
                    raise ValueError("Phase 2 Hedge provenance changed")
            ds.append(check_file(base/f"{n}.csv",h))
        out[cohort]=run_panel(*ds)
    p={}
    for t in ("stroop","simon","ant_flanker"):
        f=base/f"{t}.csv";fetch(t,f);p[t]=pd.read_csv(f,dtype={"id":str})
    sources=[]
    for t in ("stroop","simon"):
        s=p[t]; sources.append(set(s[s.wave==1].id)&set(s[s.wave==2].id))
    _,hold=split(sources[0]&sources[1],SEED)
    out["enkavi_holdout"]=run_panel(p["ant_flanker"],p["stroop"],hold)
    o.out.write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+"\n")
    for k,z in out.items():print(k,z["n"],z["flanker_delta"],z["stroop_delta"],z["interaction"],z["ci95"])
if __name__=="__main__":main()
