from __future__ import annotations
import csv, json, math
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
EVID = ROOT / 'evidence'
OUT = EVID / 'v25_offline'
OUT.mkdir(exist_ok=True)


def read_csv(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))

def num(row, key, default=None):
    v = row.get(key, '')
    if v in ('', None): return default
    try: return float(v)
    except Exception: return default

def load_first_stage():
    rows = read_csv(EVID/'binary_sufficiency_146'/'ledger_146.csv')
    by = defaultdict(list)
    for r in rows:
        by[r['model']].append(r)
    return by

def load_second_stage():
    rows = read_csv(EVID/'binary_sufficiency_96'/'ledger_96.csv')
    by = defaultdict(list)
    for r in rows:
        by[r['model']].append(r)
    return by

def compression_stats(deltas, verifier, lambdas):
    # D is the expected net advantage of continue for an observed paired state.
    # Treat the frozen archive as an empirical distribution over states.
    out=[]
    n=len(deltas)
    for lam in lambdas:
        D=[d-lam for d in deltas]
        full=sum(max(x,0) for x in D)/n
        groups=defaultdict(list)
        for x,v in zip(D,verifier): groups[v].append(x)
        v_only=0.0
        group_rows=[]
        for v,xs in sorted(groups.items()):
            mean=sum(xs)/len(xs)
            value=max(mean,0)*len(xs)/n
            v_only += value
            pos=sum(max(x,0) for x in xs)/len(xs)
            neg=sum(max(-x,0) for x in xs)/len(xs)
            loss=min(pos,neg)*len(xs)/n
            group_rows.append({'verifier':int(v),'n':len(xs),'mean_D':mean,'E_D_plus':pos,'E_D_minus':neg,'group_loss':loss})
        out.append({'lambda':lam,'full_value':full,'binary_value':v_only,'compression_loss':full-v_only,'groups':group_rows})
    return out

def budget_curve(rows):
    n=len(rows)
    fail=[r for r in rows if int(float(r['verifier']))==0]
    gains=[num(r,'delta_success',0) or 0 for r in rows]
    fail_gains=[g for r,g in zip(rows,gains) if int(float(r['verifier']))==0]
    n_f=len(fail)
    n_pos=sum(1 for g in fail_gains if g>0)
    p=n_f/n
    q=n_pos/n_f if n_f else 0
    out=[]
    for k in range(n+1):
        b=k/n
        theory=(b*(1-q) if b <= p*q else (q*(p-b) if b < p else 0.0))
        exact=(min(k,n_pos) - q*min(k,n_f))/n if n_f else 0.0
        out.append({'K':k,'budget_fraction':b,'theory_regret':theory,'exact_archive_regret':exact,'n':n,'n_fail':n_f,'n_positive_fail':n_pos,'p':p,'q':q})
    return out, {'n':n,'n_fail':n_f,'n_positive_fail':n_pos,'p':p,'q':q,'b_star':p*q,'R_max':p*q*(1-q)}

summary={}
all_curves=[]
for model,rows in load_first_stage().items():
    deltas=[num(r,'delta_success',0) or 0 for r in rows]
    verifier=[int(float(r['verifier'])) for r in rows]
    cur, pars=budget_curve(rows)
    all_curves.extend([dict(model=model, **x) for x in cur])
    comp=compression_stats(deltas, verifier, [0.0,0.05,0.1,0.2,0.3,0.5])
    summary[model]={'first_stage':pars,'compression':comp}

for model,rows in load_second_stage().items():
    deltas=[num(r,'delta_repair',0) or 0 for r in rows]
    verifier=[int(float(r['verifier'])) for r in rows]
    comp=compression_stats(deltas, verifier, [0.0,0.05,0.1,0.2,0.3])
    # Reuse budget formula for the repair archive when positive gains are contained in fail states.
    pseudo=[]
    for r,d in zip(rows,deltas):
        pseudo.append({'verifier':r['verifier'],'delta_success':d})
    cur, pars=budget_curve(pseudo)
    summary[model]['second_stage']={'budget':pars,'compression':comp}

with open(OUT/'information_budget_curve.csv','w',newline='') as f:
    fields=list(all_curves[0].keys())
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(all_curves)
with open(OUT/'v25_theory_summary.json','w') as f: json.dump(summary,f,indent=2)

# Summarize existing leave-one-task-out feature diagnostics without treating them as a new deployed method.
feat=read_csv(EVID/'binary_sufficiency_96'/'feature_lto.csv')
agg=defaultdict(lambda:{'n':0,'success':0,'calls':0,'tasks':0})
seen=defaultdict(set)
for r in feat:
    k=(r['model'],r['feature'])
    agg[k]['n'] += int(r['test_n']); agg[k]['success'] += int(r['test_success']); agg[k]['calls'] += int(r['extra_calls']); seen[k].add(r['heldout_task'])
rows=[]
for (model,feature),a in sorted(agg.items()):
    rows.append({'model':model,'feature':feature,'heldout_tasks':len(seen[(model,feature)]),'n':a['n'],'success':a['success'],'success_rate':a['success']/a['n'],'extra_calls':a['calls']})
with open(OUT/'feature_lto_summary.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

print(json.dumps(summary,indent=2))
print('wrote', OUT)
