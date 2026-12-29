from __future__ import annotations
import csv, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'evidence'
OUT=E/'p0_upgrade'
OUT.mkdir(exist_ok=True)

# ---------- valid200 audit ----------
V=E/'valid200'
res=json.load(open(V/'V25_VALID200_RESULTS.json'))
states=json.load(open(V/'states_valid200.json'))
rows=[]
for m, rs in res.items():
    for r in rs: rows.append({'model':m, **r})
# rebuild task-level summaries and leave-one-task-out macro gains
summary=[]
for m, rs in res.items():
    by=defaultdict(list)
    for r in rs: by[str(r['task'])].append(r)
    for task, rr in sorted(by.items()):
        n=len(rr)
        fixed=sum(int(r['fixed']) for r in rr)
        gated=sum(int(r['gated']) for r in rr)
        summary.append({'model':m,'task':task,'n':n,'fixed':fixed,'vgbc':gated,
                        'delta_pp':100*(gated-fixed)/n})
with open(OUT/'valid200_task_audit.csv','w',newline='') as f:
    w=csv.DictWriter(f, fieldnames=summary[0].keys()); w.writeheader(); w.writerows(summary)
# macro and leave-one-out by model
loo=[]; audit={}
for m in ['g','q']:
    rr=[x for x in summary if x['model']==m]
    macro=sum(x['delta_pp'] for x in rr)/len(rr)
    signs={'positive':sum(x['delta_pp']>1e-12 for x in rr),
           'tie':sum(abs(x['delta_pp'])<=1e-12 for x in rr),
           'negative':sum(x['delta_pp']< -1e-12 for x in rr)}
    vals=[]
    for omit in rr:
        kept=[x for x in rr if x is not omit]
        vals.append({'omitted_task':omit['task'],'macro_gain_pp':sum(x['delta_pp'] for x in kept)/len(kept)})
    audit[m]={'tasks':len(rr),'macro_gain_pp':macro,'signs':signs,
              'loo_min_pp':min(x['macro_gain_pp'] for x in vals),
              'loo_max_pp':max(x['macro_gain_pp'] for x in vals)}
    loo.extend({'model':m,**x} for x in vals)
