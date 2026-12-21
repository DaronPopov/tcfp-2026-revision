from pathlib import Path
p=Path(open('results/diag.log').readline().strip())
ids=dict(tuple(map(int,row.split())) for row in open(p/'result.cnf.map'))
values={int(x) for line in open('results/sat.log') if line.startswith('v ') for x in line.split()[1:]}
def ev(x):return ((int(x)//2 in ids and ids[int(x)//2] in values)^bool(int(x)%2))
rows=(p/'symbols').read_text().splitlines()
for i,x in enumerate(rows[-1].split()):
 if ev(x): print('tx index',i//8,'site',(i//8-8)//16,'offset',(i//8-8)%16,'bit',i%8)
def word(bits):return sum(int(ev(v))<<i for i,v in enumerate(bits))
for k,r in enumerate(rows[:49]):
 b,p=word(r.split()[:32]),word(r.split()[32:])
 if b or p: print(k,hex(b),hex(p))
