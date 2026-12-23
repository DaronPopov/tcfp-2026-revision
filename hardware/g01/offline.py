"""Audit retained graph, implementation, activity, CPU and report evidence without Vivado."""
import csv,gzip,hashlib,json,sys,shutil,subprocess,tarfile,tempfile
from pathlib import Path
from energy import compare,read
from adapt import adapt
from wires import audit
from oracle import check,check_gateways
import pin_audit,decision,path_summary,summary,matrix,parts,wave,screen_check

def unpack(folder,name,target):
    with tarfile.open(folder/(name+'.tar.gz')) as f:f.extractall(target,filter='data')

def equal(a,b):
    assert a.read_bytes()==b.read_bytes(),(a,b)

def reports(d,folder,nreports):
    import report
    windows=read(folder/'windows.csv')
    assert len(windows)==nreports
    tags=set(r['tag'] for r in windows)
    indices={(tag,v['name']):v for tag in tags for v in read(d/'main'/tag/'index.csv')}
    for r in windows:
        tag=r['tag'];name=r['window']
        key='leaf311_run' if name in ('default','ambient') else name.removeprefix('hot')
        entry=indices[tag,key]
        for k,v in [('cycles','cycles'),('ps','period_ps'),('input','history'),('output','outputs'),('results','responses')]:
            assert r[k]==entry[v]
        prefix=d/'power'/tag/name
        n=2 if '2' in tag else 7
        vals,fields=report.parse(prefix,n)
        assert fields['Design Nets Matched']==r['matched']
        assert fields['Confidence Level']==r['confidence']
        assert fields['Junction Temperature (C)']==r['junction_C']
        if name!='default':assert r['matched'].startswith('100%') and r['other']=='0'
        assert (d/'main'/tag/'graph.hash').read_text().strip()==r['hash']
        assert int(r['ps'])==(20000 if n==2 else 11765)
        assert int(r['ps'])*int(r['cycles'])==round(float(r['ns'])*1000)
        for k,v in zip('dyn static total clock logic signal'.split(),vals):
            assert round(v*1000,6)==float(r[k+'_mW'])
            if k in ('dyn','static','total'):
                assert abs(v*float(r['ns'])-float(r[k+'_nJ']))<1e-7
                if int(r['results']):
                    assert abs(v*float(r['ns'])/int(r['results'])-float(r[k+'_per']))<1e-7
                else:assert not r[k+'_per']
    for tag in tags:
        log=(d/'main'/tag/'log').read_text()
        if tag.endswith('timed'):assert 'SDF backannotation was successful' in log
        assert '\nPASS\n' in (d/'main'/tag/'xsim.log').read_text()
    coverage=read(folder/'coverage.csv')
    assert len(coverage)==len(indices)
    assert not any(int(r[k]) for r in coverage for k in ['differing','mapped_xz'])
    print(len(windows),'XPE and text reports',sum(int(r['agree']) for r in coverage),'recorded same-name rate checks')
    compare(windows,d)
    equal(d/'pairs.csv',folder/'pairs.csv')

def routes(d,folder,num):
    rows=read(folder/'routes.csv')
    assert len(rows)==num
    subprocess.run([sys.executable,'hardware/p03/timing.py',d/'routes',*[r['build'] for r in rows]],check=True)
    for r,t in zip(rows,read(d/'routes'/'timing.csv'),strict=True):
        p=d/'routes'/r['build']
        assert hashlib.sha256((p/'actual.xdc').read_bytes()).hexdigest()==r['xdc']
        assert hashlib.sha256((p/'build.sha256').read_bytes()).hexdigest()==r['closure']
        for line in (p/'build.sha256').read_text().splitlines():
            h,name=line.split()
            src=Path('hardware/g01/route.tcl') if name=='route.tcl' else d/'profiles'/r['build'][-4:]/name
            assert h==hashlib.sha256(src.read_bytes()).hexdigest()
        hashes=dict(reversed(line.split()) for line in (p/'mapped.sha256').read_text().splitlines())
        assert hashes['routed.dcp']==r['dcp']
        assert hashes['net.v']==hashlib.sha256((p/'net.v').read_bytes()).hexdigest()
        assert hashes['actual.xdc']==r['xdc']
        assert t==read(p/'result.csv')[0] and all(r[k]==v for k,v in t.items())
        assert r['status']=='MET'
    print(num,'paired-engine builds verified against original timing, utilization and routing reports')

