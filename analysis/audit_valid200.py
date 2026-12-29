import json, csv, hashlib
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'evidence'/'valid200'
res=json.load(open(E/'V25_VALID200_RESULTS.json'))
states=json.load(open(E/'states_valid200.json'))
# output files copied from remote into audit bundle are optional
rows=[]
for m,rs in res.items():
    for r in rs:
        rows.append({'model':m,**r})
# verify unique keys, model-specific outcome differences
assert all(len({r['key'] for r in rs})==len(rs)==200 for rs in res.values())
# task summaries
summary=[]
for m,rs in res.items():
    by=defaultdict(list)
    for r in rs: by[r['task']].append(r)
    for task,rr in sorted(by.items()):
        summary.append({'model':m,'task':task,'n':len(rr),'stop':sum(r['base'] for r in rr),'fixed':sum(r['fixed'] for r in rr),'vgbc':sum(r['gated'] for r in rr),'calls_vgbc':sum(r['intervened'] for r in rr),'rescues':sum((not r['base']) and r['gated'] for r in rr),'breaks':sum(r['base'] and not r['gated'] for r in rr)})
with open(E/'per_task_summary.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=summary[0].keys());w.writeheader();w.writerows(summary)
# audit metadata
out={}
for m,rs in res.items():
    out[m]={'n':len(rs),'stop':sum(r['base'] for r in rs),'fixed':sum(r['fixed'] for r in rs),'vgbc':sum(r['gated'] for r in rs),'calls_vgbc':sum(r['intervened'] for r in rs),'rescues':sum((not r['base']) and r['gated'] for r in rs),'breaks':sum(r['base'] and not r['gated'] for r in rs),'fixed_calls':len(rs),'call_saving':1-sum(r['intervened'] for r in rs)/len(rs)}
# provenance/consistency
out['audit']={'states':200,'tasks':len(set(z['i'] for z in states)),'task_ids':sorted(set(z['i'] for z in states)), 'same_raw_outputs':None, 'same_outcome_rows':sum(a==b for a,b in zip(res['g'],res['q']))}
# compare output raw if available in sibling remote not copied
json.dump(out,open(E/'audit_summary.json','w'),indent=2)
print(json.dumps(out,indent=2))
