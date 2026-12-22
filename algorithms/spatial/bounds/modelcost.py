from measure import streams,R,names
from fractions import Fraction as F
import csv,statistics,json,sys
from itertools import product

def distribution(values,count):
    a=sorted(F(int(v),int(count)) for v in values)
    return a[1],statistics.median(a),a[-2]

def profile(n):
    return (F(20),F(115200),3) if n==2 else (F(11765,1000),F(10**9)*1000/11765/109,4)

def budget(ref,overhead,blocks,period):
    if min(blocks,period)<=0 or min(ref,overhead)<0: raise ValueError
    return max(0,(ref-overhead)/blocks/period)

def anchor(w):
    for path in [R.parent/'moments/host.csv',R.parent/'moments/repeat.csv',R/'anchor.csv',R/'fast.csv',R/'repeat/fast.csv']:
        row=next(row for row in csv.reader(path.open()) if row[:2] in (['sparse','cpu'],['sparse','fast']))
        ns=distribution(row[3:],row[2])[1]
        for period in map(F,['20','11.765','10']):
            for lanes,ii in product((1,2,4),(1,2,4,7,14,337)):
                batches=(185+lanes-1)//lanes
                w.writerow([str(path),float(ns),float(period),lanes,ii,float(budget(ns,0,185,period)),
                            float(batches*ii*period),int(batches*ii*period<=ns)])

def timings():
    cpu={};host={}
    for method in ('scalar','native'):
        for row in csv.reader((R/(method+'.csv')).open()):
            n,op,d,k,m,count=map(int,row[:6])
            cpu.setdefault((n,op,d,k),{})[method+str(m)]=distribution(row[6:],count)
    for row in csv.reader((R/'host.csv').open()):
        host[(*map(int,row[:4]),row[4])]=distribution(row[6:],row[5])[1]
    return cpu,host

def native(j):
    n=j['n'];gap=profile(n)[2]
    ev=j['events'];seam=j['seam'] if j['route']=='staged' else 0
    latency=0
    for i,(word,t,p,mask,z,*_) in enumerate(ev):
        cost=20+int(word%8==2)
        assert z-t==cost and p==z-2 and int(mask,16)==2**(n*n)-1
        if i and i!=seam: assert t-ev[i-1][4]==gap
        latency+=cost
    launches=len(j['spans'])
    gaps=(len(ev)-launches)*gap
    assert latency+gaps==sum(j['spans']) and latency+gaps+4*launches==j['outer']
    return latency,gaps,4*launches

def table(w):
    cpu,host=timings()
    w.writerow('side op density cadence route winner low_ns cpu_ns high_ns host_ns commands receipts changed_fraction front core barrier gap wrapper busy request reply tx observations compute_ns gapless_ns wire_ns total_ns clocks_budget outputs_per_s'.split())
    ss=streams()
    for (n,op,d,k,route,i),jobs in ss.items():
        if i:continue
        costs=cpu[n,op,d,k]
        best=min((m for m in costs if not m.endswith('3')),key=lambda m:costs[m][1])
        lo,ref,hi=costs[best]
        ns,baud,_=profile(n)
        h=host[n,op,d,k,route]
        latency,gaps,wrapper=map(sum,zip(*map(native,jobs)))
        busy=latency+gaps+wrapper
        count=sum(len(j['events']) for j in jobs)
        changed=sum(sum(j['changed']) for idx in range(3) for j in ss[n,op,d,k,route,idx])
        tx=sum(len(j['requests']) for j in jobs)
        req,rep=[sum(len(p)//2 for j in jobs for p in j[key]) for key in ('requests','responses')]
        wire=F((req+rep)*10**10,1)/baud
        obs=8//k if k else 1
        total=h+wire+busy*ns
        w.writerow([n,names[op],d,k,route,best]+[round(float(v),5) for v in
            [lo,ref,hi,h,count,count*n*n,F(changed,count*n*n*3),9*count,latency-11*count,
             2*count,gaps,wrapper,busy,req,rep,tx,obs,busy*ns,(busy-gaps)*ns,
             wire,total,budget(ref,0,1,ns),obs*n*10**9/total]])
    for j in map(json.loads,(R.parent/'moments/rtl.jsonl').read_text().splitlines()):
        if j['route']=='joint':native(j)

if __name__=='__main__':
    w=csv.writer(sys.stdout,lineterminator='\n')
    if len(sys.argv)>1:
        w.writerow('source cpu_ns period_ns engines service_ticks allowed_serial_ticks optimistic_ns fits'.split())
        anchor(w)
    else:table(w)
