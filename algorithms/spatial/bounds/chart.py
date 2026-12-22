from modelcost import *
from math import log10
rows=list(csv.DictReader((R/'cost.csv').open()))
def row(op,d=0,k=0):
    return next(t for t in rows if t['side']=='7' and t['route']=='joint' and
                (t['op'],int(t['density']),int(t['cadence']))==(op,d,k))
a=row('offset');b=row('trajectory');c=row('delay',1,4)
print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 910" font-family="sans-serif" fill="#18374b"><rect width="1120" height="910" fill="#f4f7f8"/>')
def text(x,y,msg,size=14,bold=400):
    print(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}">{msg}</text>')
def rect(x,y,w,h,color):
    print(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h}" fill="{color}" rx="2"/>')
colors=['#166d73','#3f6790','#965325','#b48533','#50375b']
def panel(i,title,sub):
    x=24+i%2*548;y=95+i//2*265
    rect(x,y,526,247,'white')
    text(x+18,y+33,title,18,700);text(x+18,y+59,sub)
    return x+18,y+90
text(30,42,'A07   /   What stays expensive with resident data?',26,700)
text(30,71,'7 × 7 digital reference    •    One cold stream per case    •    Delay uses eight ticks    •    Budgets exclude host costs')
x,y=panel(0,'01   Busy clocks · simulated','Issue to launch / tile / barrier / gaps / wrapper')
for i,t in enumerate([a,b,c]):
    cy=y+i*50;text(x,cy+13,t['op']);p=x+92
    for h,col in zip(['front','core','barrier','gap','wrapper'],colors):
        width=float(t[h])*.5;rect(p,cy,width,16,col);p+=width
    text(p+9,cy+13,int(float(t['busy'])))
for i,k in enumerate(['front','tile','barrier','gap','outer']):
    rect(x+94*i,y+125,10,10,colors[i]);text(x+94*i+15,y+135,k,12)
x,y=panel(1,'02   Time per job · ns, log scale','CPU measured / compute at constraint / projected total')
for i,t in enumerate([a,b,c]):
    text(x,y+12+47*i,t['op'])
    for j,h in enumerate(['cpu_ns','compute_ns','total_ns']):
        p=x+95+46*log10(float(t[h]))
        rect(p,y+47*i+j*6,8,6,colors[j])
for j in range(0,9,2):text(x+90+46*j,y+139,'10^'+str(j),12)
def bars(i,title,caption,items,maximum):
    x,y=panel(i,title,caption)
    for k,(label,v) in enumerate(items):
        cy=y+30*k; text(x,cy+12,label)
        rect(x+130,cy,280*v/maximum,13,colors[i%5]);text(x+420,cy+12,f'{v:.2f}')
bars(2,'03   Observation cadence · projected ms','One replacement/tick. Total time per observed row.',
     [(f'every {k} ticks',float(row('delay',1,k)['total_ns'])/1e6*k/8) for k in [1,4,8]],18)
bars(3,'04   Update density · encoded bytes','Two observed rows per stream. All retire 8 commands.',
     [(f'{d} writes/tick',sum(float(row('delay',d,4)[k]) for k in ['request','reply'])) for d in [0,1,7]],2200)
s=list(csv.DictReader((R/'sensitivity.csv').open()))
v=float(s[-1]['cpu_ns'])
bars(4,'05   A06 budget · clocks/block','Hypothetical serial ceiling, 185 blocks. Need 6 hops.',
     [(p+' ns clock',v/float(p)/185) for p in ['20','11.765','10']],2)
bars(5,'06   Resource sensitivity · hypothetical μs','Six clocks per block, 11.765 ns. No extra fill or I/O.',
     [('CPU measured',v/1000)]+[(str(m)+' engines',((185+m-1)//m)*6*.011765) for m in [1,2,4,5]],14)
print('</svg>')
