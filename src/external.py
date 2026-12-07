"""Verify the frozen scoring rule on independently recruited Hedge Study 1."""
import argparse,json,hashlib
from pathlib import Path
import pandas as pd
from .analysis import preprocess,contrast
DIGESTS={"flanker":"ace1fa2fad27b2772ea7051024de3028a19759ff05e9b2134df3795a3fe2ea12","stroop":"1a73de07f08d39af9d67a82f4e243d6eadc5a1500c01630fa835bb16a4af729d"}
def main():
    q=argparse.ArgumentParser()
    q.add_argument("--data",type=Path,required=True)
    q.add_argument("--primary",type=Path,required=True)
    q.add_argument("--out",type=Path,required=True)
    a=q.parse_args()
    chosen=json.loads(a.primary.read_text())["main"]["selected_rule"]
    if chosen!="trim10_200_2000": raise RuntimeError("Locked external rule mismatch")
    res={}
    for t in ("flanker","stroop"):
        path=a.data/f"hedge1_{t}.csv"
        if hashlib.sha256(path.read_bytes()).hexdigest()!=DIGESTS[t]: raise ValueError(f"{t}: unexpected normalized input digest")
        d=pd.read_csv(path,dtype={"id":str})
        data,audit,_=preprocess(d)
        if len(data)<20: raise ValueError(f"{t}: too few eligible external pairs")
        res[t]={"audit":audit,"contrast":contrast(data,sorted(data),chosen,True)}
    a.out.write_text(json.dumps(res,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print(json.dumps(res,indent=2))
if __name__=="__main__": main()
