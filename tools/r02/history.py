"""Historical workstation audit. Never writes to a delivery."""
import hashlib, subprocess, tempfile, json, shutil
from pathlib import Path as P

def check(p,expected):
    with p.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==expected, p

with tempfile.TemporaryDirectory() as temp:
    tmp=P(temp)
    shutil.copytree('TCFP-H04/diagnostics/D1/rtl',tmp/'rtl')
    subprocess.run(['patch','-s','--batch','-p3'],cwd=tmp,check=True,
                   stdin=open('TCFP-H04/R2/manifest/failed.diff'))
    for f in sorted(P('.').glob('TCFP-H*/**/*.sha256')):
        base=f.parent.parent
        if f.name=='H01.sha256':
            base=P('TCFP-H01')
        if f.name.endswith('route.sha256'):
            sub=f.name.split('-')[0] if '-' in f.name else 'release'
            base=P.home()/'.cache'/str(base).lower().replace('/','-')/sub
        lines=f.read_text().splitlines()
        gaps=set()
        for line in lines:
            digest,path=line.split(None,1)
            if str(f)=='TCFP-H03/manifest/review.sha256' or (
                str(f)=='TCFP-H03/manifest/inputs.sha256' and not path.endswith('signoff.tcl')):
                path=path.replace('profiles/H03-R/','profiles/R0/')
            if f.name=='failed.sha256' and path.endswith('tcfp_cmd_interface.v'):
                path=tmp/'rtl/tcfp_cmd_interface.v'
            if str(f)=="TCFP-H01/verification/qualification/preload/H01.sha256" and path in {"./README.md","./docs/H01_REPORT.md","./tools/ferrite/history.jsonl","./verification/qualification/gates.csv"}:
                observed=hashlib.sha256((base/path).read_bytes()).hexdigest()
                record=P("R02-LEDGER.md").read_text()
                assert f"Expected {digest}\n\nObserved {observed}" in record and observed!=digest
                gaps.add(path)
                continue
            check(base/path,digest)
        print('GAP' if gaps else 'PASS',f,len(lines)-len(gaps),'of',len(lines))
    for group in json.loads(P('TCFP-H01/manifests/builds.json').read_text()).values():
        for path,digest in group.items():
            check(P(path),digest)
    print('PASS H01 builds')
