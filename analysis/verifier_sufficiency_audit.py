"""Audit whether the binary post-replan verifier separates intervention value.

Offline only. Uses the 96-state second-stage archive and does not modify the frozen archive.
"""
from collections import defaultdict
from pathlib import Path
import csv, json, numpy as np

ROOT=Path(__file__).resolve().parent; E=ROOT/'evidence'
rows=list(csv.DictReader((E/'second_decisions.csv').open()))
by=defaultdict(dict)
for r in rows: by[(r['model'],r['key'])][r['policy']]=r

def arr(m,pol,col='passed'):
    ks=sorted(k for mm,k in by if mm==m)
    return ks,np.array([int(by[(m,k)][pol][col]) for k in ks])

def bootstrap_task(vals, tasks, seed=17, B=20000):
    ut=sorted(set(tasks)); means=np.array([vals[np.array(tasks)==t].mean() for t in ut])
    rng=np.random.default_rng(seed); boots=np.array([means[rng.integers(0,len(means),len(means))].mean() for _ in range(B)])
    return float(means.mean()), tuple(np.quantile(boots,[.025,.975]))

out=[]; rows_group=[]; rows_policy=[]
for m in ('g','q'):
    ks,y0=arr(m,'one'); _,y1=arr(m,'retry'); _,y2=arr(m,'repair');
    v=np.array([int(by[(m,k)]['probe_repair']['probe1']) for k in ks])
    tasks=np.array([k.split('_')[0] for k in ks])
    gain2=y2-y0; gain1=y1-y0
    # Verifier-only rules with same extra-call budget as incumbent.
    b=int((v==0).sum())
    rules={
      'stop':np.zeros(len(ks),int),
      'repair_if_fail':np.where(v==0,2,0),
      'repair_if_pass':np.where(v==1,2,0),
      'retry_if_fail':np.where(v==0,1,0),
      'retry_if_pass':np.where(v==1,1,0),
    }
    feasible=[]
    for name,a in rules.items():
        extra=(a!=0); y=np.where(a==0,y0,np.where(a==1,y1,y2))
        if int(extra.sum())<=b: feasible.append((int(y.sum()),name,int(extra.sum())))
        rows_policy.append(dict(model=m,policy=name,success=int(y.sum()),extra=int(extra.sum()),budget=b,feasible=int(extra.sum()<=b)))
    feasible.sort(reverse=True)
    # noise simulation for p-flips
    noise=[]
    for eps in np.linspace(0,0.5,11):
      vals=[]; costs=[]
      for seed in range(200):
        rng=np.random.default_rng(seed); vv=v.copy(); flip=rng.random(len(vv))<eps; vv[flip]=1-vv[flip]
        aa=np.where(vv==0,2,0); yy=np.where(aa==0,y0,y2)
        vals.append(yy.mean()); costs.append(float((aa!=0).sum()))
      noise.append(dict(model=m,flip_rate=float(eps),success_mean=float(np.mean(vals)),success_sd=float(np.std(vals)),extra_calls_mean=float(np.mean(costs)),extra_calls_sd=float(np.std(costs))))
    for z in noise: out.append(z)
    for group,gmask in [('pass',v==1),('fail',v==0)]:
      for action,gain in [('repair',gain2),('retry',gain1)]:
        mean,ci=bootstrap_task(gain[gmask],tasks[gmask]) if gmask.any() else (float('nan'),(float('nan'),float('nan')))
        rows_group.append(dict(model=m,verifier_group=group,action=action,n=int(gmask.sum()),
                               gain_sum=int(gain[gmask].sum()),gain_mean=float(gain[gmask].mean()),
                               task_boot_lo=float(ci[0]),task_boot_hi=float(ci[1])))
    print('\n',m,'V pass/fail',int((v==1).sum()),int((v==0).sum()),'budget',b)
    print('repair gains pass/fail',int(gain2[v==1].sum()),int(gain2[v==0].sum()),'means',gain2[v==1].mean(),gain2[v==0].mean())
    print('retry gains pass/fail',int(gain1[v==1].sum()),int(gain1[v==0].sum()),'means',gain1[v==1].mean(),gain1[v==0].mean())
    print('verifier rules',feasible)
    print('noise',[(round(z['flip_rate'],2),round(z['success_mean'],3)) for z in noise])

with (E/'verifier_group_gains.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows_group[0]));w.writeheader();w.writerows(rows_group)
with (E/'verifier_only_policies.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows_policy[0]));w.writeheader();w.writerows(rows_policy)
with (E/'verifier_noise.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
