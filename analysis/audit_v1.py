import json, glob, statistics, random, csv
from collections import defaultdict
ROOT='long_horizon_control_pilot/forks'
rows=[]
for f in glob.glob(ROOT+'/v1/*scores.json'):
    for r in json.load(open(f)):
        r['model']=r['model']; r['task']=r.get('task',r['key'].split('_')[0]); r['repo']='sympy' if r['task'] in {'12096','12419','13372','13031'} else ('flask' if r['task']=='5014' else 'requests')
        r['stop']=bool(r['base_hidden']); r['fixed']=bool(r['first_hidden_pass'])
        r['gated']=bool(r['base_hidden'] if r['p0_pass'] else (r['first_hidden_pass'] if r['first_probe_pass'] else r['final_hidden_pass']))
        r['first_call']=not r['p0_pass']; r['second_call']=r['first_call'] and not r['first_probe_pass']
        rows.append(r)
# include 1766 aggregate as pseudo rows for repo-level rates only
ext=json.load(open(ROOT+'/evidence/independent_1766_summary.json'))
agg=[]
for model, vals in ext['models'].items():
    m='g' if model.startswith('gemma') else 'q'
    agg.append({'model':m,'task':'1766','repo':'requests','n':ext['checkpoints'],'stop':vals['stop'],'fixed':vals['fixed_replan'],'gated':vals['gated_escalation'],'fixed_breaks':vals['fixed_breaks'],'gated_breaks':vals['gated_breaks'],'gated_rescues':vals['gated_rescues'],'fixed_calls':vals['fixed_model_calls'],'gated_calls':vals['gated_model_calls'],'gated_diagnostics':vals['gated_diagnostics'],'fixed_cost_units':vals['fixed_cost_units'],'gated_cost_units':vals['gated_cost_units']})
# print task audit
for m in 'gq':
    print('\nMODEL',m)
    for t in sorted({r['task'] for r in rows if r['model']==m}):
        q=[r for r in rows if r['model']==m and r['task']==t]
        print(t, 'n=',len(q), 'stop/fixed/gated=',sum(r['stop'] for r in q),sum(r['fixed'] for r in q),sum(r['gated'] for r in q), 'fixed_breaks=',sum(r['stop'] and not r['fixed'] for r in q), 'gated_breaks=',sum(r['stop'] and not r['gated'] for r in q), 'gated_rescues=',sum(r['gated'] and not r['stop'] for r in q), 'calls=',sum(r['first_call'] for r in q),sum(r['second_call'] for r in q))
# repo aggregate with 1766
for m in 'gq':
    print('\nREPOS',m)
    for repo in ['requests','flask','sympy']:
        q=[r for r in rows if r['model']==m and r['repo']==repo]
        if repo=='requests':
            a=next(x for x in agg if x['model']==m)
            vals={k:a[k] for k in ['stop','fixed','gated']}; n=a['n']
        else:
            n=len(q); vals={k:sum(r[k] for r in q) for k in ['stop','fixed','gated']}
        print(repo,n, {k:round(v/n,4) for k,v in vals.items()}, 'diff gate-stop',round((vals['gated']-vals['stop'])/n,4), 'gate-fixed',round((vals['gated']-vals['fixed'])/n,4))
# all-task means including 1766 as task rate
for m in 'gq':
    task_rows=[]
    for t in sorted({r['task'] for r in rows if r['model']==m}):
        q=[r for r in rows if r['model']==m and r['task']==t]; task_rows.append({k:sum(r[k] for r in q)/len(q) for k in ['stop','fixed','gated']})
    a=next(x for x in agg if x['model']==m); task_rows.append({k:a[k]/a['n'] for k in ['stop','fixed','gated']})
    print('task_mean',m,{k:round(statistics.mean(x[k] for x in task_rows),6) for k in ['stop','fixed','gated']})
# paired comparisons among v1 rows
for m in 'gq':
    q=[r for r in rows if r['model']==m]
    print('paired_v1',m,'n',len(q),'gated>=stop',sum(r['gated']>=r['stop'] for r in q),'gate breaks',sum(r['stop'] and not r['gated'] for r in q),'gate rescues',sum(r['gated'] and not r['stop'] for r in q),'gate-fixed wins',sum(r['gated'] and not r['fixed'] for r in q),'fixed-gate wins',sum(r['fixed'] and not r['gated'] for r in q))
# consistency checks
checks={
 'v1_rows':len(rows),
 'unique_keys_per_model':all(len({r['key'] for r in rows if r['model']==m})==sum(r['model']==m for r in rows) for m in 'gq'),
 'gated_policy_never_breaks_v1':all(not(r['stop'] and not r['gated']) for r in rows),
 'fixed_policy_can_break_v1':sum(r['stop'] and not r['fixed'] for r in rows),
 '5014_gated_equals_fixed':all(r['gated']==r['fixed'] for r in rows if r['task']=='5014'),
}
print('CHECKS',json.dumps(checks,indent=2))
