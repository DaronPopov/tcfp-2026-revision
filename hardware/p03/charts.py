"""One-page engineering figures. No estimated periods for unclosed controls."""
import csv,statistics,sys
from pathlib import Path
d=Path(sys.argv[1])
def data(name):return list(csv.DictReader(open(d/(name+'.csv'))))
cases='stable one two row all cluster leaf root alternate loss ring'.split()
s=[row for row in data('streams') if row['seed']!='303']
c=[row for row in data('costs') if row['seed']!='303']
colors={'event':'#007a75','sweep':'#cb691f','early':'#465d98'}
ink='#173451'
def start(title,sub):
    print('<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="822" viewBox="0 0 1120 822" font-family="sans-serif" font-size="15" fill="#173451">')
    rect(0,0,1120,822,'#f6f9fc')
    label(36,48,title,26);label(36,80,sub)
def rect(x,y,w,h,col):print(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>')
def label(x,y,text,size=15,col=ink):print(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}">{text}</text>')
def dot(x,y,col):print(f'<circle cx="{x}" cy="{y}" r="6" fill="{col}"/>')
def stat(rows,n,case,alg,k):
    return statistics.median(float(z[k]) for z in rows if z['n']==str(n) and z['case']==case and z['alg']==alg)
if sys.argv[2]=='crossover':
    start('When does a sparse frontier help?','Median over three held-out histories. Each stream includes initialization and 32 frames. Digital clocks, immediate take.')
    for i,alg in enumerate(colors):
        rect(44+195*i,104,20,12,colors[alg]);label(73+195*i,115,alg)
    label(44,156,'Pattern');label(158,156,'2×2 service');label(455,156,'7×7 service');label(825,156,'8×8 service · RTL')
    for j,case in enumerate(cases):
        y=182+j*52
        label(44,y+13,case)
        for n,x in [(2,158),(7,455),(8,825)]:
            for m,k in enumerate(colors):
                v=int(stat(s,n,case,k,'service'))
                rect(x,y+m*12,v*.58,9,colors[k]);label(x+v*.58+5,y+9+m*12,v,12)
    label(44,782,'All bars start at zero. Leaf flips a terminal source. Root flips rank zero. Loss deletes the last ring source.')
    label(44,805,'The early-stop 2×2 and all 8×8 results are RTL-only. Clock counts exclude host communication.')
else:
    start('Propagation and the price of observation','7×7 · seed 311 terminal edits · 32 raw frames plus init. Digital clocks and projections at verified constraints.')
    label(42,131,'Serial service clocks',19)
    for i,(name,values) in enumerate([('Event',[33,33,32,33,33,33]),('Fixed',[33,33,224,0,33,33]),('Early',[33,33,32,0,33,33])]):
        x=125;y=158+i*34;label(42,y+15,name)
        for v,col in zip(values,['#55647d','#92acc9','#007a75','#cb691f','#465d98','#b4c1d6']):
            rect(x,y,v*2.2,21,col)
            if v:label(x+8,y+16,v,13,'white' if col!='#b4c1d6' else ink)
            x+=v*2.2
        label(x+6,y+16,sum(values))
    label(42,282,'Frame capture  /  engine admission  /  propagation  /  empty check  /  sink capture  /  take')
    label(42,326,'Busy clocks versus active cohorts',19)
    for i in range(9):
        x=62+48*i;label(x,504,i,13)
        for lat,col in [(1,colors['event']),(3,ink)]:dot(x,480-(4+lat*i)*4.7,col)
    label(42,537,'V1 Boolean 4+h (teal) and B2 4+3h (navy)',14)
    label(565,326,'Area and service time · routed live cores',19)
    for i,k in enumerate(['event7','sweep7','early7']):
        row=next(z for z in data('timing') if z['build']==k)
        if row['status']!='MET':continue
        a=k[:-1];v=stat(c,7,'leaf',a,'ns')
        y=375+44*i
        rect(565,y-14,v*.061,15,colors[a])
        label(570+v*.061,y,f"{v:.0f} ns   /   {row['LUT']} LUT   /   {row['FF']} FF",14)
    label(42,594,'CPU gap · 7×7 event engine',19)
    for i,k in enumerate(['leaf','one','root','all','loss']):
        y=624+i*32
        label(42,y+10,k)
        v=stat(c,7,k,'event','ns');cpu=stat(c,7,k,'event','cpu_ns')
        rect(122,y,v*.148,11,colors['event']);rect(122,y+12,cpu*.148,6,ink)
        label(720,y+13,f'{v:.0f} ns projected  /  {cpu:.1f} ns CPU',14)
    label(42,805,'Medians, three held-out seeds. CPU measured on resident inputs. Projection excludes external transport.')
print('</svg>')
