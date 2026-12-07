"""Known-truth paired-score design sensitivity, not new behavioral evidence."""
import argparse, json, math
from pathlib import Path
import numpy as np
from .run import iccs
def simulate():
    out=[]
    rng=np.random.default_rng(744037)
    for n in (60,120,240):
        for rho in (.5,.9):
            lowers=[];uppers=[];values=[]
            for _ in range(200):
                trait=rng.normal(size=(n,1))
                e=rng.normal(size=(n,2));v=rng.normal(size=(n,2))
                a=trait+math.sqrt(1/.40-1)*e
                b=trait+math.sqrt(1/.48-1)*(rho*e+math.sqrt(1-rho*rho)*v)
                j=rng.integers(n,size=(250,n))
                scores=iccs(b[j])[0]-iccs(a[j])[0]
                u,w=np.nanquantile(scores,[.025,.975])
                lowers.append(float(u));uppers.append(float(w));values.append(float(iccs(b)[0]-iccs(a)[0]))
            lo,hi=np.array(lowers),np.array(uppers)
            supports=float(np.mean(lo>0))
            cover=float(np.mean((lo<=.08)&(hi>=.08)))
            out.append({"n":n,"residual_correlation":rho,"truth_delta":.08,"n_studies":200,"bootstrap_per_study":250,
                        "median_delta":float(np.median(values)),"median_interval_halfwidth":float(np.median((hi-lo)/2)),
                        "fraction_entirely_above_zero":supports,"fraction_cover_truth":cover,
                        "mc_se_cover":math.sqrt(cover*(1-cover)/200),"mc_se_above_zero":math.sqrt(supports*(1-supports)/200)})
    return {"synthetic":True,"seed":744037,"scenarios":out}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    opt=p.parse_args()
    opt.out.write_text(json.dumps(simulate(),indent=2,sort_keys=True)+"\n")
if __name__=="__main__": main()
