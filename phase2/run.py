"""Frozen scoring comparison, target-free selection audit and external checks."""
from __future__ import annotations
import argparse, csv, hashlib, json, math
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, trim_mean
from src.analysis import RULES, BASELINE, SEED, preprocess, split, fetch

LOCKED = "trim10_200_2000"
COHORTS = {
 ("hedge1","flanker"):"ace1fa2fad27b2772ea7051024de3028a19759ff05e9b2134df3795a3fe2ea12",
 ("hedge1","stroop"):"1a73de07f08d39af9d67a82f4e243d6eadc5a1500c01630fa835bb16a4af729d",
}
SECONDARY_DIGESTS={"btsrw_standard_flanker":"7fc9aaf40f8c8fb9a38ed98cfd246b7bbb92d52dbbe46dafdb9090856258fa9a","btsrw_standard_stroop":"766c0210d1816f2b816f95a2038c7a85fb0332b8173d24d9a8400d6f50ac36ae"}
WAVES=(1,2)
CONDS=("congruent","incongruent")

def iccs(a):
    """Vectorized absolute agreement and consistency, single score, two waves."""
    x=np.asarray(a,dtype=float)
    n,k=x.shape[-2:]
    if n<3 or k!=2:
        raise ValueError("need at least three paired participants, two waves")
    m=x.mean(axis=(-2,-1),keepdims=True)
    row=x.mean(axis=-1,keepdims=True)
    col=x.mean(axis=-2,keepdims=True)
    r=k*np.sum(((row-m)**2)[...,0],axis=-1)/(n-1)
    c=n*np.sum(((col-m)**2)[...,0,:],axis=-1)/(k-1)
    e=np.sum((x-row-col+m)**2,axis=(-2,-1))/((n-1)*(k-1))
    da=r+(k-1)*e+(k/n)*(c-e)
    dc=r+(k-1)*e
    with np.errstate(divide="ignore",invalid="ignore"):
        return np.where(da>1e-14,(r-e)/da,np.nan),np.where(dc>1e-14,(r-e)/dc,np.nan)

def pair_maps(data):
    all_rules,audit,pairs=preprocess(data)
    valid=data[(data.resp==1)&np.isfinite(data.rt)&data.itemcov_condition.isin(CONDS)&data.id.isin(pairs)]
    groups={}
    for (pid,w,c),g in valid.groupby(["id","wave","itemcov_condition"],sort=True):
        x=g.rt.to_numpy(float)
        groups[pid,w,c]=x[(x>=.200)&(x<=2.000)]
    return all_rules,audit,pairs,groups

def two_rule(groups,ids,minimum=15):
    out={}
    for i in sorted(ids):
        a,b=[],[]
        for w in WAVES:
            c,t=[groups.get((i,w,k),np.array([])) for k in CONDS]
            if min(len(c),len(t))<minimum: break
            a.append(float(t.mean()-c.mean()))
            b.append(float(trim_mean(t,.1)-trim_mean(c,.1)))
        if len(a)==2: out[i]={BASELINE:tuple(a),LOCKED:tuple(b)}
    return out

def compare(scores, ids, chosen=LOCKED, boot=5000, detailed=True):
    ids=sorted(ids)
    if len(ids)<8: return {"n":len(ids),"status":"insufficient_pairs"}
    a=np.array([scores[i][BASELINE] for i in ids])*1000
    b=np.array([scores[i][chosen] for i in ids])*1000
    ap,ac=map(float,iccs(a));bp,bc=map(float,iccs(b))
    result={"n":len(ids),"reference_icc_a1":ap,"locked_icc_a1":bp,"delta_icc_a1":bp-ap,"reference_icc_c1":ac,"locked_icc_c1":bc}
    if not detailed: return result
    idx=np.random.default_rng(952711).integers(len(ids),size=(boot,len(ids)))
    ax,ay=iccs(a[idx]);bx,by=iccs(b[idx])
    def ci(x):
        x=x[np.isfinite(x)]
        return [float(v) for v in np.quantile(x,[.025,.975])] if len(x) else None
    diff=bx-ax
    if np.isfinite(diff).sum() < .95*boot:
        raise ValueError("Too many undefined paired absolute-agreement replicates")
    dci=ci(diff)
    result.update(reference_ci95=ci(ax),locked_ci95=ci(bx),delta_ci95=dci,
                  consistency_delta_ci95=ci(by-ay),finite_boot=int(np.isfinite(diff).sum()))
    result["conditional_halfwidth"]=None if dci is None else (dci[1]-dci[0])/2
    result["illustrative_n_for_halfwidth_0_05"]=None if dci is None else math.ceil(len(ids)*((dci[1]-dci[0])/.1)**2)
    for k,z in (("reference",a),("locked",b)):
        d=z[:,1]-z[:,0]; m=float(d.mean());s=float(d.std(ddof=1))
        result[k+"_score_behavior"]={"wave_means_ms":z.mean(axis=0).tolist(),"wave_sds_ms":z.std(axis=0,ddof=1).tolist(),
            "pearson":float(np.corrcoef(z.T)[0,1]),"spearman":float(spearmanr(z[:,0],z[:,1]).statistic),"mean_wave_shift_ms":m,
            "wave_difference_sd_ms":s,"wave_difference_rmse_ms":float(np.sqrt(np.mean(d*d))),"descriptive_agreement_limits_ms":[m-1.96*s,m+1.96*s]}
    result["cross_rule_wave_spearman"]=[float(spearmanr(a[:,w],b[:,w]).statistic) for w in range(2)]
    result["cross_rule_wave_sign_changes"]=[int(np.sum(np.sign(a[:,w])!=np.sign(b[:,w]))) for w in range(2)]
    return result

