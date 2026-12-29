from pathlib import Path
import csv, hashlib, json
root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'data/swebench_verified_tasks.csv').open()))
excluded={
    # All issue IDs used in prior paper experiments, including the 25-task
    # expansion manifest and the valid200/confirmatory additions.
    'astropy__astropy-13236','django__django-10880','django__django-10914','django__django-10973','django__django-12419',
    'matplotlib__matplotlib-13989','matplotlib__matplotlib-14623','matplotlib__matplotlib-20826',
    'mwaskom__seaborn-3069','pallets__flask-5014',
    'psf__requests-1142','psf__requests-1724','psf__requests-1766','psf__requests-1921','psf__requests-2317','psf__requests-2931','psf__requests-5414',
    'pydata__xarray-2905','pydata__xarray-3151','pydata__xarray-3305',
    'pylint-dev__pylint-4970','pylint-dev__pylint-6386',
    'scikit-learn__scikit-learn-10297','scikit-learn__scikit-learn-10844','scikit-learn__scikit-learn-10908','scikit-learn__scikit-learn-12585',
    'sphinx-doc__sphinx-10323','sphinx-doc__sphinx-10449',
    'sympy__sympy-11618','sympy__sympy-12096','sympy__sympy-12419','sympy__sympy-12481','sympy__sympy-12489'
}
# deterministic, outcome-independent ordering
eligible=[r for r in rows if r['instance_id'] not in excluded]
byrepo={}
for r in eligible:
    byrepo.setdefault(r['repo'],[]).append(r)
for repo,rs in byrepo.items():
    rs.sort(key=lambda r: hashlib.sha256((r['instance_id']+'|v28-manifest-1').encode()).hexdigest())
# round-robin across repositories to avoid concentrating the cohort
ordered=[]
while any(byrepo.values()):
    for repo in sorted(byrepo):
        if byrepo[repo]: ordered.append(byrepo[repo].pop(0))
# pilot 15 then formal 200, both fixed before outcomes
pilot=ordered[:15]
formal=ordered[15:]
allrows=[]
for phase, cohort in [('pilot',pilot),('confirmatory',formal)]:
    for rank,r in enumerate(cohort,1):
        allrows.append({
            'phase':phase,'rank':rank,'instance_id':r['instance_id'],'repo':r['repo'],
            'base_commit':r['base_commit'],'problem_statement_sha256':hashlib.sha256(r['problem_statement'].encode()).hexdigest(),
            'protocol_version':'V28-1.0','excluded_prior':False,'selection_rule':'deterministic repo-round-robin SHA256 order',
            'status':'manifested','failure_category':''})
with (root/'independent_task_manifest.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=allrows[0].keys()); w.writeheader(); w.writerows(allrows)
(root/'data/eligible_tasks.csv').write_text('instance_id,repo,base_commit\n'+'\n'.join(f"{r['instance_id']},{r['repo']},{r['base_commit']}" for r in ordered)+'\n')
summary={'dataset':'princeton-nlp/SWE-bench_Verified','total_tasks':len(rows),'excluded_count':sum(r['instance_id'] in excluded for r in rows),'eligible_count':len(eligible),'pilot_count':len(pilot),'confirmatory_count':len(formal), 'primary_analysis_count':min(200,len(formal)), 'extended_analysis_count':max(0,len(formal)-200),'excluded_ids_present':sorted(r['instance_id'] for r in rows if r['instance_id'] in excluded),'excluded_ids_missing':sorted(excluded-set(r['instance_id'] for r in rows)),'repositories':sorted(set(r['repo'] for r in formal))}
(root/'manifest_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
