"""Read-only checks against P04, with derived tables in new scratch."""
import csv, hashlib, subprocess, sys, tempfile
from pathlib import Path
def read(p):
    return list(csv.DictReader(open(p)))
p=Path('research/p04')
d=Path.home()/'.cache/tcfp-p03/verified'
with tempfile.TemporaryDirectory() as td:
    dest=Path(td)
    tags=[r['build'] for r in read('research/p03/timing.csv')]
    for name in tags:(dest/name).symlink_to(d/name)
    subprocess.run([sys.executable,'hardware/p03/timing.py',dest,*tags],check=True)
    assert read(dest/'timing.csv')==read('research/p03/timing.csv')
    for row in read(dest/'timing.csv'):
        if row['build'].startswith('event'):print(*row.values())
subprocess.run([sys.executable,'hardware/p04/offline.py',p],check=True)
coverage=read(p/'coverage.csv')
print('reports',len(read(p/'windows.csv')),'rate checks',sum(int(r['agree']) for r in coverage))
assert not any(int(r['differing']) or int(r['mapped_xz']) for r in coverage)
for n in '27':
    st={(r['alg'],r['seed'],r['case']):r for r in read('research/p03/streams.csv')
        if r['seed']!='303' and r['n']==n}
    for a in ['sweep','event','early']:
        rows=[r for (k,s,j),r in st.items() if k==a]
        assert len(rows)==33
        print(n,a,'leaf311',st[a,'311','leaf']['service'],'eval writes',*[sum(int(r[k]) for r in rows) for k in ['eval','writes']])
        if a=='sweep':continue
        w=[r for r in read(p/'windows.csv') if r['tag']==a+n+'net' and r['window'].endswith('_run') and not r['window'].startswith('hot')]
        assert len(w)==33
        for r in w:
            key=r['window'][:-4]
            assert r['cycles']==st[a,key[-3:],key[:-3]]['service']
            if key=='leaf311':print('leaf311',*[r[k] for k in ['dyn_mW','clock_mW','dyn_nJ','total_nJ']])
        print('nJ/response',*[round(sum(float(r[k+'_mW'])*int(r['ps'])*int(r['cycles'])*1e-6 for r in w)/1089,6) for k in ['dyn','total']])
    for a in ['sweep','early']:
        diff=[int(r['service'])-int(st[a,s,j]['service']) for (k,s,j),r in st.items() if k=='event']
        print('event vs',a,'wins ties losses',sum(x<0 for x in diff),diff.count(0),sum(x>0 for x in diff))
print('closest CPU ratio',min(float(r['gap']) for r in read('research/p03/costs.csv') if r['alg']=='event' and r['seed']!='303'))
