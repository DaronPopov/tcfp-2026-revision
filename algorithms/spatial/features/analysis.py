"""Reproduce cost decomposition from measured batches and serialized traces."""
from features import ROOT
import json,csv,sys
from statistics import median
from collections import defaultdict

def derive(root):
    cases={(x['name'],x['side']):x for x in map(json.loads,(root/'sweep.jsonl').read_text().splitlines())}
    stats={}
    for row in csv.reader((root/'host.csv').read_text().splitlines()):
        name=row[0]
        n,b,t,count,peak,loops,*samples=map(int,row[1:])
        c=cases[name,n]
        assert count==c[('direct','b1','b2')[b]] and len(samples)==44
        groups=[[v/loops/1000 for v in samples[i:i+11]] for i in range(0,44,11)]
        all_us,prep,plan,execute=map(median,groups)
        B=c['request_bytes']+c['reply_bytes'] if b==2 else 0
        busy=(20 if n==2 else 11.765)*c['outer']/1000 if b==2 else 0
        tx=c['transactions'] if b==2 else 0
        baud=115200 if n==2 else 1e9/11.765/109
        wire=B*1e7/baud
        projected=all_us+busy+wire
        stats[name,n,b,t]=dict(name=name,n=n,method=b,threads=t,dots=count,max_dots=peak,
            balance=peak*t/count if count else 0,skipped=1-count/c['pairs'],input_bytes=c['input'],
            logical_dot_bytes=count*c['T']*4,output_bytes=c['D']*(4+c['D']),
            payload_ratio=c['input']/c['useful_energy_bytes'],byte_ratio=c['input']/B if B else 0,
            bytes=B,transactions=tx,min_us=min(groups[0]),host_us=all_us,max_us=max(groups[0]),
            prep_us=prep,plan_us=plan,down_us=execute,busy_us=busy,wire_us=wire,zero_wire_us=all_us+busy,
            base_ms=projected/1000,guard_ms=projected/1000+tx,slow_ms=(projected+wire)/1000+5*tx)
    assert len(stats)==len(cases)*6
    for (name,n,b,t),row in stats.items():
        row['parallel_ratio']=stats[name,n,b,1]['host_us']/row['host_us']
    return stats

table=derive(ROOT)
if 'plot' not in sys.argv:
    w=csv.DictWriter(sys.stdout,list(next(iter(table.values()))),lineterminator='\n')
    w.writeheader()
    for row in table.values():
        w.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in row.items()})
    sys.exit()

ink='#132c47';green='#007569';rust='#ac492a'
def txt(x,y,s,size=15,c=ink):
    print(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-family="sans-serif">{s}</text>')
def bar(x,y,w,c):
    print(f'<rect x="{x}" y="{y}" width="{w:.2f}" height="10" fill="{c}"/>')
print('<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="885" viewBox="0 0 1140 885"><rect width="1140" height="885" fill="#fbfbf6"/>')
txt(26,42,'Channel screening   /   257 channels × 29 samples',26)
txt(28,74,'Four CPU threads     •     navy direct     •     teal CPU screen     •     rust host path for 7×7 offload, before wire and device')
txt(28,121,'A    Scheduled pairs',20)
txt(592,121,'B    Measured software time in μs',20)
for i,label in enumerate(('sparse','mixed','dense')):
    y=150+i*95
    txt(30,y+26,label)
    txt(592,y+26,label)
    for b,color in enumerate((ink,green,rust)):
        r=table[label+'257',7,b,4]
        for x,v,scale,form in ((114,r['dots'],32896,'d'),(670,r['host_us'],140,'.2f')):
            bar(x,y+b*21,360*v/scale,color)
            txt(x+370,y+10+b*21,format(v,form),14,color)
txt(30,454,'C    Total projected offload cost by shape',20)
txt(30,480,'Sparse windows, seconds. Each row uses a common scale across sides.')
for i,(name,dims) in enumerate((('sparse15','15 × 13'),('sparse65','65 × 29'),('sparse257','257 × 29'))):
    y=510+72*i
    txt(30,y+18,dims)
    for j,n in enumerate((2,7)):
        r=table[name,n,2,4]
        v=r['base_ms']/1000
        bar(130,y+j*23,300*v/(table[name,2,2,4]['base_ms']/1000),[ink,green][j])
        txt(443,y+j*23+10,f"{n}×{n}  {v:.3f}",14)
txt(592,454,'D    Sensitivity on 7×7',20)
txt(592,480,'Sparse 257, ms per window. Transfer terms are modeled.')
for j,(k,label) in enumerate([('zero_wire_us','Free link'),('base_ms','Nominal'),('guard_ms','+1 ms / exchange'),('slow_ms','Half baud +5 ms')]):
    v=table['sparse257',7,2,4][k]/(1000 if j==0 else 1)
    y=517+49*j
    txt(592,y+9,label,14)
    bar(746,y,250*v/7500,rust)
    txt(1010,y+10,f'{v:.3f}',14)
txt(30,759,'Read the two comparisons separately',20)
txt(30,791,'A and B use identical outputs and the same executor. Dense data let every pair through. Panel B excludes device time.')
txt(30,818,'C and D include host software, simulated busy cycles and nominal serial traffic. Only the 8×8 fixture ran through RTL.')
txt(30,846,'The sweep uses the checked emulator on existing profile sizes. No physical accelerator measurement.')
print('</svg>')
