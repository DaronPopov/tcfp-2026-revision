"""Offline reconstruction. Only disposable copies receive regenerated tables."""
import csv, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

if not __debug__:
    raise SystemExit('Use Python without -O')
root=Path.cwd()
resume=root/'TCFP-H05-resume'
gates=list(csv.DictReader((resume/'qualification/gates.csv').open()))
assert len(gates)==15 and [r['gate'] for r in gates if r['status']!='PASS']==['G04','G13']
for row in gates:
    assert row['status'] in ('PASS','BLOCKED')
    for token in row['artifact_sha256'].split():
        digest,rel=token.split('@',1)
        assert hashlib.sha256((resume/rel).read_bytes()).hexdigest()==digest,rel
print('13 scoped passes, G04 and G13 blocked',flush=True)

with tempfile.TemporaryDirectory() as tmp:
    home=Path(tmp)
    for name in ['TCFP-H02','TCFP-H05','TCFP-H05-resume']:
        shutil.copytree(root/name,home/name,symlinks=True)
    def run(base,script):
        subprocess.run([sys.executable,'-B','analysis/'+script+'.py'],cwd=base,
                       env=dict(os.environ,HOME=tmp),check=True)
    cont=home/resume.name
    digital=home/'TCFP-H05/C'
    run(digital,'compare')
    assert (digital/'analysis/digital.csv').read_bytes()==(cont/'C/analysis/digital.csv').read_bytes()
    for d in [home/'TCFP-H05',cont/'C']:
        records=d/'physical/records.py'
        records.write_text(records.read_text().replace('/home/daron/',tmp+'/'))
        # Restore acquisition order lost in Git from recorded UTC session headers.
        files=list((d/'physical/raw').glob('*.jsonl'))
        def stamp(p):
            with p.open() as f:
                return json.loads(f.readline())['utc']
        for i,p in enumerate(sorted(files,key=stamp)):
            os.utime(p,(100+i,100+i))
        run(d,'audit')
        for name in ['paired','commands','startups']:
            table=d/'analysis'/(name+'.csv')
            assert table.read_bytes()==(root/table.relative_to(home)).read_bytes(),table
            if d!=cont/'C' and name!='startups':
                shutil.copy(table,cont/'analysis')
    run(cont,'validate')
    run(cont,'matched')
    for name in ['matched.csv','distributions.csv']:
        assert (cont/'analysis'/name).read_bytes()==(resume/'analysis'/name).read_bytes()
