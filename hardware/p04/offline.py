"""Recompute component values directly from frozen text/XML reports, without Vivado."""
from pathlib import Path
import tarfile,csv,tempfile,sys
from report import parse
p=Path(sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    with tarfile.open(p/'power.tar.gz') as f:f.extractall(tmp,filter='data')
    for r in csv.DictReader(open(p/'windows.csv')):
        tag=r['tag'];n=2 if '2' in tag else 7
        if tag=='event7net':tag='doubleevent7net'
        v,d=parse(Path(tmp)/'power'/tag/r['window'],n)
        assert [round(x*1000,6) for x in v]==[float(r[k+'_mW']) for k in ('dyn','static','total','clock','logic','signal')]
        assert d['Design Nets Matched']==r['matched']
    with tarfile.open(p/'checks.tar.gz') as f:f.extractall(tmp,filter='data')
    def lines(f):return set(f.read_text().splitlines())
    assert lines(Path(tmp)/'reproduced/replay.csv')<=lines(p/'windows.csv')
    assert lines(Path(tmp)/'reproduced/check.csv')<=lines(p/'coverage.csv')
print('Raw reports and separate replay agree')
