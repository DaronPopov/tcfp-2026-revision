"""Simulate P03 windows, checking every active cohort, telemetry and held response."""
import csv, hashlib, json, subprocess, sys
from pathlib import Path
from generate import generate, bound
from oracle import adj, bits, observe, search
from graph import offsets, digest
def cases(raw,n):
    path=raw/f'live{n}'
    assert hashlib.sha256(path.read_bytes()).hexdigest() in Path('research/p03/inputs.sha256').read_text()
    f=open(path)
    for seed in [303,311,313,317]:
        for job in 'stable one two row all cluster leaf root alternate loss ring'.split():
            for i in range(33):
                ring,t,val,y,h,r,k=next(f).split()
                assert int(t)==i
                for _ in range(int(h)):next(f)
                yield seed,job,i,int(ring),int(val,16),int(y,16)
    assert not f.read()
def simulate(g,n,shape,track,alg,raw,d):
    graph_hash=digest(g)
    cap=bound(n,shape,track)
    allsites=set(range(n*n))
    with open(d/f'live{n}','w') as f, open(d/'frames.csv','w') as data:
        log=csv.writer(data,lineterminator='\n')
        log.writerow('hash n shape track alg index seed case t ring raw sources map trip k cone depth changed clear steps service stall eval noop writes metadata senders peak ports'.split())
        for idx,(seed,job,t,ring,val,y) in enumerate(cases(raw,n)):
            if not t:
                out=adj(n,shape,track,ring)
                arcs=[(u,p,v) for u,p,v,_,r,c in g['arcs'] if (c if ring else r)]
                prior=set();x=set()
            src,target,trip=observe(n,out,val,t==0)
            if track=='E':assert bits(target)==y
            if ring and track=='N':assert target==(allsites if src else set())
            delta=src^prior
            clear=bool(ring and prior-src)
            cone=search(out,delta)
            changes=x^target
            assert changes<=cone.keys()
            if clear:x=set()
            fixed=alg=='early'
            todo=(allsites if delta else set()) if fixed else (src if clear else delta)
            md=n*n if not t else len(todo|delta)
            ev=wr=peak=pub=0
            port=[0]*len(g['ports']);steps=[]
            while todo:
                assert len(steps)<=max(n,cap)+1
                dense=src|{v for u,p,v in arcs if u in x}
                moved=todo & (x^dense)
                assert x^moved==dense
                fan=[(u,p,v) for u,p,v in arcs if u in moved]
                send={u for u,p,v in fan}
                for u,p,v in fan:port[p]+=1
                steps.append((bits(todo),bits(moved),bits(send)))
                ev+=len(todo);wr+=len(moved);pub+=len(send);peak=max(peak,len(todo))
                new={v for u,p,v in fan}
                if fixed:new=allsites if send and len(steps)<(cap if ring else n) else set()
                md+=len(todo|new)
                todo=new;x^=moved
            assert x==target
            h=len(steps);busy=3+max(1,h) if fixed else 4+h
            stall=19 if idx%37==0 else idx*13%4
            print(ring,t,f'{val:x}',f'{bits(target):x}',h,int(clear),f'{bits(delta):x}',file=f)
            for a,b,c in steps:print(f'{a:x} {b:x} {c:x}',file=f)
            writes=wr+(n*n if clear or not t else 0)
            log.writerow([graph_hash,n,shape,track,alg,idx,seed,job,t,ring,f'{val:x}',bits(src),bits(x),trip,
                          len(delta),len(cone),max(cone.values(),default=-1)+1,len(changes),int(clear),h,busy+1,stall,ev,ev-wr,writes,md,pub,peak,' '.join(map(str,port))])
            prior=src
            yield [idx,busy,ev,wr,md,pub,peak,stall]
def run(d,n,shape,track,raw):
    g,h=generate(d,n,shape,track)
    subprocess.run(['sha256sum','--quiet','-c','source.sha256'],cwd=d,check=True)
    for alg in ('event','early'):
        w=d/alg;w.mkdir()
        expected=list(simulate(g,n,shape,track,alg,raw,w))
        cmd=['iverilog','-g2012','-I.', '-s','tb','-o',alg+'/sim']
        if alg=='early':cmd.append('-DFIX')
        subprocess.run(cmd+['core.sv','live.sv','test.sv'],check=True,cwd=d)
        with open(w/'rtl.log','w') as f:
            subprocess.run(['vvp','sim',f'+data=live{n}'],stdout=f,check=True,cwd=w,timeout=600)
        lines=(w/'rtl.log').read_text().splitlines()
        assert 'PASS' in lines
        obs=[list(map(int,s.split()[1:])) for s in lines if s.startswith('T ')]
        assert len(obs)==len(expected)==1452
        for a,b in zip(obs,expected):assert a==b,(a,b)
        if track=='E' and n!=8:
            historical=[list(map(int,s.split()[1:])) for s in (raw/f'{alg}{n}.log').read_text().splitlines() if s.startswith('T ')]
            for a,b in zip(obs,historical,strict=True):
                ring=(a[0]//33)%11>=8
                assert a[:5]+[a[5]*(1 if ring else 2)]+a[6:]==b,(a,b)
        print(d.name,h,alg,len(obs),'PASS',flush=True)
    (d/'verified').write_text(h+'\n')
if __name__=='__main__':
    root,raw=map(Path,sys.argv[1:3])
    for key in sys.argv[3:]:
        run(root/key,int(key[-1]),key[1:3],key[0],raw)
