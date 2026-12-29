from pathlib import Path
import csv, subprocess, shutil, time, json
root=Path(__file__).resolve().parents[1]
rows=[r for r in csv.DictReader((root/'independent_task_manifest.csv').open()) if r['phase']=='pilot']
cache=root/'local_repo_cache'; work=root/'local_pilot_work'; cache.mkdir(exist_ok=True); work.mkdir(exist_ok=True)
res=[]
for r in rows:
    iid,repo,commit=r['instance_id'],r['repo'],r['base_commit']; cdir=cache/repo.replace('/','__'); w=work/iid; rec=dict(r)
    t=time.time()
    try:
      if not cdir.exists():
        p=subprocess.run(['git','clone','--filter=blob:none','--no-checkout','https://github.com/'+repo+'.git',str(cdir)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=600)
        rec['clone_log']=p.stdout[-2000:]
        if p.returncode: raise RuntimeError('clone')
      p=subprocess.run(['git','fetch','--quiet','origin',commit],cwd=cdir,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=600)
      rec['fetch_log']=p.stdout[-1000:]
      if p.returncode: raise RuntimeError('fetch')
      if w.exists(): shutil.rmtree(w)
      p=subprocess.run(['git','worktree','add','--detach',str(w),commit],cwd=cdir,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=600)
      rec['worktree_log']=p.stdout[-1000:]
      if p.returncode: raise RuntimeError('worktree')
      rec['status']='ready'
    except Exception as e: rec['status']='failure'; rec['error']=repr(e)
    rec['seconds']=time.time()-t; res.append(rec); print(iid,rec['status'],round(rec['seconds'],1),flush=True)
(root/'logs/local_pilot_fetch.json').write_text(json.dumps(res,indent=2)+'\n')
