"""Deterministic accounting. Timing samples remain external to replay checks."""
from pipeline import Path,sys,KINDS,ROUTES
from statistics import median
import json,csv
root=Path('research/resident')
read=lambda name:list(map(json.loads,(root/name).read_text().splitlines()))
samples={(r['n'],r['kind'],r['method']):[x/r['calls'] for x in r['ns']] for r in read('timing.jsonl')}
rows=[]
for job in read('rtl.jsonl'):
    n,k,r=job['n'],job['kind'],job['route']
    m=n*n
    cold=job['cold']
    w=job['requests']
    keys=''.join(chr(int(x[:2],16)) for x in w)
    count=len(job['events'])
    useful=2*n*(n-1) if k=='integrate' else 3*m
    tx,rx=[sum(len(x)//2 for x in job[key]) for key in ('requests','responses')]
    b=tx+rx
    upload=(42+4*len(job['memory'])) if cold else 0
    returned=16*m*(1+int(r=='checkpoint'))
    other=b-upload-returned-17*m
    assert other>=0 and keys.count('P')==cold
    times=samples[n,k,r+('-cold' if cold else '-warm')]
    cpu=lambda method:samples[n,k,('checkpoint' if r=='checkpoint' else 'final')+'-'+method]
    simple,fast=cpu('simple'),cpu('fast')
    period=20 if n==2 else 11.765
    baud=115200 if n==2 else 1e9/period/109
    device=job['outer']*period
    model=lambda mult,wait:(median(times)+device)/1e6+mult*b*10000/baud+wait*len(w)
    rows.append(dict(n=n,kind=k,route=r,index=job['index'],frames=keys,transactions=len(w),
        words=len(job['memory']),request=tx,reply=rx,setup=upload,addressed_input=17*m,
        state_reply=returned,other=other,total=b,bytes_per_final_site=b/m,
        logical_updates=useful,updates_per_byte=useful/b,commands=count,receipts=m*count,
        changes=sum(job['counts']),spans=sum(job['spans']),outer=job['outer'],
        host_min=min(times),host_ns=median(times),host_max=max(times),
        simple_ns=median(simple),fast_ns=median(fast),
        cpu_min=min(simple+fast),cpu_max=max(simple+fast),device_ns=device,
        audit_ns=median(samples[n,k,'python-audit']),ideal_ms=model(0,0),
        base_ms=model(1,0),wait_ms=model(1,1),slow_ms=model(2,5)))
if 'plot' not in sys.argv:
    writer=csv.DictWriter(sys.stdout,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:round(x,6) if isinstance(x,float) else x for k,x in row.items()})
    sys.exit()
n=int(sys.argv[-1])
ink='#142e48'; green='#00786d'; red='#b04e24'; gold='#ddae48'
def label(x,y,t,size=14,color=ink):
    print(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-family="sans-serif">{t}</text>')
def line(x,y,end,v,color,width):
    print(f'<path d="M{x} {y} L{end} {v}" stroke="{color}" stroke-width="{width}"/>')
print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 920" width="1160" height="920"><rect width="1160" height="920" fill="#fcfbf7"/>')
label(28,39,f'{n} × {n}   /   Resident pipelines',26)
label(28,66,'Cold bytes     navy = preload     gold = addressed loads     teal = returned state     rust = framing and execution',15)
for col,k in enumerate(KINDS):
    x=28+570*col
    label(x,111,['Double integration','Two-hop detail'][col],22)
    get=lambda r,i:next(z for z in rows if (z['n'],z['kind'],z['route'],z['index'])==(n,k,r,i))
    top=max(get(r,0)['total'] for r in ROUTES)
    for j,r in enumerate(ROUTES):
        y=150+j*39
        t=get(r,0)
        label(x,y,r)
        start=x+94
        for field,color in zip(['setup','addressed_input','state_reply','other'],[ink,gold,green,red]):
            end=start+310*t[field]/top
            line(start,y-5,end,y-5,color,16)
            start=end
        label(x+412,y,f"{t['total']} B / {t['transactions']} tx")
    label(x,325,'Stored words   /   commands   /   outer cycles   /   warm bytes',15)
    for j,r in enumerate(ROUTES):
        t=get(r,1)
        label(x,354+j*25,r)
        for i,key in enumerate(('words','commands','outer','total')):
            label(x+128+i*106,354+j*25,t[key],15,green)
    label(x,478,'Cold cost    CPU ns  /  host μs [batch range]  /  projected ms',15)
    for j,r in enumerate(ROUTES):
        t=get(r,0)
        label(x,508+j*25,r)
        label(x+110,508+j*25,f"{min(t['simple_ns'],t['fast_ns']):.1f}")
        label(x+192,508+j*25,f"{t['host_ns']/1000:.1f}   [{t['host_min']/1000:.1f}, {t['host_max']/1000:.1f}]")
        label(x+425,508+j*25,f"{t['base_ms']:.3f}",15,red)
    label(x,635,'Average bytes per job    /    cold start then warm reuse',16)
    label(x,660,'staged',14,ink);label(x+100,660,'batch',14,green);label(x+185,660,'flat',14,red)
    pts=[1,2,3,4,8,16,32]
    series=[[get(r,1)['total']+get(r,0)['setup']/i for i in pts] for r in ROUTES[1:]]
    lo=min(map(min,series));hi=max(map(max,series))
    label(x,692,int(hi)); label(x,822,round(lo))
    for ys,color in zip(series,[ink,green,red]):
        for i,b in enumerate(ys):
            u=x+65+i*71;v=818-(b-lo)*130/(hi-lo)
            if i: line(prev,pv,u,v,color,2.5)
            line(u-2,v,u+2,v,color,5)
            prev,pv=u,v
    for i,num in enumerate(pts):label(x+60+i*71,845,num)
label(28,890,'Checkpoint returns an extra seam. Projection includes nominal serialization, measured Python and simulated busy windows. No extra waits.',14)
print('</svg>')
