import sys,random,subprocess,pathlib
w=pathlib.Path(sys.argv[1]);w.mkdir()
r=random.Random(4041)
L=2**31
def sat(x):return min(L-1,max(-L,x))
def calc(t,f):
 s=0
 for x,y in zip(t,t[4:]):
  p=sat(((x>>f)*(y>>f)<<(2*f))>>16)
  d=(1<<f)-1
  assert abs(p*65536-sat(x*y//65536)*65536)<=(abs(x)+abs(y))*d+d*d+65536
  s=sat(s+p)
 return s
rows=set()
with (w/'mac.in').open('w') as out:
 while len(rows)<100001:
  def num():return r.choice([r.randrange(-L,L),sat(r.choice([-L,L,0,65536,-65536,32768,2048])+r.randrange(-3,4))])
  t=tuple(num() for _ in range(8))
  if t in rows:continue
  rows.add(t)
  print(*(format(x%2**32,'x') for x in t),file=out)
subprocess.run([sys.executable,'tools/sim.py',w,'precision'],check=True)
with (w/'precision.out').open() as obs:
 for i,line in enumerate((w/'mac.in').open()):
  t=[(int(x,16)+L)%(2*L)-L for x in line.split()]
  got=list(map(int,next(obs).split()))
  assert got==[calc(t,12),calc(t,0)],(i,t,got)
print('MATCHED per profile',i+1)
