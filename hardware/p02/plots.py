from pathlib import Path
import csv,re
r=Path('research/p02')
def rows(f):return list(csv.DictReader(open(r/f)))
data=[j for j in rows('summary.csv') if j['seed']=='828' and j['cadence']=='1']
ledger=rows('ledger.csv')
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="830" font-family="sans-serif" font-size="14" fill="#183856"><rect width="100%" height="100%" fill="#f6f8fb"/>']
def label(x,y,v,size=14):svg.append(f'<text x="{x}" y="{y}" font-size="{size}">{v}</text>')
def rect(x,y,w,h,c):svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
teal='#16817c';orange='#cf6b32';blue='#5377ab'
label(32,42,'P02   /   The cost of cutting the propagation path',25)
label(32,72,'Held-out 16-version streams. Simulation and measured software budgets. Target periods do not imply closure.')
label(32,110,'Task');label(148,110,'Service clocks   /   B1, B2, dense control');label(650,110,'Phase writes by event size   /   B2')
for i,j in enumerate(j for j in data if j['variant']=='B2'):
    y=145+i*62
    label(32,y+15,j['side']+'  '+j['job'])
    group=[k for k in data if k['side']==j['side'] and k['job']==j['job']]
    for t,(k,col) in enumerate(zip(group,[teal,orange,blue])):
        width=int(k['service'])*1.48
        rect(148,y+t*13,width,10,col);label(154+width,y+t*13+10,k['service'],12)
    x=650
    for t,col in enumerate(['#8293a8',teal,blue,orange]):
        total=sum(int(v['writes']) for v in ledger if v['side']==j['side'] and v['job']==j['job'] and v['variant']=='B2' and v['seed']=='828' and (0 if v['version']=='0' else 3 if v['rebuild']=='1' else 1 if int(v['edits'])==1 else 2)==t)
        rect(x,y,total*.69,23,col);x+=total*.69
    label(x+4,y+16,j['writes'],12)
label(650,515,'Init / single / multiple / cyclic rebuild',13)
label(32,548,'7×7 signed flow   /   elapsed ns versus assumed period',17)
for x in (5,10,15,20):
    rect(52+x*24,575,1,171,'#b8c6da');label(45+x*24,769,x)
for i,col in enumerate([teal,orange,blue]):
    k=[j for j in data if j['side']=='7' and j['job']=='flow'][i]
    svg.append(f'<path d="M52 746 L532 {746-int(k["service"])*.6}" stroke="{col}" stroke-width="3"/>')
rect(52,746-float(k['cpu_ns'])*.03,480,2,'#132941')
label(44,590,'5,000');label(53,701,'CPU median');label(45,790,'0                                                      clock period (ns)')
label(610,548,'Routing cost   /   LUTs and FFs',17)
for i,name in enumerate(['b12','b22','alt7','f2']):
    f=r/name/'util.rpt'
    if not f.exists():continue
    y=590+i*48;label(605,y+12,name)
    for t,(key,col) in enumerate([('Slice LUTs',teal),('Slice Registers',blue)]):
        val=int(re.search(key+r'\s*\|\s*(\d+)',f.read_text())[1])
        rect(656,y+t*15,val*.023,10,col);label(663+val*.023,y+10+t*15,val,12)
label(610,805,'LUTs in teal, FFs in blue. Includes the peer banks.')
print(''.join(svg)+'</svg>')