with open(OUT/'valid200_leave_one_task_out.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=loo[0].keys()); w.writeheader(); w.writerows(loo)

# raw model separation audit
raw_audit={}
for m in ['g','q']:
    raw=[json.loads(x)['raw'] for x in open(V/f'{m}200.out')]
    prompts=[json.loads(x)['prompt_sha'] for x in open(V/f'{m}200.out')]
    raw_audit[m]={'rows':len(raw),'prompt_sha_unique':len(set(prompts)), 'raw_unique':len(set(raw))}
raw_g=[json.loads(x)['raw'] for x in open(V/'g200.out')]
raw_q=[json.loads(x)['raw'] for x in open(V/'q200.out')]
raw_audit['cross_model']={'same_prompt_sha':sum(json.loads(g)['prompt_sha']==json.loads(q)['prompt_sha'] for g,q in zip(open(V/'g200.out'),open(V/'q200.out'))),
                         'same_raw':sum(a==b for a,b in zip(raw_g,raw_q))}

# ---------- information granularity x budget ----------
# Use 146-state first-stage paired ledger. We compare nested, explicitly offline partitions.
ledger=list(csv.DictReader(open(E/'binary_sufficiency_146'/'ledger_146.csv')))
models=sorted(set(r['model'] for r in ledger))

def fnum(x, default=0.0):
    try: return float(x)
    except: return default

def partition_key(row, level):
    v=row['verifier']
    if level=='binary': return ('V='+v,)
    if level=='ecosystem+binary': return (row['ecosystem'],'V='+v)
    if level=='task+binary': return (row['task'],'V='+v)
    raise ValueError(level)

def partition_frontier(rows, level):
    n=len(rows)
    base=sum(int(float(r['y_stop'])) for r in rows)
    gains=[fnum(r['delta_success']) for r in rows]
    # group mean gains and sizes. Policy can allocate fractional budget within a group.
    groups=defaultdict(list)
    for r,g in zip(rows,gains): groups[partition_key(r,level)].append(g)
    cells=[]
    for key,gs in groups.items():
        mu=sum(gs)/len(gs)
        if mu>0:
            cells.append({'key':'|'.join(key),'n':len(gs),'mu':mu})
    # state oracle uses per-state positive gains, while partition oracle uses group means.
    maxK=n
    rates=[]
    for K in range(maxK+1):
        remaining=float(K); gain=0.0; calls=0.0
        for c in sorted(cells,key=lambda z:z['mu'],reverse=True):
            take=min(c['n'],remaining)
            gain += take*c['mu']; calls += take; remaining -= take
            if remaining<=1e-12: break
        rates.append({'K':K,'budget_fraction':K/n,'success':(base+gain)/n,
                      'gain_over_stop':gain/n,'calls':calls})
    return rates, cells

def state_oracle(rows):
    n=len(rows); base=sum(int(float(r['y_stop'])) for r in rows)
    gains=sorted([max(0.0,fnum(r['delta_success'])) for r in rows], reverse=True)
    out=[]
    for K in range(n+1):
        gain=sum(gains[:K])
        out.append({'K':K,'budget_fraction':K/n,'success':(base+gain)/n,'gain_over_stop':gain/n,'calls':min(K,sum(g>0 for g in gains))})
    return out

frontier_rows=[]; gran_summary=[]
for m in models:
    rr=[r for r in ledger if r['model']==m]
    curves={}
    for level in ['binary','ecosystem+binary','task+binary']:
        curves[level], cells=partition_frontier(rr,level)
        for x in curves[level]: frontier_rows.append({'model':m,'granularity':level,**x})
    curves['state-oracle']=state_oracle(rr)
    for x in curves['state-oracle']: frontier_rows.append({'model':m,'granularity':'state-oracle',**x})
    for K in [0,10,20,26,28,40,60,79,100,146]:
        entry={'model':m,'K':K}
        for level,curve in curves.items():
            entry[level+'_success']=curve[K]['success']
        gran_summary.append(entry)
with open(OUT/'information_granularity_budget_frontier.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=frontier_rows[0].keys()); w.writeheader(); w.writerows(frontier_rows)
with open(OUT/'information_granularity_budget_summary.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=gran_summary[0].keys()); w.writeheader(); w.writerows(gran_summary)

# maximum gaps relative to binary
frontier_summary={}
for m in models:
    rr=[x for x in frontier_rows if x['model']==m]
    by={g:[x for x in rr if x['granularity']==g] for g in ['binary','ecosystem+binary','task+binary','state-oracle']}
    b={x['K']:x['success'] for x in by['binary']}
    frontier_summary[m]={}
    for g in ['ecosystem+binary','task+binary','state-oracle']:
        gaps=[(x['K'],x['success']-b[x['K']]) for x in by[g]]
        k,gap=max(gaps,key=lambda z:z[1])
        frontier_summary[m][g]={'max_gap_pp':100*gap,'argmax_K':k,
                                'gap_at_79_pp':100*dict(gaps).get(79,0.0),
                                'gap_at_41_pp':100*dict(gaps).get(41,0.0)}

out={'valid200':{'model_raw_audit':raw_audit,'task_audit':audit},
     'granularity_budget':frontier_summary}
json.dump(out,open(OUT/'p0_upgrade_summary.json','w'),indent=2)

# Plot joint frontier. Use deterministic styling for paper figure.
plt.rcParams.update({'font.size':9,'axes.titlesize':10,'axes.labelsize':9,'legend.fontsize':8})
fig,axs=plt.subplots(1,2,figsize=(7.2,3.0),sharey=True)
colors={'binary':'#1f77b4','ecosystem+binary':'#ff7f0e','task+binary':'#2ca02c','state-oracle':'#111111'}
labels={'binary':'1-bit verifier','ecosystem+binary':'ecosystem + bit','task+binary':'task ID + bit','state-oracle':'state hindsight'}
for ax,m in zip(axs,models):
    for g in ['binary','ecosystem+binary','task+binary','state-oracle']:
        xs=[x['budget_fraction'] for x in frontier_rows if x['model']==m and x['granularity']==g]
        ys=[100*x['success'] for x in frontier_rows if x['model']==m and x['granularity']==g]
        ax.plot(xs,ys,label=labels[g],color=colors[g],lw=2 if g=='binary' else 1.5,ls='-' if g in ['binary','task+binary'] else '--')
    ax.set_title('Gemma 4' if m=='g' else 'Qwen3.8')
    ax.set_xlabel('Intervention budget / state count')
    ax.grid(alpha=.2)
    ax.set_xlim(0,1); ax.set_ylim(35,60)
    ax.set_yticks([35,40,45,50,55,60])
    for k, label in [(41, 'K=41'), (79, 'K=79')]:
        x = k / 146
        ax.axvline(x, color='#777777', lw=.8, ls=':', zorder=0)
        ax.text(x, 59.4, label, ha='center', va='top', fontsize=7, color='#555555')
axs[0].set_ylabel('Expected hidden success (%)')
handles, labels = axs[0].get_legend_handles_labels()
fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 1.015), ncol=4, frameon=False)
fig.tight_layout(pad=.8, rect=[0,0,1,0.93])
fig.savefig(ROOT/'figures'/'information_granularity_budget_v2.pdf',bbox_inches='tight')
fig.savefig(ROOT/'figures'/'information_granularity_budget_v2.png',dpi=300,bbox_inches='tight')
print(json.dumps(out,indent=2))
