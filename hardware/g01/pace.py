"""Supplementary fixed-horizon test, separate from predeclared W1 screens."""
from pathlib import Path
import sys,os,csv,hashlib,subprocess,io
from collections import defaultdict
from adapt import adapt
from pin_audit import scan
from switching import audit_bus
from energy import read,compare
from streams import write

KEYS=['NS47','NH67','NS87','NH87']

def setup(b):
    d=b/'pace'
    d.mkdir()
    for folder in ['routes','profiles']:(d/folder).symlink_to(b/folder,target_is_directory=True)
    for folder in ['tables','main','power']:(d/folder).mkdir()
    drivers=d/'drivers'
    adapt(drivers)
    p=drivers/'window.py'
    assert "if batch=='short':" in p.read_text()
    p.write_text(p.read_text().replace("if batch=='short':jobs=jobs[:1]",
               "assert batch=='pace'\njobs=[(s,'loss','pace') for s in (311,313,317)]"))
    return d

def simulate(b):
    d=setup(b)
    os.environ['drivers']=str(d/'drivers')
    for alg in ['event','early']:
        for key in KEYS:
            name=alg+key
            route=b/'routes'/name
            p=b/'profiles'/key
            subprocess.run(['sha256sum','--quiet','-c','build.sha256','mapped.sha256'],cwd=route,check=True)
            subprocess.run(['sha256sum','--quiet','-c','source.sha256'],cwd=p,check=True)
            assert (route/'graph.json').read_bytes()==(p/'graph.json').read_bytes()
            assert ',MET,' in (route/'result.csv').read_text()
            assert os.statvfs(b).f_bavail*os.statvfs(b).f_frsize>11811160064
            x=d/'main'/(name+'net')
            print('replay',name,flush=True)
            subprocess.run(['/usr/bin/time','-v','-o',str(x)+'.usage','timeout','600','bash',
                 d/'drivers/sim.sh',x,route,'7',alg,'net','pace',p/alg],check=True)
            subprocess.run([sys.executable,d/'drivers/validate.py',x],check=True)
            (x/'graph.hash').write_bytes((p/'verified').read_bytes())
    power(b)

def power(b):
    d=b/'pace'
    for key in KEYS:
        for alg in ('event','early'):
            name=alg+key
            subprocess.run(['sha256sum','--quiet','-c','build.sha256','mapped.sha256'],cwd=b/'routes'/name,check=True)
            subprocess.run([sys.executable,d/'drivers/validate.py',d/'main'/(name+'net')],check=True)
    scan(d,KEYS,('net',))
    audit_bus(d,KEYS)
    for x in sorted((d/'main').glob('*net')):
        route=b/'routes'/x.name[:-3]
        out=d/'power'/x.name;out.mkdir()
        print('power',x.name,flush=True)
        with open(out/'console','w') as f:
            # kind pace bypasses only vectorless, ambient, wrong-hierarchy and hot reruns.
            subprocess.run(['/usr/bin/time','-v','-o','usage','timeout','1800','/opt/2025.2/Vivado/bin/vivado',
                 '-mode','batch','-source',d/'drivers/power.tcl','-tclargs',route/'routed.dcp',x,'pace'],
                 cwd=out,stdout=f,stderr=subprocess.STDOUT,check=True)

def assess(b):
    d=b/'pace'
    sys.path.insert(0,str(d/'drivers'))
    import report,audit
    rows=[];coverage=[];hashes={}
    reference={(r['tag'],r['window']):r for r in read(b/'tables/windows.csv')}
    for x in sorted((d/'main').glob('*net')):
        p=d/'power'/x.name
        h=(x/'graph.hash').read_text().strip()
        hashes[x.name]=h
        for r in read(x/'index.csv'):
            key=r['name']
            m=x/(key+'.mapped')
            assert hashlib.sha256(m.read_bytes()).hexdigest()==r['normalized']
            a,bare,diff,xz=audit.audit(m,p/(key+'.switch'))
            assert a>0 and diff==xz==0
            coverage.append(dict(tag=x.name,hash=h,key=key,agree=a,alias_only=bare,differing=diff,mapped_xz=xz))
        rows.extend(report.process(p,x.name,x))
    assert len(coverage)==len(rows)==24
    out=io.StringIO()
    report.collect(out,rows)
    windows=list(csv.DictReader(io.StringIO(out.getvalue())))
    for r in windows:
        ref=reference[r['tag'],r['window'].replace('pace','run')]
        r['hash']=hashes[r['tag']]
        for k in ['hash','results','ps','input','output']:assert r[k]==ref[k]
        assert float(r['junction_C'])==25 and r['cycles']=='660' and r['results']=='33'
        assert float(r['ns'])==7764.9
        assert abs(float(r['total_nJ'])-float(r['ns'])*float(r['total_mW'])/1000)<1e-5
    write(d/'tables/windows.csv',windows)
    write(d/'tables/coverage.csv',coverage)
    compare(windows,d/'tables')
    groups=defaultdict(list)
    for r in windows: groups[r['tag']].append(r)
    summary=[]
    for tag,rs in groups.items():
        assert len(rs)==3
        def mean(k):return round(sum(float(r[k]) for r in rs)/3,7)
        summary.append(dict(tag=tag,hash=rs[0]['hash'],cycles=1980,results=99,dyn_mW=mean('dyn_mW'),
                            total_mW=mean('total_mW'),dyn_per=mean('dyn_per'),total_per=mean('total_per')))
    write(d/'tables/pace.csv',summary)
    print('PASS',sum(r['agree'] for r in coverage),'same-name observations, 24 matched horizons')
if __name__=='__main__':
    b=Path(sys.argv[1]).resolve()
    if sys.argv[2:]==['resume-power']:power(b)
    elif sys.argv[2:]!=['audit']:simulate(b)
    assess(b)
