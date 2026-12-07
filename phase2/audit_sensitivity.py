import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from src import analysis as m
p=argparse.ArgumentParser()
p.add_argument("--data",type=Path,required=True)
paths=p.parse_args().data
for task in m.TASKS: m.fetch(task,paths/f"{task}.csv")
raw={task:pd.read_csv(paths/f"{task}.csv",dtype={"id":str}) for task in m.TASKS}
ORIG=m.RULES
ENUM=(m.BASELINE,"median_200_2000","trim10_200_2000","mean_250_1250","median_250_1250","mean_150_2500","mad35_200_2000")
def icc2(a):
    s=np.var(a.mean(axis=-1),axis=-1,ddof=1)*2
    d=a[...,1]-a[...,0]
    e=np.var(d,axis=-1,ddof=1)/2
    bias=d.mean(axis=-1)**2
    ans=(s-e)/(s + (1-2/a.shape[-2])*e + bias)
    return ans
def boot(a,b,n,seed):
    rng=np.random.default_rng(seed)
    change=[]
    for i in range(0,n,1000):
        idx=rng.integers(len(a),size=(min(1000,n-i),len(a)))
        vals=icc2(b[idx])-icc2(a[idx])
        change.extend(vals[np.isfinite(vals)])
    return np.quantile(change,[.025,.975]).tolist()
def make(rules):
    m.RULES=rules
    ready={}; paired={}
    for task,r in raw.items():
        ready[task],_,paired[task]=m.preprocess(r)
    assert paired[m.TASKS[0]] == paired[m.TASKS[1]]
    return ready,paired[m.TASKS[0]]
def decision(ready,train):
    scores={rule:float(np.mean([m.icc(m.arr(ready[t],train,rule)) for t in m.TASKS[:2]])) for rule in m.RULES}
    assert all(np.isfinite(list(scores.values())))
    rule=max(m.RULES,key=lambda r:scores[r])
    return rule,scores
def evalx(ready,train,test,more=False):
    rule,rank=decision(ready,train)
    assert not set(train).intersection(test)
    a=m.arr(ready[m.TASKS[2]],test,m.BASELINE)
    b=m.arr(ready[m.TASKS[2]],test,rule)
    base=m.icc(a); selected=m.icc(b)
    assert abs(base-icc2(a))<1e-12
    assert abs(selected-icc2(b))<1e-12
    return dict(train_n=len(train),test_n=len(test),rule=rule,train_rank=rank,base=base,selected=selected,delta=selected-base,ci2k=boot(a,b,2000,952711),ci50k=boot(a,b,50000,952711) if more else None, ci50k_alt=boot(a,b,50000,864331) if more else None)
r={}
for tag,rules in (("ordered_final_code",ORIG),("numbered_list_literal",ENUM)):
    ready,raw_ids=make(rules)
    dev_ok=set(ready[m.TASKS[0]])&set(ready[m.TASKS[1]])
    target_ok=set(ready[m.TASKS[2]])
    all_ok=dev_ok&target_ok
    train,test=m.split(all_ok,m.SEED)
    common=evalx(ready,train,test,True)
    train0,test0=m.split(raw_ids,m.SEED)
    blind=evalx(ready,[i for i in train0 if i in dev_ok],[i for i in test0 if i in target_ok],True)
    train1,test1=m.split(dev_ok,m.SEED)
    source=evalx(ready,train1,[i for i in test1 if i in target_ok])
    r[tag]=dict(raw_n=len(raw_ids),development_task_eligible=len(dev_ok),target_eligible=len(target_ok),all_task_eligible=len(all_ok),global_complete_case=common,raw_roster_split=blind,source_eligible_split=source)
print(json.dumps(r,indent=2))
