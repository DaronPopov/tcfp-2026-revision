import csv,sys,collections
from pathlib import Path
r=Path('research/p01')
def rows(p):return list(csv.DictReader(open(p)))
a=rows(r/'events.csv')
b=rows(Path(sys.argv[1])/'events.csv')
assert len(a)==len(b)
with open(r/'regimes.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('side mode seed regime count clocks B_clocks evaluations writes metadata max_ticks'.split())
    groups=collections.defaultdict(list)
    for x,y in zip(a,b):
        assert x['observation']==y['observation']
        l=int(x['edits'])
        reg='init' if x['version']=='0' else 'clear' if int(x['rebuild']) else 'empty' if not l else 'single' if l==1 else 'dense' if l==int(x['side'])**2 else 'cluster'
        groups[x['side'],x['mode'],x['seed'],reg].append((x,y))
    for k,v in groups.items():
        w.writerow([*k,len(v),*[sum(int(z[i][field]) for z in v) for i,field in [(0,'clocks'),(1,'clocks'),(0,'eval'),(0,'writes'),(0,'meta')]],max(int(x['clocks']) for x,y in v)])
jobs=[j for j in rows(r/'results.csv') if j['seed']=='828' and j['cadence']=='1']
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="660" font-family="sans-serif" font-size="14" fill="#16334b"><rect width="100%" height="100%" fill="#f6f9fb"/>']
def text(x,y,t,size=14):s.append(f'<text x="{x}" y="{y}" font-size="{size}">{t}</text>')
def bar(x,y,w,c,h=10):s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
text(30,36,'P01-A   /   What fits in the CPU budget?',24)
text(30,63,'Held-out 16 versions, full observation. Digital clocks at target periods only. Timing closure required.')
text(30,105,'Side / task');text(160,105,'Busy + drain (clocks)     | CPU budget');text(510,105,'Writes / legacy');text(700,105,'Event latency histogram, 2–10 ticks')
for i,j in enumerate(jobs):
    y=149+i*58
    text(30,y,j['side']+'  '+j['job'])
    bar(160,y-12,2*int(j['drain']),'#e6a852',15);bar(160,y-12,2*int(j['busy']),'#10837b',15)
    bar(160+2*float(j['ticks_budget']),y-18,2,'#18222b',28)
    text(400,y,j['busy']+' + 16')
    text(510,y,j['writes']+' / '+j['legacy_receipts'])
    hist=collections.Counter(int(e['clocks']) for e in a if e['side']==j['side'] and e['seed']=='828' and int(e['mode'])==i%3)
    for t in range(2,11):
        x=700+36*(t-2);v=hist[t]
        bar(x,y-3*v,21,'#4175a0',3*v);text(x,y+14,v,12)
text(30,509,'I/O sensitivity   /   7×7 signed flow',19)
text(30,538,'Ideal parallel bus: 115 clocks including drain. Each extra stall per reply adds 16 clocks per trace.')
text(30,565,'Full request and response payloads exceed 3,200 bits per event. A serial adapter needs its own timing and buffering.')
text(30,606,'Teal = simulated busy     Gold = drain     Black = measured CPU median divided by target period')
text(30,630,'Histogram labels count events. Writes include all placement and recovery clears. Legacy counts are tile receipts.')
print(''.join(s)+'</svg>')
# Plot two discrete parts, without interpolating a scaling law.
with open(r/'tradeoffs.svg','w') as sink:
    s=s[:1]
    text(30,40,'Implementation and recovery costs',25)
    text(30,72,'Vivado 2025.2 OOC  /  target timing failed on both parts. Horizontal axis in LUTs, vertical in busy clocks.')
    text(30,113,'Signed flow, 16 versions',17)
    for y in (40,60,80,100):
        bar(90,365-2*y,370,'#e2e9ef',1); text(42,369-2*y,y)
    for i in (0,2000,4000,6000,8000):text(80+i/22,310,i,12)
    for side,j in [(2,jobs[2]),(7,jobs[5])]:
        import re
        u=int(re.search(r'Slice LUTs\s*\|\s*(\d+)',(r/f'route{side}/util.rpt').read_text())[1])
        x=90+u/22;y=365-2*int(j['busy'])
        bar(x,y,10,'#10837b');text(x-10,y-9,f'{side}×{side}')
    text(540,113,'Phase writes by event class  /  7×7',17)
    for i,j in enumerate(jobs[3:]):
        x=635
        text(540,167+53*i,j['job'])
        reg={e['regime']:int(e['writes']) for e in rows(r/'regimes.csv') if e['seed']=='828' and e['side']=='7' and int(e['mode'])==i}
        for key,col in zip(['init','single','cluster','dense','clear'],['#8495a9','#10837b','#4175a0','#e6a852','#a74e50']):
            width=reg.get(key,0)*.75
            bar(x,149+53*i,width,col,22);x+=width
    text(540,310,'Left to right: init, single, cluster, dense, deletion rebuild',13)
    text(30,390,'7×7 signed flow  /  serialized scenario in ns per stream',19)
    for i,(label,v) in enumerate([('CPU median',float(jobs[-1]['CPU_ns'])),('Zero-drain',99*11.765),('Immediate take',115*11.765),('One extra stall each',131*11.765)]):
        text(30,440+i*46,label)
        bar(200,425+i*46,v/2,'#4175a0' if not i else '#10837b',18)
        text(210+v/2,440+i*46,round(v))
    text(30,635,'CPU measured. Device times hypothetical at 11.765 ns. No physical data movement included.')
    print(''.join(s)+'</svg>',file=sink)
