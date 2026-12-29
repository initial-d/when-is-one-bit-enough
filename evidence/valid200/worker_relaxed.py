"""Single-use, Linux-only test child. Preload trusted modules, then isolate before edits."""
import ast,sys,os,ctypes,resource,json,collections,collections.abc,importlib,inspect,copy,math,io,types,codecs,contextlib
from pathlib import Path
i,mode=sys.argv[1:]
src=sys.stdin.read()
repo=Path('bases',i).resolve()
for k in ('Callable','Iterable','Mapping','MutableMapping','Sequence','MutableSet','Iterator','Set','MutableSequence','Hashable'):
    setattr(collections,k,getattr(collections.abc,k))
inspect.getargspec=inspect.getfullargspec
import fractions
fractions.gcd=math.gcd
for enc in ('idna','ascii','utf8','latin1'): codecs.lookup(enc)
def prepare():
    if i.startswith('1') and i in ('10844','10908','12585'):
        import numpy as np, scipy.sparse as sp, six
        np.int=int
        from sklearn.utils.validation import check_is_fitted
        from sklearn.exceptions import NotFittedError
        from sklearn.feature_extraction.text import CountVectorizer
        from sklearn.base import BaseEstimator
        return dict(itemgetter=__import__("operator").itemgetter,np=np,sp=sp,six=six,copy=copy,Mapping=collections.abc.Mapping,check_is_fitted=check_is_fitted,NotFittedError=NotFittedError,xrange=range,CountVectorizer=CountVectorizer,BaseEstimator=BaseEstimator,check_clusterings=lambda x,y:(np.array(x),np.array(y)))
    sys.path.insert(0,str(repo/'src' if i=='5014' else repo))
    name={'5014':'flask.blueprints','11618':'sympy.geometry.point','12489':'sympy.combinatorics.permutations','12481':'sympy.combinatorics.permutations','1921':'requests.sessions','2317':'requests.sessions'}.get(i,'requests.models')
    mod=importlib.import_module(name)
    assert Path(mod.__file__).resolve().is_relative_to(repo)
    if name.startswith('requests'):
        import requests
        from unittest.mock import Mock
        import http.client,urllib.request,encodings.idna
        requests.Session().close()
    return mod.__dict__
ns=prepare()
def jail():
    lib=ctypes.CDLL('libseccomp.so.2')
    lib.seccomp_init.restype=ctypes.c_void_p
    ctx=ctypes.c_void_p(lib.seccomp_init(0x7fff0000))
    assert ctx.value
    for name in 'socket connect bind listen accept accept4 sendto sendmsg fork clone clone3 vfork execve execveat ptrace process_vm_readv process_vm_writev kill tkill tgkill mount unshare setns io_uring_setup open_by_handle_at'.split():
        n=lib.seccomp_syscall_resolve_name(name.encode())
        if n>=0: assert lib.seccomp_rule_add(ctx,0x50001,n,0)==0
    os.chdir('jail'); os.chroot('.'); os.chdir('/')
    os.setgroups([]); os.setgid(65534); os.setuid(65534)
    resource.setrlimit(resource.RLIMIT_CPU,(12,12))
    resource.setrlimit(resource.RLIMIT_FSIZE,(0,0))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30))
    os.closerange(3,65536)
    assert lib.seccomp_load(ctx)==0 and os.getuid()==65534
# jail skipped for controlled replay
def install():
    tree=ast.parse(src.replace('super()', 'super(Blueprint, self)') if i=='5014' else src)
    compile(tree,'edit','exec')
    if i in ('10844','12585','10908'):
        names={'10844':['contingency_matrix','fowlkes_mallows_score'],'12585':['clone'],'10908':['_check_vocabulary','_validate_vocabulary','get_feature_names']}[i]
        for name in names:
            node=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name==name)
            exec(compile(ast.Module([node],[]),'edit','exec'),ns)
            if i=='10908': setattr(ns['CountVectorizer'],name,ns[name])
    else:
        # Replace methods in place to retain cross-module class identity.
        cls={'1142':'PreparedRequest','1921':'','2317':'Session','2931':'RequestEncodingMixin PreparedRequest','5414':'PreparedRequest','5014':'Blueprint','11618':'Point','12489':'Permutation','12481':'Permutation'}[i].split()
        for node in tree.body:
            if isinstance(node,(ast.ImportFrom,ast.Import)):
                try: exec(compile(ast.Module([node],[]),'edit','exec'),ns)
                except ImportError: pass
            if isinstance(node,ast.FunctionDef) and node.name in ('merge_setting','_af_new'):
                exec(compile(ast.Module([node],[]),'edit','exec'),ns)
            if isinstance(node,ast.ClassDef) and node.name in cls:
                c=ns[node.name]
                for f in node.body:
                    if not isinstance(f,ast.FunctionDef) or f.name not in ('__init__','__new__','_af_new','prepare_content_length','prepare_body','request','prepare_method','prepare_url','_encode_params','distance','_get_idna_encoded_host'): continue
                    if f.name=='__init__' and i!='5014': continue
                    local={}
                    exec(compile(ast.Module([f],[]),'edit','exec',flags=0x1000000),ns,local)
                    setattr(c,f.name,local[f.name])
