"""Directed verification fixtures only. No ranking, timing or selection of hardware."""
import sys,subprocess,csv,hashlib
from pathlib import Path
sys.path.insert(0,'hardware/g01')
from graph import make,save
from generate import pack
from oracle import bits,check
def test(base,n,job,alg):
    profile=base/'profiles'/f'ES4{n}'
    d=base/'scans'/f'{job}{n}{alg}';d.mkdir()
    g=make(n,'S4','E')
    check(g,n,'S4','E')
    assert (profile/'verified').read_text().strip()==hashlib.sha256((profile/'graph.json').read_bytes()).hexdigest()
    g['id']=f'TEST_{job}_{n}';g['rank']=[i//n for i in range(n*n)]
    if job=='diamonds':g['rank']=[i//n%2+i%n%2 for i in range(n*n)]
    for arc in g['arcs']:
        u,p,v,wrap,_,c=arc
        cut=job=='segments' and u//n==n//2-1
        arc[4]=int(p==1 and not wrap and not cut)
        if job=='diamonds':
            arc[4]=int(not wrap and ((p==0 and u%n%2==0) or (p==1 and u//n%2==0)))
        if arc[4]:assert g['rank'][u]<g['rank'][v]
    h=save(g,d/'graph.json')
    (d/'ports.svh').write_text(pack(g,n))
    (d/'core.sv').write_bytes((profile/'core.sv').read_bytes())
    (d/'live.sv').write_bytes((profile/'live.sv').read_bytes())
    cmd=['iverilog','-g2012','-I.','-s','tb','-o','sim']
    if alg=='early':cmd+=['-DFIX']
    subprocess.run(cmd+['core.sv','live.sv',profile/'test.sv'],cwd=d,check=True)
    count=0;longest=0
    with open(d/'stimulus','w') as f:
        for src in range(n*n):
            old=set();x=set()
            for t,on in enumerate([set(),{src},{src,src%n},{src%n},set()]):
                # Prefix oracle scans backward to a segment boundary, independent of ports.
                def lo(row):
                    return n//2 if job=='segments' and row>=n//2 else 0
                pred={i for i in range(n*n) if any(j*n+i%n in on for j in range(lo(i//n),1+i//n))}
                if job=='diamonds':
                    def reaches(j,i):
                        r,c=divmod(i,n);a,b=divmod(j,n)
                        return r//2==a//2 and c//2==b//2 and a<=r and b<=c
                    pred={i for i in range(n*n) if any(reaches(j,i) for j in on)}
                delta=on^old
                allsites=set(range(n*n))
                pending=(allsites if delta else set()) if alg=='early' else delta
                steps=[]
                while pending:
                    goal=on|{a[2] for a in g['arcs'] if a[4] and a[0] in x}
                    moved=(x^goal)&pending
                    send={a[0] for a in g['arcs'] if a[4] and a[0] in moved}
                    steps.append((bits(pending),bits(moved),bits(send)))
                    pending={a[2] for a in g['arcs'] if a[4] and a[0] in send}
                    if alg=='early' and pending:pending=allsites
                    x^=moved
                    assert len(steps)<=n
                assert pred==x
                raw=sum((10 if i in on else 9)<<(8*i) for i in range(n*n))
                print(0,t,f'{raw:x}',f'{bits(pred):x}',len(steps),0,f'{bits(delta):x}',file=f)
                for u,v,w in steps:print(f'{u:x} {v:x} {w:x}',file=f)
                old=on;longest=max(longest,len(steps));count+=1
    assert longest==dict(chain=n,segments=(n+1)//2,diamonds=3)[job]
    with open(d/'result','w') as f:
        subprocess.run(['vvp','sim','+data=stimulus',f'+limit={count}'],cwd=d,check=True,stdout=f,timeout=120)
    assert 'PASS' in (d/'result').read_text().splitlines()
    return [job,n,alg,h,count,longest]
if __name__=='__main__':
    b=Path(sys.argv[1]);(b/'scans').mkdir()
    log=csv.writer(sys.stdout,lineterminator='\n')
    log.writerow('fixture n alg hash frames horizon'.split())
    for n in [2,7]:
        for job in ['chain','segments']+(['diamonds'] if n>2 else []):
            for alg in ['event','early']:log.writerow(test(b,n,job,alg))
