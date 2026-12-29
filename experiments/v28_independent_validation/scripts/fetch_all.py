from pathlib import Path
import csv, subprocess, shutil, time, json, os
root=Path(__file__).resolve().parents[1]
rows=[r for r in csv.DictReader((root/'independent_task_manifest.csv').open()) if r['phase']=='confirmatory']
cache=root/'local_repo_cache'; work=root/'local_workspaces'; cache.mkdir(exist_ok=True); work.mkdir(exist_ok=True)
# group by repo to minimize clones/fetches
by={}
for r in rows: by.setdefault(r['repo'],[]).append(r)
summary=[]
for repo, rs in sorted(by.items()):
    cdir=cache/repo.replace('/','__')
    rec={'repo':repo,'n':len(rs),'cache':str(cdir)}; t=time.time()
    try:
      if not cdir.exists():
        p=subprocess.run(['git','clone','--filter=blob:none','--no-checkout','https://github.com/'+repo+'.git',str(cdir)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=900)
        rec['clone_tail']=p.stdout[-2000:]
        if p.returncode: raise RuntimeError('clone failed')
      commits=sorted(set(r['base_commit'] for r in rs))
      for commit in commits:
        p=subprocess.run(['git','fetch','--quiet','origin',commit],cwd=cdir,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=900)
        if p.returncode: raise RuntimeError('fetch failed '+commit+' '+p.stdout[-500:])
      for r in rs:
        w=work/r['instance_id']
        if w.exists(): shutil.rmtree(w)
        p=subprocess.run(['git','worktree','add','--detach',str(w),r['base_commit']],cwd=cdir,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=900)
        if p.returncode: raise RuntimeError('worktree failed '+r['instance_id']+' '+p.stdout[-500:])
      rec['status']='ready'; rec['seconds']=round(time.time()-t,1)
    except Exception as e:
      rec['status']='failure'; rec['error']=repr(e); rec['seconds']=round(time.time()-t,1)
    summary.append(rec); print(json.dumps(rec),flush=True)
(root/'logs').mkdir(exist_ok=True)
(root/'logs'/'fetch_all.json').write_text(json.dumps(summary,indent=2)+'\n')
print('repos',len(summary),'ready',sum(x['status']=='ready' for x in summary),'failed',sum(x['status']!='ready' for x in summary))
