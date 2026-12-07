"""Locked single-task WashU check. Source construction is in new_stroop_source."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
from phase2.run import pair_maps, two_rule, BASELINE, LOCKED
from .paired import iccs, panel

def summarize(d):
    _,audit,ids,groups=pair_maps(d)
    m=two_rule(groups,ids,minimum=15)
    out={"audit":audit,"matched_locked_n":len(m),"scope":"independent university, Stroop only"}
    if len(m)<8:
        out["status"]="insufficient pairs"
        return out
    a=panel(m,(BASELINE,LOCKED)); z=iccs(a.transpose(1,0,2))
    r=np.random.default_rng(711353)
    v=[]
    for i in range(0,10000,500):
        j=r.integers(len(m),size=(min(500,10000-i),len(m)))
        v.extend((iccs(a[j,1,:])[0]-iccs(a[j,0,:])[0]).tolist())
    v=np.array(v);v=v[np.isfinite(v)]
    if len(v)<9500: raise ValueError("Too many undefined resamples")
    out.update({"arithmetic_icc_a1":float(z[0][0]),"trim_icc_a1":float(z[0][1]),
                "arithmetic_icc_c1":float(z[1][0]),"trim_icc_c1":float(z[1][1]),
                "delta":float(z[0][1]-z[0][0]),"ci95":np.quantile(v,[.025,.975]).tolist(),
                "finite_replicates":len(v)})
    return out

def main():
    q=argparse.ArgumentParser()
    q.add_argument("--input",type=Path,required=True)
    q.add_argument("--normalized-sha256",required=True)
    q.add_argument("--out",type=Path,required=True)
    a=q.parse_args()
    digest=hashlib.sha256(a.input.read_bytes()).hexdigest()
    if digest!=a.normalized_sha256: raise ValueError("Unpinned normalized DMCC file")
    out=summarize(pd.read_csv(a.input,dtype={"id":str}))
    out["normalized_sha256"]=digest
    a.out.write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print(json.dumps(out,indent=2,allow_nan=False))
if __name__=="__main__":main()
