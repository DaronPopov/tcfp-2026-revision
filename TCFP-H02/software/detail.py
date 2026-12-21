from pathlib import Path
import csv,json,statistics as st
from collections import defaultdict
R=Path('results')
v=json.load(open('algorithms/2.json'))
def table(s):
 return list(csv.DictReader((R/(s+'.csv')).open()))
def summary(x):
 x=sorted(x)
 return [len(x),x[0],st.median(x),x[(95*len(x)-1)//100],x[(99*len(x)-1)//100],x[-1]]
def grouped(name,columns,groups):
 with (R/name).open('w') as f:
  w=csv.writer(f);w.writerow(columns.split()+['n','min','median','p95','p99','max'])
  for k,x in sorted(groups.items()):w.writerow([*k,*summary(x)])
m=defaultdict(list);p=defaultdict(list)
for r in table('command-cycles'):
 if r['epoch']!='2' or int(r['sample'])>1000:continue
 for key in ['start','first_commit','last_commit','skew','tail','duration']:
  m[(r['opcode'],key)].append(int(r[key]))
grouped('stages.csv','opcode cycles',m)
for r in table('transport'):
 if r['epoch']!='2' or int(r['sample'])>1000:continue
 for key in ['queue_ns','first_ns','end_ns','ideal_tx_us','ideal_rx_us']:p[(r['packet'],key)].append(float(r[key]))
grouped('packets.csv','packet metric',p)
with open(R/'cases.csv','w') as f:
 w=csv.writer(f);w.writerow('id family program tag repeats commands initial_phase final_phase max_abs_phase_change max_abs_final_phase'.split())
 for i,c in enumerate(v):
  a=c['init'][::4];b=c['steps'][-1][1::4]
  w.writerow([i,c['name'],c['tx'][3][6:],c['tx'][4][4:6],int(c['tx'][4][-4:],16),len(c['steps']),a,b,max(abs(x-y) for x,y in zip(a,b)),max(map(abs,b))])
active=[r for r in table('program-cycles') if r['epoch']=='2' and int(r['sample'])<=1000]
for name in ['prefix','row','half','broadcast','alu']:
 x=[r for r in active if r['family']==name]
 print(name,'compute cycles',summary([int(r['observed_span']) for r in x]),'host ms',summary([int(r['host_ns'])/1e6 for r in x]))
cpu=table('cpu-summary')
print('CPU prefix median ns',st.median(float(cpu[i]['median_ns']) for i in range(1000) if v[i]['name']=='prefix'))
print('stage examples',[(k,m[(str(k),'duration')][:4]) for k in range(8)])
