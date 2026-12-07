"""Reproduce the frozen synthetic mean-vs-trimmed retest mechanism study."""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

REPS=500
SEED=741953

def score_cells(rt):
    valid=(rt>=.200)&(rt<=2.000)
    n=valid.sum(-1)
    expected=n//10
    mean=np.sum(np.where(valid,rt,0.),axis=-1)/np.maximum(1,n)
    ordered=np.sort(np.where(valid,rt,np.inf),axis=-1)
    j=np.arange(rt.shape[-1])
    keep=(j>=expected[...,None])&(j<(n-expected)[...,None])
    trim=np.sum(np.where(keep,ordered,0.),axis=-1)/np.maximum(1,n-2*expected)
    return mean,trim,n

def anova(x):
    n,k=x.shape
    bars=x.mean(1)
    waves=x.mean(0)
    gm=x.mean()
    ms_s=k*np.sum((bars-gm)**2)/(n-1)
    ms_w=n*np.sum((waves-gm)**2)/(k-1)
    ms_e=np.sum((x-bars[:,None]-waves[None,:]+gm)**2)/((n-1)*(k-1))
    v_s=(ms_s-ms_e)/k
    v_w=(ms_w-ms_e)/n
    den=v_s+v_w+ms_e
    return dict(icc=v_s/den if den>1e-14 else np.nan,ms_subject=ms_s,ms_wave=ms_w,ms_error=ms_e,
                var_subject=v_s,var_wave=v_w,var_residual=ms_e,wave_change_ms=1000*(waves[1]-waves[0]))

def errors(x,y):
    err=1000*(x-y)
    return dict(bias_ms=err.mean(),rmse_ms=np.sqrt((err**2).mean()),error_sd_ms=err.std(ddof=1))

def simulation(rng, n, trials, tau, p, sigma_between, sigma_within, rho, practice):
    b=rng.normal(.500,.050,n)
    trait=rng.normal(.065,sigma_between,n)
    u=rng.normal(0,sigma_within,(n,2))
    u[:,1]=rho*u[:,0]+np.sqrt(1-rho**2)*u[:,1]
    truth=trait[:,None]+u+np.array((0,practice))
    centers=b[:,None,None]+truth[:,:,None]*np.array((0.,1.))
    size=(n,2,2,trials)
    rt=centers[...,None]+rng.normal(0,.045,size)+rng.exponential(tau,size)-tau
    if p>0:
        is_spike=rng.random(size)<p
        rt[is_spike]+=.60+rng.exponential(.15,int(is_spike.sum()))
    rawmean,rawtrim,count=score_cells(rt)
    eligible=np.min(count,axis=(1,2))>=15
    a=rawmean[eligible,:,1]-rawmean[eligible,:,0]
    b=rawtrim[eligible,:,1]-rawtrim[eligible,:,0]
    o=truth[eligible]
    if len(a)<3:
        return None,int(eligible.sum())
    methods={"mean":anova(a)|errors(a,o),"trim":anova(b)|errors(b,o),"oracle":anova(o)}
    if not all(np.isfinite(v["icc"]) for v in methods.values()):
        return None,int(eligible.sum())
    return methods,int(eligible.sum())

def check_freeze(root):
    for line in (root/"freeze.sha256").read_text().splitlines():
        digest,name=line.split()
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise RuntimeError(f"Frozen file modified: {name}")

def point(x): return float(np.mean(x))
def avg_many(x): return {k:float(np.mean([row[k] for row in x])) for k in x[0]}

def run(root):
    check_freeze(root)
    with (root/"design.csv").open(newline="") as f: rows=list(csv.DictReader(f))
    results=[]
    for row,seed in zip(rows,np.random.SeedSequence(SEED).spawn(len(rows)),strict=True):
        name=row["scenario"]
        desc={k:(int(v) if k in {"n","trials"} else float(v)) for k,v in row.items() if k!="scenario"}
        rng=np.random.default_rng(seed)
        valid=[]; eligible=[]
        for _ in range(REPS):
            res,n=simulation(rng,**desc)
            eligible.append(n)
            if res is not None:valid.append(res)
        delta=np.array([v["trim"]["icc"]-v["mean"]["icc"] for v in valid])
        mu=point(delta); mcse=float(np.std(delta,ddof=1)/np.sqrt(len(delta)))
        pp=point(delta>0)
        results.append({"scenario":name,**desc,"reps_planned":REPS,"reps_valid":len(valid),
                        "eligible_n_mean":point(eligible),"delta":mu,"mcse_delta":mcse,
                        "mc95_low":mu-1.96*mcse,"mc95_high":mu+1.96*mcse,
                        "synthetic_quantile_low":float(np.quantile(delta,.025)),
                        "synthetic_quantile_high":float(np.quantile(delta,.975)),
                        "p_positive":pp,"mcse_p_positive":float(np.sqrt(pp*(1-pp)/len(delta))),
                        **{kind:avg_many([v[kind] for v in valid]) for kind in ("mean","trim","oracle")}})
        print(name,len(valid),f"delta={mu:+.5f} mcse={mcse:.5f}",flush=True)
    (root/"results.json").write_text(json.dumps({"synthetic":True,"rng_version":np.__version__,"results":results},indent=2,allow_nan=False)+"\n")
    flatten=[{**{k:v for k,v in r.items() if not isinstance(v,dict)},
              **{f"{m}_{k}":v for m in ("mean","trim","oracle") for k,v in r[m].items()}} for r in results]
    with (root/"results.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=flatten[0].keys());writer.writeheader();writer.writerows(flatten)

if __name__=="__main__":run(Path(__file__).resolve().parent)
