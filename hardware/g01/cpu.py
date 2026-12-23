"""Construct static transitive fanout tables independently of measured code."""
from pathlib import Path
import csv,sys,hashlib
from oracle import adj,search,bits
for p in sorted(Path(sys.argv[1],'profiles').iterdir()):
    key=p.name;n=int(key[-1])
    h=hashlib.sha256((p/'graph.json').read_bytes()).hexdigest()
    assert h==(p/'verified').read_text().strip()
    print(key,h)
    out=adj(n,key[1:3],key[0],0)
    print(*(bits(search(out,[i])) for i in range(n*n)))
    for r in csv.DictReader(open(p/'event/frames.csv')):
        assert r['hash']==h
        if r['t']=='0':
            print(r['seed'],r['case'],r['ring']);prior=0
        src=int(r['sources'])
        print(r['raw'].zfill(n*n*2),r['map'],src^prior,r['trip'],r['clear'])
        prior=src
