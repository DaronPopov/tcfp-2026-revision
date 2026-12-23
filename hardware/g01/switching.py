"""Independent cycle-level transition counts on registered, full-width bus bits."""
from pathlib import Path
from collections import Counter
import csv,sys,re
from streams import write
def audit_bus(b,keys):
    sys.path.insert(0,str(b/'drivers'))
    from audit import entries
    rows=[]
    for key in keys:
        n=int(key[-1]);m=n*n
        for alg in ('event','early'):
            tag=alg+key+'net';d=b/'main'/tag
            f=open(d/'input')
            h=(b/'profiles'/key/'verified').read_text().strip()
            assert (d/'graph.hash').read_text().strip()==h
            for item in csv.DictReader(open(d/'index.csv')):
                mode,limit,offs=map(int,next(f).split())
                expected=Counter()
                state=Counter()
                def change(k,x):
                    diff=state[k]^x
                    while diff:
                        expected[k,(diff&-diff).bit_length()-1]+=1
                        diff &= diff-1
                    state[k]=x
                for i in range(limit):
                    ring,t,raw,goal,steps,clear,delta=next(f).split()
                    if mode==2 and not i:
                        state['samples']=int(raw,16)
                        continue
                    if mode==1:continue
                    change('samples',int(raw,16))
                    change('delta',int(delta,16))
                    for _ in range(int(steps)):
                        for name,v in zip(['pending','move','notify'],next(f).split(),strict=True):
                            change(name,int(v,16))
                    for name in ['pending','move','notify']:change(name,0)
                    x=int(goal,16)
                    change('exposed',x)
                    change('trip',sum(int(all((x>>(r*n+c))&1 for r in range(n)))<<c for c in range(n)))
                signals=entries(d/(item['name']+'.mapped'))
                result=dict(tag=tag,hash=h,window=item['name'])
                for k in 'samples delta pending move notify exposed trip'.split():
                    width=8*m if k=='samples' else n if k=='trip' else m
                    bits=[signals[f'{k}[{i}]'] for i in range(width)]
                    observed=sum(v[-1] for v in bits)
                    assert not any(v[2] or v[3] for v in bits)
                    for i,bit in enumerate(bits):
                        assert bit[-1]==expected[k,i],(tag,item['name'],k,i,bit[-1],expected[k,i])
                    result[k]=observed
                rows.append(result)
            assert not f.read()
    write(b/'tables/bus.csv',rows)
    print(len(rows),'functional windows, all seven bus transition counts agree')
if __name__=='__main__':audit_bus(Path(sys.argv[1]),sys.argv[2:])