def rank_rules(data,train):
    train=sorted(train)
    ranks={r:float(np.mean([iccs(np.array([data[t][i][r] for i in train])*1000)[0] for t in ("stroop","simon")])) for r in RULES}
    return max(RULES,key=ranks.__getitem__),ranks

def enka(inp):
    data={t:pair_maps(pd.read_csv(inp/f"{t}.csv",dtype={"id":str})) for t in ("stroop","simon","ant_flanker")}
    src={t:data[t][0] for t in data}
    pairids=data["stroop"][2]&data["simon"][2]
    baseelig=set(src["stroop"])&set(src["simon"])
    alltr, allte=map(set,split(pairids,SEED))
    train=alltr&baseelig;target=data["ant_flanker"]
    scores=two_rule(target[3],allte)
    chosen,ranks=rank_rules(src,train)
    alt=compare(target[0],allte&set(target[0]),chosen) if chosen!=LOCKED else None
    sets=[set(sorted(pairids,key=lambda i:hashlib.sha256(("phase2-folds\0"+i).encode()).hexdigest())[f::5]) for f in range(5)]
    folds=[]
    for f,test in enumerate(sets,1):
        learn=(pairids-test)&baseelig
        ch,_=rank_rules(src,learn)
        v=test&set(target[0])
        folds.append({"fold":f,"train":len(learn),"winner":ch,"dynamic_same_sample":compare(target[0],v,ch,detailed=False),
                      "locked_same_sample":compare(target[0],v,LOCKED,detailed=False)})
    return {"pairs_in_development_tasks":len(pairids),"development_n":len(train),"raw_holdout_n":len(allte),
          "holdout_eligible_for_locked_pair":len(scores),"winner_target_free":chosen,"ranking":ranks,
          "fixed_transfer":compare(scores,scores),"dynamic_if_different_seven_rule_subset":alt,"outer_fold_diagnostic":folds}

def audit_external(d):
    allr,qa,pairs,groups=pair_maps(d)
    m=two_rule(groups,pairs)
    r={"audit":qa,"main":compare(m,m),"seven_rule_same_task":compare(allr,allr,detailed=False),"cutoff_sensitivity":{}}
    for k in (10,20):
        q=two_rule(groups,pairs,k)
        r["cutoff_sensitivity"][str(k)]=compare(q,q,detailed=False)
    return r

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--data",type=Path,required=True)
    a.add_argument("--out",type=Path,required=True)
    a.add_argument("--secondary",type=Path,nargs="*",default=[])
    x=a.parse_args()
    for t in ("stroop","simon","ant_flanker"): fetch(t,x.data/f"{t}.csv")
    r={"anchor_and_target_free_enkavi":enka(x.data),"external":{},"secondary":{}}
    for c in ("hedge1","hedge2"):
        for t in ("flanker","stroop"):
            p=x.data/f"{c}_{t}.csv"
            digest=hashlib.sha256(p.read_bytes()).hexdigest()
            meta=json.loads((x.data/f"{c}_{t}.json").read_text())
            if digest!=meta["normalized_sha256"] or ((c,t) in COHORTS and digest!=COHORTS[c,t]):
                raise ValueError("Hedge manifest/digest mismatch")
            r["external"][f"{c}_{t}"]=audit_external(pd.read_csv(p,dtype={"id":str}))
            r["external"][f"{c}_{t}"]["provenance"]={k:meta[k] for k in ("archive_url","content_sha256","normalized_sha256","archive_members","paired")}
    for p in x.secondary:
        digest=hashlib.sha256(p.read_bytes()).hexdigest()
        if digest!=SECONDARY_DIGESTS.get(p.stem): raise ValueError(f"{p.stem}: unregistered or wrong normalized digest")
        r["secondary"][p.stem]=audit_external(pd.read_csv(p,dtype={"id":str}))
        r["secondary"][p.stem]["normalized_sha256"]=digest
    x.out.write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n")
    for k,v in {**r["external"],**r["secondary"],"enkavi_corrected":{"main":r["anchor_and_target_free_enkavi"]["fixed_transfer"]}}.items():
        z=v["main"]
        print(k,z["n"],z["reference_icc_a1"],z["locked_icc_a1"],z["delta_icc_a1"],z["delta_ci95"])
if __name__=="__main__": main()