def offline(folder):
    folder=folder.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for name in ['descriptors','profiles','work','power','traces','routes','qualification']:unpack(folder,name,d)
        ids=read(folder/'catalog.csv')
        assert len(ids)==64
        for r in ids:
            label,side,boundary=r['id'].split('_')
            data=(d/'descriptors'/(r['id']+'.json')).read_bytes()
            assert hashlib.sha256(data).hexdigest()==r['hash']
            check(json.loads(data),int(side),label[1:],label[0],boundary)
        check_gateways(json.loads((folder/'hierarchy.json').read_bytes()))
        adapt(d/'check')
        for script in (d/'check').iterdir():
            equal(script,d/'drivers'/script.name)
        sys.path.insert(0,str(d/'check'))
        (d/'tables').mkdir()
        audit(d)
        equal(d/'tables/wiring.csv',folder/'wiring.csv')
        for p in sorted((d/'profiles').iterdir()):
            subprocess.run(['sha256sum','--quiet','-c','source.sha256'],cwd=p,check=True)
            for a in ['event','early']:
                assert len(read(p/a/'frames.csv'))==1452
                assert 'PASS' in (p/a/'rtl.log').read_text().splitlines()
        equal(d/'bounds/formal/axioms',folder/'axioms.txt')
        keys=['NS47','NH67','NS87','NH87','ES47','NS42','NH62','NS82','NH82','ES42']
        pin_audit.scan(d,keys)
        equal(d/'tables/pins.csv',folder/'pins.csv')
        routes(d,folder,20)
        reports(d,folder,1140)
        for name in ['routes','windows']:shutil.copyfile(folder/(name+'.csv'),d/(name+'.csv'))
        with gzip.open(folder/'placement.csv.gz','rb') as src:(d/'placement.csv').write_bytes(src.read())
        path_summary.run(d,d)
        import contextlib,io
        with contextlib.redirect_stdout(io.StringIO()):summary.summary(d,d)
        with gzip.open(folder/'arrivals.csv.gz','rb') as src:assert src.read()==(d/'arrivals.csv').read_bytes()
        matrix.summarize(d,d)
        wave.waves(d,d)
        parts.split(d,d,d)
        decision.report(d)
        screen_check.check(d)
        for name in 'matrix waves parts fabric link_delay pools scale cpu costs efficiency screens native horizon'.split():
            equal(d/(name+'.csv'),folder/(name+'.csv'))
        unpack(folder,'fresh',d/'fresh')
        f=d/'fresh/run'
        for p in (d/'profiles').iterdir():
            equal(f/'profiles'/p.name/'source.sha256',p/'source.sha256')
            for name in ['core.sv','ports.svh','live.sv','graph.json']:
                shutil.copyfile(p/name,f/'profiles'/p.name/name)
        equal(f/'repeat.csv',folder/'repeat.csv')
        unpack(folder,'digital',d/'rebuild')
        r=d/'rebuild'/'run'
        equal(r/'receipts.sha256',f/'receipts.sha256')
        equal(r/'formal/axioms',folder/'axioms.txt')
        equal(r/'mutations.csv',folder/'mutations.csv')
        equal(r/'scans.csv',folder/'scans.csv')
        equal(r/'tests',d/'tests')
        subprocess.run(['sha256sum','--quiet','-c',r/'receipts.sha256'],cwd=d,check=True)
        subprocess.run(['sha256sum','--quiet','-c',d/'rebuild/sources.sha256'],check=True)
        routes(f,f/'tables',8)
        reports(f,f/'tables',456)
        unpack(folder,'pace',d/'pace')
        q=d/'pace'
        equal(q/'tables/pace.csv',folder/'pace.csv')
        reports(q,q/'tables',24)
        print('PASS recomputed service, power, decisions, repeats and separate fixed-horizon audit')
if __name__=='__main__':offline(Path(sys.argv[1]))
