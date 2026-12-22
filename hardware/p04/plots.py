"""Deterministic static figures. Each plotted point uses one matched profile."""
from pathlib import Path
import csv,sys
p=Path(sys.argv[1])
def read(k):return list(csv.DictReader(open(p/(k+'.csv'))))
rows=read('regimes')
win={(r['tag'],r['window']):r for r in read('windows')}
ink='#152f43';teal='#00766f';rust='#bb492c';grey='#e6ecf0'
def text(x,y,s,size=16,c=ink,anchor='start'):
    print(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" text-anchor="{anchor}">{s}</text>')
def rect(x,y,w,h,c):print(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h}" fill="{c}"/>')
def start(k,h,title,sub):
    sys.stdout=open(p/(k+'.svg'),'w')
    print(f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{h}" viewBox="0 0 1100 {h}" font-family="DejaVu Sans,sans-serif">')
    rect(0,0,1100,h,'#fafbfc')
    text(36,46,title,26);text(36,78,sub,16)
def end():print('</svg>');sys.stdout.close()
start('regimes',685,'Energy premium over early stop by update pattern','Vivado routed functional model · 25 °C · W1 · three histories per row · positive means event uses more energy')
for j,n in enumerate('27'):
    x=38+538*j
    text(x,124,n+' × '+n+'   /   event relative to early stop',19)
    text(x+132,155,'Dynamic',15,teal);text(x+321,155,'Total on chip',15,rust)
    for i,r in enumerate(z for z in rows if z['side']==n):
        y=187+39*i;text(x,y,r['case'],16)
        for k,(col,c) in enumerate([('dyn_ratio',teal),('total_ratio',rust)]):
            base=x+133+189*k;v=100*(float(r[col])-1)
            rect(base,y-11,108,10,grey);rect(base+min(0,v*4),y-11,abs(v*4),10,c)
            text(base+112,y,f'{v:+.2f}%',13,c)
text(38,661,'Shared bar scale 0–27%. Pooled rows use summed energies across 1,089 completed versions per design.',14)
end()
start('balance',738,'A lower average power can still cost more energy','7 × 7 · leaf 311 · functional netlist · 25 °C · 33 responses · no external transport · modeled only')
for i,(label,key,mul,maximum,units) in enumerate([('Dynamic power','dyn_mW',1,12,'mW'),('Dynamic energy','dyn_per',1,.8,'nJ/result'),('Total energy','total_per',1,11,'nJ/result')]):
    y=114+i*135;text(38,y,label,19)
    for j,a in enumerate(['event','early']):
        r=win[a+'7net','leaf311_run'];yy=y+28+36*j;text(38,yy,a)
        x=160
        for k,c in zip(['clock','logic','signal','static'],['#264965',teal,'#ec9c41','#b3c0cd']):
            if i!=2 and k=='static':continue
            value=float(r[k+'_mW'])*(1 if not i else float(r['ns'])/33000)
            w=value*680/maximum;rect(x,yy-17,w,20,c);x+=w
        text(853,yy,f'{float(r[key]):.4f} {units}')
for j,(lab,c) in enumerate(zip(['Clock','Logic','Signals','Device static'],['#264965',teal,'#ec9c41','#b3c0cd'])):
    rect(38+j*195,500,18,18,c);text(65+j*195,515,lab)
text(38,561,'Duty sensitivity   /   total energy relative to early stop',19)
for j,(k,label) in enumerate([('run','Immediate'),('stall','Stalled'),('pace','20-cycle cadence')]):
    a,b=[win[z+'7net','leaf311_'+k] for z in ('event','early')]; x=38+350*j
    text(x,599,label)
    text(x,631,f"{int(a['cycles'])} vs {int(b['cycles'])} clocks   {100*(float(a['total_per'])/float(b['total_per'])-1):+.2f}%",17,rust)
text(38,695,'W1 parity requires < 83.76% of early-stop power. Observed dynamic power was 85.47%.'.replace('<','&lt;'))
end()
start('work',635,'Work, latency and modeled energy per version','7 × 7 · W1 functional · seed 311 · 33 responses per history · varying depth and deletion · event and early stop')
for j,(key,lab,limit) in enumerate([('eval','Tile evaluations',210),('cycles','Clocks',13),('dyn_per','Dynamic nJ',2),('total_per','Total nJ',20)]):
    x=184+225*j;text(x,125,lab)
    for i,r in enumerate(z for z in rows if z['side']=='7' and z['case']!='pooled'):
        y=162+i*40
        if not j:text(38,y,r['case'])
        for z,(a,c) in enumerate([('event',teal),('early',rust)]):
            v=win[a+'7net',r['case']+'311_run']
            q=float(v[key]) if key!='eval' else float(next(t['eval'] for t in read('../p03/streams') if t['seed']=='311' and t['n']=='7' and t['alg']==a and t['case']==r['case']))
            if key in ('eval','cycles'):q/=33
            rect(x,y-14+z*15,q*123/limit,10,c);text(x+148,y-5+z*15,f'{q:.2f}',12,c)
text(38,613,'Event',16,teal);text(134,613,'Early stop',16,rust);text(315,613,'Each column uses its own linear scale from zero.',15)
end()
