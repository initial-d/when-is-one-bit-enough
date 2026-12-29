from pathlib import Path
import csv, json, re, subprocess, hashlib
root=Path(__file__).resolve().parents[1]
work=root/'local_pilot_work'
out=root/'data'/'pilot_prompts.json'
rows=[r for r in csv.DictReader((root/'independent_task_manifest.csv').open()) if r['phase']=='pilot']
tasks={r['instance_id']:r for r in csv.DictReader((root/'data/swebench_verified_tasks.csv').open())}
stopwords={'the','and','for','with','from','this','that','does','when','does','not','into','using','should','would','could','have','has','are','was','were','model','issue','error','fix','bug','incorrect','correct','add','use','return','value','values','file','function','class','make','only','all','after','before','than','then','also','where','which','will','without','while','there','their','its','cannot','can','need','must','more','less','true','false'}
def tokens(text):
    return [t for t in re.findall(r'[A-Za-z_][A-Za-z0-9_]{3,}',text.lower()) if t not in stopwords]
def files_for(repo, issue):
    ts=tokens(issue)[:30]
    hits=[]
    for p in repo.rglob('*.py'):
      if any(x in {z.lower() for z in p.name.split('_')} or x in p.name.lower() for x in ts):
        hits.append(p)
    # add likely package files, bounded
    if not hits:
      hits=list(repo.rglob('*.py'))[:20]
    return hits[:12]
def excerpt(p, ts, limit=7000):
    try:s=p.read_text(errors='ignore')
    except:return ''
    lines=s.splitlines()
    idx=[i for i,l in enumerate(lines) if any(t in l.lower() for t in ts)]
    keep=set()
    for i in idx[:30]: keep.update(range(max(0,i-3),min(len(lines),i+8)))
    if not keep: keep.update(range(min(len(lines),120)))
    out=[]
    for i in sorted(keep): out.append(f'{i+1:5d}: {lines[i]}')
    return '\n'.join(out)[:limit]
prompts=[]
for mr in rows:
 iid=mr['instance_id']; r=tasks[iid]; repo=work/iid
 issue=r['problem_statement']; ts=tokens(issue)
 fs=files_for(repo,issue)
 snippets=[]
 for p in fs:
  snippets.append(f'--- {p.relative_to(repo)} ---\n'+excerpt(p,ts))
 prompt=f'''You are producing the initial candidate patch for a frozen SWE-bench Verified coding-agent experiment.\nRepository: {r["repo"]}\nBase commit: {r["base_commit"]}\nIssue statement:\n{issue}\n\nThe following source excerpts were retrieved from the base repository using only issue-text lexical search. They are context, not hidden tests or a reference patch.\n{chr(10).join(snippets)}\n\nReturn only one unified diff in a ```diff``` block. Do not mention or use a gold patch, hidden tests, or the test_patch. Make the smallest robust change that addresses the issue. Do not modify tests unless the issue explicitly asks for tests.''' 
 prompts.append({'instance_id':iid,'repo':r['repo'],'base_commit':r['base_commit'],'prompt':prompt,'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),'source_files':[str(p.relative_to(repo)) for p in fs]})
out.write_text(json.dumps(prompts,indent=2)+'\n'); print('wrote',out,len(prompts))
