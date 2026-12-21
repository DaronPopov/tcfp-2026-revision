from random import Random
import struct,json,subprocess,sys
from pathlib import Path
U=65536
lo=-2**31; hi=2**31-1
def sat(x):return min(hi,max(lo,x))
def word(x):return struct.pack('>I',x&0xffffffff)
def lanes(x):return b''.join(word(v) for v in x)
def stream(n):
 r=Random(601)
 N=n*n
 for j in range(1024):
  b=[r.randint(lo,hi) for _ in range(N)]
  x=[r.randint(lo,hi) for _ in range(N)]
  f=[r.randint(lo,hi) for _ in range(N)]
  c=[i-33 for i in range(N)]
  w=[U,0,0,0];flags=6;tag=0;ops=[0x44a,0x42b,0x4c8];reps=n
  if j<=3 or j>=24 and j%9 in (0,1):
   name='prefix' if j<24 or j%9==0 else 'row'
   if j<=3:
    b=[hi,lo,1,-1][:N];x=[[17,-77,1,2][j]]*N
    if j>=2:b=[0]*N;reps=1;name='short'
   row=name=='row'
   if row:w=[0,0,0,U]
   f=[U*int((i%n if row else i//n)<n-1) for i in range(N)]
  elif j==4 or j>=24 and j%9==2:
   name='broadcast';x=[0]*N;b[n:]=[0]*(N-n);ops=[0x401]
  elif 5<=j<=7:
   name='half';x=[-1,0,-3,3][:N] if j==5 else [j-7]*N
   f=[U//2]*N;ops=[0x44a];w=[0]*4;reps=1
  elif 8<=j<=11:
   name='direction';w=[U*int(k==j-8) for k in range(4)]
   x=list(range(11,11+N));ops=[0x42b];reps=1
  else:
   name='alu';reps=1;tag=[0,64,128,192,220][(j//8)%5] if j>=24 else 0
   op=j%8
   ops=[0x448+op]
   if j==12:f[0]=0
   if j==13:ops=[0x442]
   if 16<=j<=23:x=[hi,lo,-1,0][:N];f=[1,-1,U,0][:N]
   if j>=24:
    flags=[0,1,6,7][(j//3)%4]
    w=[r.randint(-U,U) for _ in range(4)]
    if j%5==1:ops=[0x442]
    if j%7==1:ops=[0x84c|(1<<18)|(3<<19)|(20<<23)];tag=192
  init=sum(map(list,zip(x,f,c,b)),[])
  yield j,name,flags,tag,reps,w,init,ops
def generate(n,exe):
 data=list(stream(n));N=n*n
 lines=[' '.join(map(str,[n,h,t,k,len(o),*w,*a,*o])) for j,l,h,t,k,w,a,o in data]
 out=iter(subprocess.check_output([exe],input='\n'.join(lines)+'\n',text=True).splitlines())
 addr=bytes(i//n*16+i%n for i in range(N));cases=[]
 for j,name,h,t,k,w,a,o in data:
  steps=[list(map(int,next(out).split())) for _ in range(k*len(o))]
  expected=steps[-1][1:]
  for i,y in enumerate(expected[::4]):
   if name=='half':assert y==a[4*i]//2
   if name=='direction':assert y==a[4*(i^(0 if n==1 else 2 if j<10 else 1))]
   if name=='broadcast':assert y==a[4*(i%n)+3]
   if name in ('prefix','row'):
    row=name=='row';idx=i%n if row else i//n
    assert y==sat(a[4*i+3]+(a[4*(i-(1 if row else n))+3] if idx else 0))
  regs=[(29,0x04010000|(h>>1)),*enumerate(w,7),(11,0),(13,(h&1)<<9)]
  Q=b'Q'+bytes([N])+addr
  tx=[b'B\x07'+b''.join(bytes([u])+word(v) for u,v in regs),b'L'+bytes([N])+b''.join(bytes([p])+lanes(a[i*4:i*4+4]) for i,p in enumerate(addr)),Q,b'P'+len(o).to_bytes(2,'big')+lanes(o),bytes([89,1,t,0,1,0,0,0,len(o),0,k]),Q]
  rx=[b'\x06',b'\x06',b'\x06'+lanes(a),b'\x06',b'\0\1\0\4',b'\x06'+lanes(expected)]
  cases.append(dict(id=j,name=name,init=a,steps=steps,tx=[p.hex() for p in tx],rx=[p.hex() for p in rx]))
 assert next(out,None)==None
 return cases
if __name__=='__main__':
 for n in (1,2):
  d=generate(n,sys.argv[1]);Path(f'algorithms/{n}.json').write_text(json.dumps(d,separators=(',',':')))
