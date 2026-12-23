"""Count X/Z entries, unmatched simulation names and site-level activity origins."""
from pathlib import Path
from collections import Counter
import csv,hashlib,re,sys
from streams import write

def count(root):
    sys.path.insert(0,str(root/'drivers'))
    from audit import entries
    rows=[]
    for d in sorted((root/'main').iterdir()):
        if not d.is_dir():continue
        p=root/'power'/d.name
        m=4 if '2' in d.name else 49
        h=(d/'graph.hash').read_text().strip()
        name=d.name.removesuffix('net').removesuffix('timed')
        assert h==hashlib.sha256((root/'routes'/name/'graph.json').read_bytes()).hexdigest()
        for job in csv.DictReader(open(d/'index.csv')):
            k=job['name']
            saif=entries(d/(k+'.mapped'))
            xz={w:t for w,t in saif.items() if t[2] or t[3]}
            assert int(job['xz'])==len(xz)
            assert all(not (v[0] or v[1] or v[2] or v[-1]) for v in xz.values())
            missing=(p/(k+'.miss')).read_text().split('--- Unmatched design nets ---')
            assert len(missing)==2 and not missing[1].strip(),(p,k,missing[-1][:60])
            extra=missing[0].splitlines()[1:]
            sw=(p/(k+'.switch')).read_text().splitlines()
            sites=Counter()
            same=Counter()
            for line in sw:
                if '(S)' not in line:continue
                sig=line.split(':')[0]
                assert sig not in xz
                hit=re.match(r'engine/site\[(\d+)\]\.tile/',sig)
                if hit:
                    i=int(hit[1])
                    sites[i]+=1
                    if sig in saif:same[i]+=1
            assert set(sites)==set(range(m)),(p,k,len(sites),m)
            groups=sorted(set(re.sub(r'\[\d+\]','',w).strip() for w in xz))
            rows.append(dict(tag=d.name,hash=h,window=k,sim_only=len(extra),unmatched_design=0,
                sites=len(sites),min_simulated=min(sites.values()),same_sites=len(same),
                highZ=len(xz),z_groups='|'.join(groups)))
    write(root/'tables/annotation.csv',rows)
    print(len(rows),'traces',sum(r['highZ'] for r in rows),'Z-only records',
          sum(r['sim_only'] for r in rows),'unmatched simulation names')
if __name__=='__main__':count(Path(sys.argv[1]))
