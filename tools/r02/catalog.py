"""Emit portable ordered manifests and source theorem statements from the sealed trees."""
import hashlib, json, re
from pathlib import Path as P

def sha(file):
    return hashlib.sha256(P(file).read_bytes()).hexdigest()

def local(name):
    path = P(name).relative_to('/home/daron')
    return path.relative_to('TCFP') if path.parts[0]=='TCFP' else path

def emit(key, paths, scope, artifacts, p1=False):
    closure = [[str(p),sha(p)] for p in paths]
    data = dict(profile=key, precision='P1 signed Q16.16', tiles=49 if p1 else 4,
                part='xc7a200tfbg484-1' if p1 else 'xc7a35tcpg236-1',
                clock='11.765 ns constraint' if p1 else '100 MHz reference, nominal 50 MHz fabric',
                ordered_inputs=closure, revision=hashlib.sha256(json.dumps(closure).encode()).hexdigest(),
                artifacts={str(p):sha(p) for p in artifacts}, scope_and_limits=scope)
    P('hardware/profiles',key+'.json').write_text(json.dumps(data,indent=2)+'\n')

source=json.loads(P('manifests/source-closure.json').read_text())['ordered']
for row in source:
    assert sha(row['canonical'])==row['sha256']
emit('A200T-P1',[r['canonical'] for r in source],
     'Digital route and bounded command checks only. External implementation in NER-06. Board and corners open.',
     ['manifests/source-closure.json','hardware/vivado/qualification/FINDINGS.md'],True)
scopes={
 'basys3':('H01','Bring-up and 1000 physical cases. No cycle instrumentation.'),
 'basys3-h02':('H02','Physical counter baseline. Epoch zero rejected.'),
 'R0':('H03-R0','Rejected route, no physical trial. Rebind the historical H03-R working slot to R0.'),
 'H03-R':('H03-R','R1 digital regression. Physical silence before computation.'),
 'H03-C':('H03-C','C1 sampled simulation only. No route or board result.'),
 'H04-R':('H04-R','Transport alive, status unready. No physical computation.'),
 'D1':('H04-D1','Diagnostic state read only. Physical trigger unknown.'),
 'H04-R2':('H04-R2','Powered and warm recovery, cold excess bytes. Diagnostic replay only.'),
 'H05-R':('H05-R','Bounded physical baseline after host correction. Initial reconnect failed.'),
 'H05-C':('H05-C','Matched replay and shortened gaps. G04 and G13 blocked.')}
for f in sorted(P('.').glob('TCFP-H*/**/sources')):
    d=f.parent
    key,scope=scopes.pop(d.name)
    paths=[local(s) for s in f.read_text().splitlines()]
    if d.name=='R0':
        paths=[d/'rtl'/p.name if (d/'rtl'/p.name).exists() else p for p in paths]
    xdc=d/'board-constraints.xdc'
    if d.name=='H03-C':
        xdc=d.parent/'H03-R'/xdc.name
    records = {
        'H01':'TCFP-H01/manifests/builds.json',
        'H02':'TCFP-H02/manifests/implementation.sha256',
        'H03-R0':'TCFP-H03/manifest/route.sha256',
        'H03-R':'TCFP-H03/manifest/builds.sha256',
        'H03-C':'TCFP-H03/analysis/digital.csv',
        'H04-R':'TCFP-H04/manifest/builds.sha256',
        'H04-D1':'TCFP-H04/manifest/D1-builds.sha256',
        'H04-R2':'TCFP-H04/R2/manifest/builds.sha256',
        'H05-R':'TCFP-H05/manifest/builds.sha256',
        'H05-C':'TCFP-H05/C/manifest/builds.sha256'}
    emit(key,paths,scope,[f,xdc,records[key],*sorted(d.glob('bitstreams/*.bit')),*d.glob('profile.json')])
assert not scopes
registry={}
for f in sorted(P('.').glob('TCFP-H*/**/formal/*.lean')):
    src=f.read_text()
    ns=re.search(r'^namespace (\w+)',src,re.M)[1]
    for m in re.finditer(r'^theorem (\w+)\b.*?(?= := by| := [\w])',src,re.M|re.S):
        name=ns+'.'+m[1]
        entry=registry.setdefault(name,dict(statement=m[0],sources=[]))
        assert entry['statement']==m[0]
        entry['sources'].append([str(f),src.count('\n',0,m.start())+1,sha(f)])
trust=P('results/r02/trust.txt').read_text()
assert set(registry)==set(re.findall("^'([^']+)'",trust,re.M))
for name,item in registry.items():
    item['trust']=next(line for line in trust.splitlines() if line.startswith("'"+name+"'"))
P('formal/registry/hardware.json').write_text(json.dumps(registry,indent=2,ensure_ascii=False)+'\n')