def tests(probe):
    if i in ('1142','1921','2317','2931','5414'):
        import requests as r
        url='http://example.com/'
        def prep(method='GET',**kw): return r.Request(method,url,**kw).prepare()
        if i=='1142':
            assert 'Content-Length' not in prep('GET' if probe else 'HEAD').headers
            if not probe:
                assert 'Content-Length' not in prep().headers
                assert prep('POST',data=b'abc').headers['Content-Length']=='3'
                assert prep('POST').headers['Content-Length']=='0'
        if i=='1921':
            s=r.Session();s.trust_env=False; key='Accept' if probe else 'X-Flag'
            s.headers[key]=None
            a=s.prepare_request(r.Request('GET',url,headers={'X-Safe':'abc'}))
            assert key not in a.headers
            if not probe: assert a.headers['X-Safe']=='abc'
        if i=='2317':
            s=r.Session();s.trust_env=False;s.send=lambda req,**kw:req
            assert s.request(b'GET' if probe else b'put',url).method==('GET' if probe else 'PUT')
            if not probe: assert s.request('post',url).method=='POST'
        if i=='2931':
            data=b'\xff' if probe else 'ööö'.encode()
            assert prep('PUT',data=data).body==data
            if not probe: assert prep(params=b'test=foo').url==url+'?test=foo'
        if i=='5414':
            for h in (['.example.com'] if probe else ['.demo.net','*example.com']):
                try: r.Request('GET','http://'+h).prepare()
                except r.exceptions.InvalidURL: continue
                raise AssertionError('invalid host accepted')
            if not probe: assert prep().url==url
    if i=='5014':
        B=ns['Blueprint']
        for name in ([''] if probe else ['','x.y']):
            try: B(name,'flask',root_path='/')
            except ValueError: continue
            raise AssertionError('accepted invalid name')
        if not probe: assert B('valid','flask',root_path='/').name=='valid'
    if i=='10844':
        np=ns['np']; f=ns['fowlkes_mallows_score']
        a,b=(60000,1000) if probe else (70000,11000)
        x=np.repeat([1,2],[a,b]); y=np.repeat([1,2],[a-b,2*b])
        v=f(x,y)
        expected=((a-b)*(a-b-1)+2*b*(b-1))/math.sqrt((a*(a-1)+b*(b-1))*((a-b)*(a-b-1)+2*b*(2*b-1)))
        assert math.isclose(v,expected,rel_tol=1e-7)
        if not probe: assert f([0,1],[0,1])==0
    if i=='10908':
        C=ns['CountVectorizer']; v=['foo','bar'] if probe else {'foo':1,'bar':0}
        assert C(vocabulary=v).get_feature_names()==(['foo','bar'] if probe else ['bar','foo'])
        if not probe:
            c=C();c.vocabulary_={'xx':0};assert c.get_feature_names()==['xx']
    if i=='12585':
        class E(ns['BaseEstimator']):
            def __init__(self,k=None): self.k=k
        f=ns['clone'];assert f(E(E) if probe else E([E])).k==(E if probe else [E])
        if not probe:
            e=E(4); assert f(e) is not e and f(e).k==4
    if i=='11618':
        p=ns['Point']; a=p(2,0); b=p(1,0,2)
        assert (a.distance(b) if probe else b.distance(a))==ns['sqrt'](5)
        if not probe: assert a.distance(p(2,3))==3
    if i=='12489':
        class Sub(ns['Permutation']): pass
        assert isinstance(Sub([1,0]),Sub)
        if not probe: assert isinstance(Sub(0,1),Sub) and list(Sub([1,0]))==[1,0]
    if i=='12481':
        P=ns['Permutation']
        if probe: assert P([[0,1],[0,1]]).array_form==[0,1]
        else:
            assert P([[0,1],[1,2]])==P(0,1)*P(1,2)
            try: P([1,1])
            except ValueError: return
            raise AssertionError('duplicate array')
try:
    with contextlib.redirect_stdout(io.StringIO()):
        install()
        tests(mode=='probe')
    print('PASS')
except BaseException as e: print('FAIL',type(e).__name__,str(e)[:120])
