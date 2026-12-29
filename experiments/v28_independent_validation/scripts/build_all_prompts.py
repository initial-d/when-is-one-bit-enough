from pathlib import Path
import csv, json, re, hashlib, os
root=Path(__file__).resolve().parents[1]
work=root/'local_workspaces'; out=root/'data'/'confirmatory_prompts.json'
rows=[r for r in csv.DictReader((root/'independent_task_manifest.csv').open()) if r['phase']=='confirmatory']
tasks={r['instance_id']:r for r in csv.DictReader((root/'data/swebench_verified_tasks.csv').open())}
stopwords={'the','and','for','with','from','this','that','does','when','does','not','into','using','should','would','could','have','has','are','was','were','model','issue','error','fix','bug','incorrect','correct','add','use','return','value','values','file','function','class','make','only','all','after','before','than','then','also','where','which','will','without','while','there','their','its','cannot','can','need','must','more','less','true','false'}
def tokens(text): return [t for t in re.findall(r'[A-Za-z_][A-Za-z0-9_]{3,}',text.lower()) if t not in stopwords]
def files_for(repo, issue):
    ts=tokens(issue)[:30]; hits=[]
    py=list(repo.rglob('*.py'))
    for p in py:
      name=p.name.lower()
      if any(x in name or x in {z.lower() for z in p.name.split('_')} for x in ts): hits.append(p)
    if not hits: hits=py[:20]
    return hits[:12]
def excerpt(p, ts, limit=7000):
    try:s=p.read_text(errors='ignore')
    except:return ''
    lines=s.splitlines(); idx=[i for i,l in enumerate(lines) if any(t in l.lower() for t in ts)]; keep=set()
    for i in idx[:30]: keep.update(range(max(0,i-3),min(len(lines),i+8)))
    if not keep: keep.update(range(min(len(lines),120)))
    return '\n'.join(f'{i+1:5d}: {lines[i]}' for i in sorted(keep))[:limit]
prompts=[]; missing=[]
for mr in rows:
 iid=mr['instance_id']; r=tasks[iid]; repo=work/iid
 if not repo.exists(): missing.append(iid); continue
 issue=r['problem_statement']; ts=tokens(issue); fs=files_for(repo,issue)
 snippets=[f'--- {p.relative_to(repo)} ---\n'+excerpt(p,ts) for p in fs]
 prompt=f'''You are producing the initial candidate patch for a frozen SWE-bench Verified coding-agent experiment.\nRepository: {r["repo"]}\nBase commit: {r["base_commit"]}\nIssue statement:\n{issue}\n\nThe following source excerpts were retrieved from the base repository using only issue-text lexical search. They are context, not hidden tests or a reference patch.\n{chr(10).join(snippets)}\n\nReturn only one unified diff in a ```diff``` block. Do not mention or use a gold patch, hidden tests, or the test_patch. Make the smallest robust change that addresses the issue. Do not modify tests unless the issue explicitly asks for tests.'''
 prompts.append({'instance_id':iid,'repo':r['repo'],'base_commit':r['base_commit'],'prompt':prompt,'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),'source_files':[str(p.relative_to(repo)) for p in fs]})
out.write_text(json.dumps(prompts,indent=2)+'\n'); print('wrote',out,len(prompts),'missing',len(missing));
if missing: (root/'logs'/'missing_workspaces.txt').write_text('\n'.join(missing)+'\n')
