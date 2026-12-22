"""Seal compact evidence. Raw netlists, XSim snapshots and SAIF stay in scratch."""
import sys,tarfile,csv,hashlib,gzip
from pathlib import Path
b=Path(sys.argv[1]);p=Path(sys.argv[2])
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def pack(name,paths):
    with tarfile.open(p/(name+'.tar.gz'),'w:gz',compresslevel=7) as archive:
        for f in sorted(set(paths)):
            assert f.is_file(),f
            archive.add(f,arcname=f.relative_to(b))
def select(d,names):
    return [d/k for k in names.split()]
paths=[];sim=[];routes=[];jobs=[]
for x in [b/'power',b/'reproduced/power']:
    for d in sorted(x.iterdir()):
        paths+=select(d,'console usage')
        paths+=list(d.glob('*.rpt'))+list(d.glob('*.xpe'))
        jobs.append(d/'usage')
        if d.name.endswith('net'):paths.append(d/'wrong.miss')
for x in [b/'main',b/'reproduced/main']:
    for d in sorted(x.iterdir()):
        if d.is_symlink() or not d.is_dir():continue
        sim+=select(d,'log capture.tcl jobs index.csv')
        jobs.append(d.with_suffix('.usage'))
for k in ('early2','earlyRepeat7'):
    d=b/k
    routes+=select(d,'console usage actual.xdc starts.txt io.txt build.sha256')+list(d.glob('*.rpt'))
    jobs.append(d/'usage')
with open(p/'external.sha256','w') as f:
    for pattern in ['*/routed.dcp','*/*.v','*/timed.sdf','power/*/*.switch','power/*/*.miss','reproduced/power/*/*.switch','main/*/input','main/*/bench.sv','raw/live?']:
        for x in sorted(b.glob(pattern)): print(sha(x),'',x.relative_to(b),file=f)
jobs.append(b/'control.usage')
with open(p/'jobs.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['job','elapsed','max_rss_kib','exit'])
    for x in sorted(jobs):
        t=x.read_text().splitlines()
        values=[next(l.split(': ')[-1] for l in t if k in l) for k in ['Elapsed (wall','Maximum resident','Exit status']]
        assert values[-1]=='0'
        w.writerow([x.relative_to(b),*values])
pack('power',paths)
pack('traces',sim+jobs)
pack('routes',routes)
pack('checks',select(b,'history control.log control/sat rtl-failed/log rtl-failed.usage event7net/log event7net/inspect.log pilot/power.log pilot/power.rpt pilot/failed probe/probe.log probe/power.rpt probe/switching reproduced/replay.csv reproduced/check.csv'))
