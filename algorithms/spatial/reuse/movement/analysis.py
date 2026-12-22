"""Render the archived timing samples. All projection axes are hypothetical."""
from measure import rows,root,MODES
from statistics import median
import sys
n=int(sys.argv[1])
assert n in (2,7)
period=20 if n==2 else 11.765
baud=115200 if n==2 else 1e9/(period*109)
host={r['mode']:r for r in rows(root/'host.jsonl') if r['n']==n}
data={m:[r for r in rows(root/'ledger.jsonl') if r['mode']==m and r['n']==n] for m in MODES}
def total(m,k):
    return sum(r[k] for r in data[m])
def wire(m):
    return total(m,'request')+total(m,'reply')
def comp(m):
    return total(m,'cycles')*period/1e6
def cpu(m):
    return median(host[m]['ns'])/1e6
def model(m,factor=1,wait=0):
    return cpu(m)+comp(m)+wire(m)*10000/baud*factor+total(m,'transactions')*wait

if 'table' in sys.argv:
    for m in MODES:
        print(n,m,wire(m),total(m,'transactions'),total(m,'receipts'),
              *(round(v,4) for v in (cpu(m),comp(m),model(m,0),model(m),model(m,1,1),model(m,2,5))))
    for m in ('seed','fast','both'):
        print(m,[round(median([t[0],sum(x[0] for x in t[1:]),sum(x[1] for x in t[1:])][k]
                         for t in host[m]['stages'])/1e3,2) for k in range(3)])
    sys.exit()

print('<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="930" viewBox="0 0 1100 930"><rect width="1100" height="930" fill="#fafbf7"/>')
ink='#132e45'; teal='#00756c'; orange='#b04b1f'
def text(x,y,s,size=14,color=ink):
    print(f'<text x="{x}" y="{y}" fill="{color}" font-family="sans-serif" font-size="{size}">{s}</text>')
def line(x,y,u,v,c=ink,w=1):
    print(f'<path d="M{x} {y} L{u} {v}" fill="none" stroke="{c}" stroke-width="{w}"/>')
text(24,33,f'{n} × {n}   /   {len(data["both"])} versions   /   all four lanes observed every time',23)
for j,title in enumerate(['Modeled ms · host / fabric / wire','Encoded bytes · request / reply','Measured host ms · range and median','Simulated clocks · fixed output volume']):
    x=25+540*(j%2); y=78+270*(j//2)
    text(x,y,title,19)
    text(x,y+23,['Host in navy, fabric in amber (subpixel), wire in teal','Request in navy, reply in teal. Right column counts exchanges.',
                 '11 batch means. One initialization and one forced reload.',f'{n*n*len(data["both"])} returned tuples per stream. Right column counts receipts.'][j],13)
    for i,m in enumerate(MODES):
        h=y+50+27*i
        text(x,h,m)
        left=x+65
        if j==2:
            a=host[m]['ns']
            scale=280/max(max(host[k]['ns']) for k in MODES)
            line(left+min(a)*scale,h-5,left+max(a)*scale,h-5,teal,4)
            u=left+median(a)*scale
            line(u,h-13,u,h+3,orange,3)
            label=f'{cpu(m):.3f}'
        else:
            if j==0:
                values=[cpu(m),comp(m),wire(m)*10000/baud]
                top=max(map(model,MODES))
                label=f'{model(m):.3f}'
            elif j==1:
                values=[total(m,'request'),0,total(m,'reply')]
                top=max(map(wire,MODES))
                label=f'{wire(m)}  /  {total(m,"transactions")}'
            else:
                values=[0,0,total(m,'cycles')]
                top=total('full','cycles')
                label=f'{values[2]}  /  {total(m,"receipts")}'
            for v,color in zip(values,[ink,orange,teal]):
                end=left+v*280/top
                if v:line(left,h-5,end,h-5,color,12)
                left=end
        text(x+365,h,label)
def chart(x,title,desc,points,labels):
    text(x,620,title,19)
    text(x,643,desc,13)
    low=min(0,min(points)); high=max(points)
    def yy(v):return 831-155*(v-low)/(high-low)
    line(x+54,yy(0),x+476,yy(0))
    for v in [low,high]:
        text(x,yy(v)+4,f'{v:.2f}',12)
    for i,p in enumerate(points):
        u=x+54+422*i/(len(points)-1)
        if i:line(prev,h,u,yy(p),teal,3)
        if labels[i]:text(u-5,852,labels[i],12)
        prev,h=u,yy(p)
    text(x+250,670,f'End {points[-1]:.3f} ms',13,teal)
def cumulative(m):
    out=[]
    for i,r in enumerate(data[m]):
        host_ns=median((t[0] if not i else 0)+sum(t[i+1]) for t in host[m]['stages'])
        out.append((out[-1] if out else 0)+(host_ns+r['cycles']*period)/1e6+(r['request']+r['reply'])*10000/baud)
    return out
s=cumulative('seed'); b=cumulative('both')
chart(25,'Cumulative savings · seed minus both','ms by version count including setup. Instrumented stage medians.',
      [u-v for u,v in zip(s,b)],[str(i+1) if i%4==0 or i==len(s)-1 else '' for i in range(len(s))])
waits=[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1]
chart(565,'Sensitivity · fast minus both','ms saved vs extra wait per exchange (ms), base serialization.',
      [model('fast',1,w)-model('both',1,w) for w in waits],[str(w) for w in waits])
text(25,901,f'Projection only   /   {baud:.0f} baud scenario, 10 bits per byte, {period} ns per clock   /   no physical timing',15)
print('</svg>')
