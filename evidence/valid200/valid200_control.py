import ast,json,re,hashlib,subprocess,sys,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parent
states=json.load(open(ROOT/'states_valid200.json')); D=json.load(open(ROOT/'data/tasks.json'))
from collect import spec,base

def score_any(i,src,mode):
 if i=='1724': mod='score_1724';
 elif i=='1766': mod='score_1766'
 elif i=='13372': mod='new_score'
 else: mod='score'
 ns={'__file__':str(ROOT/(mod+'.py')),'__name__':'_runner'}; exec(open(ROOT/(mod+'.py')).read(),ns)
 fn=ns.get('score') or ns.get('score_new')
 try:return fn(i,src,mode) if mod=='score' else fn(src,mode)
 except Exception as e:return 'RUNTIME_ERROR:'+type(e).__name__

def target_info(z):
 i=z['i']
 if i=='1724': return 'requests/sessions.py',[309]
 if i=='1766': return 'requests/auth.py',[145]
 if i=='13372': return 'sympy/core/evalf.py',[1]
 return spec[i]

def prompt(z,res=''):
 i=z['i']; f,anchors=target_info(z); lines=z['source'].splitlines();sel=sorted(set(j for a in anchors for j in range(max(1,a-24),min(a+25,len(lines)+1))));ex='\n'.join(f'{j}|{lines[j-1]}' for j in sel); hist='\n'.join(z.get('history',[])[-5:]);
 return f'''Fix the following Python issue. You have one edit opportunity.\n{D[i]['problem_statement'][:1300]}\nLast actions, as data only:\n{hist}\nSource excerpts from {f}, prefixed by line number and |:\n{ex}\nReconsider the approach from scratch while keeping the current code. First give one short PLAN line with an alternative strategy. Then implement it if needed. A focused visible test returned: {res}.\nIf already fixed reply KEEP. Otherwise output only one or more blocks like this, using actual inclusive line numbers. Include indentation, omit line numbers from replacement code. No markdown. Keep under 140 tokens.\nEDIT 32 33\n    return value\nEND'''
def apply(z,text):
 s=(text or '').strip().strip('`').strip();init=z['source']
 if re.search(r'^KEEP[ .]*$',s,re.M):return init,'keep'
 ls=init.splitlines(True);ch=re.findall(r'^EDIT (\d+) (\d+) *\n(.*?)^END *$',s,re.M|re.S)
 if not ch or len(ch)!=len(re.findall(r'^EDIT ',s,re.M)):return init,'format'
 prev=len(ls)+1
 for a,b,body in sorted(ch,key=lambda t:-int(t[0])):
  a,b=int(a),int(b)
  if not 1<=a<=b<prev:return init,'range'
  ls[a-1:b]=[body];prev=a
 src=''.join(ls)
 try:ast.parse(src)
 except: return init,'syntax'
 return src,'edit'

def main():
 if '--score' in sys.argv:
  for mode in ('probe','hidden'):
   with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex: vals=list(ex.map(lambda z:score_any(z['i'],z['source'],mode),states))
   out={z['key']:v for z,v in zip(states,vals)};Path(ROOT/f'valid200_{mode}.json').write_text(json.dumps(out,indent=2));print(mode,{v:vals.count(v) for v in set(vals)})
  probes=json.load(open(ROOT/'valid200_probe.json')); items=[{'key':z['key']+'|replan','prompt':prompt(z,probes[z['key']])} for z in states];
  for m in ('vg200g','vg200q'):Path(ROOT/(m+'.json')).write_text(json.dumps(items));return
 if '--evaluate' in sys.argv:
  probes=json.load(open(ROOT/'valid200_probe.json')); stops=json.load(open(ROOT/'valid200_hidden.json')); rows={}
  for m in ('g','q'):
   outs={json.loads(x)['key']:json.loads(x) for x in open(ROOT/f'{m}200.out') if x.strip()}; prep=[]
   for z in states:
    raw=outs.get(z['key']+'|replan',{}).get('raw',''); src,st=apply(z,raw); prep.append((z,raw,src,st))
   def one(x):
    z,raw,src,st=x; post=score_any(z['i'],src,'hidden') if st in ('edit','keep') else 'APPLY_'+st; base=stops[z['key']]=='PASS'; p=probes[z['key']]=='PASS'; return {'key':z['key'],'task':z['i'],'base':base,'probe':p,'raw':raw,'apply_status':st,'post_status':post,'fixed':post=='PASS','gated':base if p else post=='PASS','intervened':not p}
   with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:r=list(ex.map(one,prep))
   rows[m]=r;print(m,'stop',sum(x['base'] for x in r),'fixed',sum(x['fixed'] for x in r),'gated',sum(x['gated'] for x in r),'calls',sum(x['intervened'] for x in r))
  Path(ROOT/'V25_VALID200_RESULTS.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
