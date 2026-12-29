import os,json,time,sys
from pathlib import Path
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
queue=Path(sys.argv[1]); out=Path(sys.argv[2]); model_path=os.environ['CHECKPOINT']; gpu=int(os.environ.get('GPU','0')); seed=int(os.environ.get('SEED','20261225')); max_new=int(os.environ.get('MAX_NEW_TOKENS','4096'))
items=json.load(open(queue)); torch.manual_seed(seed)
print('loading',model_path,'gpu',gpu,'items',len(items),flush=True)
tok=AutoTokenizer.from_pretrained(model_path,local_files_only=True,padding_side='left')
model=AutoModelForCausalLM.from_pretrained(model_path,local_files_only=True,dtype=torch.bfloat16,device_map={'':gpu},attn_implementation='sdpa').eval()
print('loaded',flush=True)
def extract(prompt):
    try:return tok.apply_chat_template([{'role':'user','content':prompt}],tokenize=False,add_generation_prompt=True,enable_thinking=False)
    except TypeError:return tok.apply_chat_template([{'role':'user','content':prompt}],tokenize=False,add_generation_prompt=True)
for idx,item in enumerate(items):
    enc=tok(extract(item['prompt']),return_tensors='pt').to(f'cuda:{gpu}')
    t=time.time()
    with torch.inference_mode():
      y=model.generate(**enc,max_new_tokens=max_new,do_sample=False,pad_token_id=tok.pad_token_id,use_cache=False)
    raw=tok.decode(y[0,enc.input_ids.shape[1]:],skip_special_tokens=True)
    rec={k:item.get(k) for k in ['instance_id','model','action','stage','prompt_sha256','cache_key']}
    rec.update({'seed':seed,'max_new_tokens':max_new,'input_tokens':int(enc.input_ids.shape[1]),'output_tokens':int(y.shape[1]-enc.input_ids.shape[1]),'seconds':time.time()-t,'raw':raw})
    with out.open('a') as f: f.write(json.dumps(rec)+'\n')
    torch.cuda.empty_cache()
    print(idx+1,len(items),rec.get('instance_id'),rec.get('action'),rec['output_tokens'],round(rec['seconds'],1),flush=True)
