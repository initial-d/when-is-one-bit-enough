import json, glob, os
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path('long_horizon_control_pilot/forks')
rows=[]
for f in glob.glob(str(ROOT/'v1/*scores.json')):
    for r in json.load(open(f)):
        r['task']=r.get('task',r['key'].split('_')[0])
        r['stop']=int(r['base_hidden']); r['fixed']=int(r['first_hidden_pass'])
        r['gated']=int(r['base_hidden'] if r['p0_pass'] else (r['first_hidden_pass'] if r['first_probe_pass'] else r['final_hidden_pass']))
        rows.append(r)
ext=json.load(open(ROOT/'evidence/independent_1766_summary.json'))
for m, vals in [('g',ext['models']['gemma4_31b_it']),('q',ext['models']['qwen3_8_27b'])]:
    rows.append({'model':m,'task':'1766','n':15,'stop':vals['stop'],'fixed':vals['fixed_replan'],'gated':vals['gated_escalation']})
# task chart
labels=['1766','12096','12419','13372','13031','5014']
models=[('g','Gemma 4 31B IT','#3b82f6'),('q','Qwen3.8-27B','#ef4444')]
fig,axs=plt.subplots(1,2,figsize=(13,5.2),constrained_layout=True)
for ax,(m,name,color) in zip(axs,models):
    vals=[]
    for t in labels:
        q=[r for r in rows if r.get('model')==m and r.get('task')==t]
        if t=='1766':
            a=q[0]; n=a['n']; v=[a[p]/n for p in ['stop','fixed','gated']]
        else:
            n=len(q); v=[sum(r[p] for r in q)/n for p in ['stop','fixed','gated']]
        vals.append(v)
    vals=np.array(vals)
    x=np.arange(len(labels)); w=.25
    for j,p in enumerate(['stop','fixed','gated']):
        ax.bar(x+(j-1)*w, vals[:,j], w, label={'stop':'Stop','fixed':'Fixed replan','gated':'Gated v1'}[p], color=['#94a3b8','#f59e0b','#10b981'][j])
    ax.set_xticks(x,labels); ax.set_ylim(0,1.05); ax.set_ylabel('Hidden success rate'); ax.set_title(name); ax.grid(axis='y',alpha=.25)
    for i in range(len(labels)):
        ax.text(i+(2-1)*w,vals[i,2]+.03,f'{vals[i,2]:.2f}',ha='center',fontsize=8)
    ax.legend(frameon=False,fontsize=8,loc='lower left')
fig.suptitle('Frozen v1 task-level replay',fontsize=14,fontweight='bold')
fig.savefig(ROOT/'figures/v1_task_rates.png',dpi=220)
plt.close(fig)
# 1766 cost frontier
fig,ax=plt.subplots(figsize=(7.2,5.2),constrained_layout=True)
for name,x,y,c,marker in [('Gemma fixed',26.687,10/15,'#f59e0b','o'),('Gemma gated',10.241,14/15,'#10b981','o'),('Qwen fixed',24.315,6/15,'#f97316','s'),('Qwen gated',8.443,14/15,'#059669','s')]:
    ax.scatter(x,y,s=90,c=c,marker=marker,label=name,edgecolor='white',linewidth=.8)
ax.set_xlabel('Cost units, 1766 replay'); ax.set_ylabel('Hidden success rate'); ax.set_xlim(0,30); ax.set_ylim(.3,1.02); ax.grid(alpha=.25); ax.legend(frameon=False)
ax.set_title('Cost–success frontier on requests-1766')
fig.savefig(ROOT/'figures/1766_cost_frontier.png',dpi=220)
plt.close(fig)
print('wrote figures')
