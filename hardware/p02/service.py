"""Service-time and output sensitivity for the selected routed profiles."""
from pathlib import Path
import csv,math

r=Path('research/p02')
with open(r/'budgets.csv') as f:
    selected=[row for row in csv.DictReader(f) if row['scenario']=='routed OOC'
              and row['variant']=={'2':'B1','7':'B2'}[row['side']]]
print('<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="830" font-family="sans-serif" fill="#153450" font-size="14">')
print('<rect width="100%" height="100%" fill="#f6f8fb"/>')
def label(x,y,t,size=14):
    print(f'<text x="{x}" y="{y}" font-size="{size}">{t}</text>')
def line(x,y,x2,y2,color,width=1):
    print(f'<path d="M{x} {y} L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>')
def dot(x,y,color):
    print(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>')
def x(time):return 190+180*math.log10(time/10)
teal='#16817c';gold='#c95718';navy='#284d7c'
label(32,42,'P02   /   What a full observation costs',25)
label(32,76,'16 versions, every result observed. Whole-stream nanoseconds on a logarithmic axis.')
for t in [10,100,1000,10000,100000]:
    line(x(t),103,x(t),392,'#c5d2da');label(x(t)-10,98,f'{t:,}')
jobs=[a for a in selected if a['cadence']=='1']
for i,a in enumerate(jobs):
    y=130+48*i
    label(32,y+5,a['side']+'×'+a['side']+'  '+a['job'])
    points=[x(float(a[k])) for k in ['reference_ns','service_ns','projected_ns_1Gbps']]
    line(points[0],y,points[-1],y,'#b4c4cb',3)
    for px,c in zip(points,[navy,teal,gold]):dot(px,y,c)
for i,(c,t) in enumerate([(navy,'CPU measured'),(teal,'Routed period × service clocks'),(gold,'Plus modeled 1 Gbit/s payload')]):
    dot(72+310*i,426,c);label(86+310*i,431,t)
label(32,490,'Signed stream   /   response serialization sensitivity',20)
label(32,524,'Additional response time in ns at 1 Gbit/s. Includes status every version. Input excluded.')
for i,a in enumerate(v for v in selected if v['job']=='flow'):
    y=572+i*48
    label(32,y,'Side '+a['side']+'   every '+a['cadence'])
    count=int(a['phase_bits'])+16*19
    end=190+count*.028
    line(190,y-5,end,y-5,teal,16);label(end+10,y,f'{count:,}')
label(32,778,'A synchronous wide take costs one edge per version. Serial costs are hypothetical and exclude framing.')
label(32,804,'The every-fourth projection assumes a client discards unused fields. The implemented snapshot always holds every phase.')
print('</svg>')
